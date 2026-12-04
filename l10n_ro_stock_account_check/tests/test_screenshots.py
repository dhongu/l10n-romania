# Copyright (C) 2026 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
#
# Capturi de ecran pentru fișa „Verificarea stocului cu contabilitatea".
#
# Seed: o companie RO cu stoc în timp real (FIFO, cont 371000) și patru produse:
#   - Laptop Demo: recepție facturată și o livrare facturată -> stocul și 371 sunt egale;
#   - Tastatură Demo: recepție pe aviz (371 = 408) -> egale;
#   - Monitor Demo: recepție fără factură -> stocul are valoare, 371 nu (diferență);
#   - Mouse Demo: recepție facturată și o notă manuală greșită 607 = 371 -> diferență.
# Rapoartele sunt calculate în setUpClass, înainte de corectare, și deschise prin acțiuni
# create aici, cu domeniul și contextul pe care le dă butonul „Show".
#
# Rulare — RESTRÂNSĂ LA CLASĂ, altfel se rescriu capturile tuturor modulelor cu test de fișe.
# Baza trebuie să aibă planul de conturi RO (l10n_ro) pe compania principală:
#   ./odoo/odoo-bin -c odoo.conf -d <db> -i l10n_ro_stock_account_check,l10n_ro_doc_screenshots \
#       --test-tags=/l10n_ro_stock_account_check:TestStockAccountCheckScreenshots --stop-after-init
import unittest

from odoo import fields
from odoo.tests import tagged

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None

LIST_READY = ".o_list_view .o_data_row"
WIZARD = ".modal .o_form_view"

# bifează „Check Purchase" și scoate focusul din câmpul Account (altfel textul apare selectat)
TICK_CHECK_PURCHASE = """
(() => {
    document.querySelector("div[name='check_purchase'] input").click();
    document.activeElement.blur();
})()
"""

# bifează rândul produsului „Mouse Demo", ca butoanele de corectare să apară în antetul listei
SELECT_MOUSE = """
(() => {
    const row = [...document.querySelectorAll('.o_data_row')]
        .find((r) => r.textContent.includes('Mouse Demo'));
    row.querySelector('.o_list_record_selector input').click();
})()
"""


@tagged("-at_install", "post_install", "fise_screenshots")
class TestStockAccountCheckScreenshots(ScreenshotCase or object):
    screenshots_module = "l10n_ro_stock_account_check"

    @classmethod
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        env = cls.env
        if env.company.chart_template != "ro":
            raise unittest.SkipTest("Capturile cer planul de conturi RO pe compania principală")
        cls.company = cls.prepare_ro_company(name="RO Company")

        categ = env["product.category"].create(
            {"name": "Mărfuri", "property_valuation": "real_time", "property_cost_method": "fifo"}
        )
        # 20.0: `is_company` e calculat (entitate comercială proprie + CUI), nu se mai scrie
        ro = env.ref("base.ro").id
        cls.vendor = env["res.partner"].create({"name": "Furnizor Demo SRL", "country_id": ro})
        cls.customer = env["res.partner"].create({"name": "Client Demo SRL", "country_id": ro})

        def product(name, cost):
            return env["product.product"].create(
                {
                    "name": name,
                    "is_storable": True,
                    "categ_id": categ.id,
                    "purchase_method": "receive",
                    "invoice_policy": "delivery",
                    "standard_price": cost,
                    "list_price": cost * 1.5,
                }
            )

        cls.laptop = product("Laptop Demo", 2000)
        cls.monitor = product("Monitor Demo", 800)
        cls.mouse = product("Mouse Demo", 150)
        cls.keyboard = product("Tastatură Demo", 100)

        cls._purchase(cls.laptop, 10, 2000)
        cls.po_monitor = cls._purchase(cls.monitor, 5, 800, bill=False)
        cls._purchase(cls.mouse, 10, 150)
        cls.po_keyboard = cls._purchase(cls.keyboard, 20, 100, notice=True, bill=False)
        cls.receipt_keyboard = cls.po_keyboard.picking_ids

        order = env["sale.order"].create(
            {
                "partner_id": cls.customer.id,
                "order_line": [(0, 0, {"product_id": cls.laptop.id, "product_uom_qty": 4, "price_unit": 3000})],
            }
        )
        order.action_confirm()
        delivery = order.picking_ids
        delivery.move_ids.write({"quantity": 4, "picked": True})
        delivery.button_validate()
        invoice = order._create_invoices()
        invoice.invoice_date = delivery.date_done.date()
        invoice.action_post()

        # o lipsă înregistrată doar în contabilitate, fără mișcare de stoc
        manual = env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": env["account.journal"]
                .search([("type", "=", "general"), ("company_id", "=", cls.company.id)], limit=1)
                .id,
                "date": fields.Date.context_today(categ),
                "ref": "Lipsă Mouse Demo (înregistrare eronată)",
                "line_ids": [
                    (0, 0, cls._line("607000", cls.mouse, debit=150)),
                    (0, 0, cls._line("371000", cls.mouse, credit=150)),
                ],
            }
        )
        manual.action_post()
        env.flush_all()

        Check = env["stock.accounting.check"]
        # raportul implicit, cu verificarea achizițiilor bifată
        cls.report_diff = Check.create({"check_purchase": True})
        cls.action_diff = cls._list_action(cls.report_diff.button_show_report())
        env.flush_all()
        cls.report_all = Check.create({"all_products": True})
        cls.action_all = cls._list_action(cls.report_all.button_show_report())
        env.flush_all()

        mouse_line = cls.report_diff.line_ids.filtered(lambda line: line.product_id == cls.mouse)
        details = mouse_line.action_line_details()
        cls.action_details = cls._list_action(details)
        env.flush_all()
        detail_line = env["stock.accounting.check.line"].search([("report_id", "=", details["context"]["report_id"])])
        cls.action_aml = env["ir.actions.act_window"].create(
            {
                "name": "Account Move Line",
                "res_model": "account.move.line",
                "view_mode": "list,form",
                "domain": [("id", "in", detail_line.aml_ids.ids)],
            }
        )

        # corectarea se face pe un raport separat, ca rapoartele de mai sus să rămână neatinse
        report_fix = Check.create({})
        report_fix.button_show_report()
        env.flush_all()
        report_fix.line_ids.filtered(lambda line: line.product_id == cls.mouse).action_fix_aml()
        env.flush_all()
        cls.adjustment = env["account.move"].search(
            [("ref", "=", "Stock Accounting Adjustment"), ("company_id", "=", cls.company.id)],
            order="id desc",
            limit=1,
        )

    @classmethod
    def _purchase(cls, product, qty, price, notice=False, bill=True):
        env = cls.env
        order = env["purchase.order"].create(
            {
                "partner_id": cls.vendor.id,
                "user_id": env.ref("base.user_admin").id,
                "order_line": [(0, 0, {"product_id": product.id, "product_qty": qty, "price_unit": price})],
            }
        )
        order.button_confirm()
        picking = order.picking_ids
        if notice:
            picking.l10n_ro_notice = True
        picking.move_ids.write({"quantity": qty, "picked": True})
        picking.button_validate()
        if bill:
            order.action_create_invoice()
            invoice = order.invoice_ids
            invoice.invoice_date = picking.date_done.date()
            invoice.action_post()
        return order

    @classmethod
    def _line(cls, code, product, debit=0.0, credit=0.0):
        account = cls.env["account.account"].search(
            [("code", "=", code), ("company_ids", "in", cls.company.ids)], limit=1
        )
        return {
            "account_id": account.id,
            "product_id": product.id,
            "name": "Lipsă Mouse Demo",
            "debit": debit,
            "credit": credit,
            # fără cantitate: lipsa e scrisă doar ca valoare (implicit linia ar avea cantitatea 1)
            "quantity": 0.0,
        }

    @classmethod
    def _list_action(cls, action):
        """Acțiunea de listă întoarsă de raport, salvată ca să poată fi deschisă din URL."""
        return cls.env["ir.actions.act_window"].create(
            {
                "name": action.get("display_name") or action["name"],
                "res_model": "stock.accounting.check.line",
                "view_mode": "list,form,pivot",
                "domain": action["domain"],
                "context": repr(action["context"]),
            }
        )

    def _shots(self):
        wizard = self.env.ref("l10n_ro_stock_account_check.action_stock_accounting_check")
        menu = self.env.ref("stock.menu_stock_root").id
        return [
            {
                "path": f"/odoo/action-{wizard.id}",
                "name": "01_parametri_raport.png",
                "wait": WIZARD,
                "highlight": [
                    "div[name='account_id']",
                    "div[name='all_products']",
                    "div[name='date_from']",
                    "div[name='line_details']",
                    "div[name='check_purchase']",
                    "button[name='button_show_report']",
                ],
                "eval": TICK_CHECK_PURCHASE,
            },
            {
                "url": f"action={self.action_diff.id}&menu_id={menu}&view_type=list",
                "name": "02_diferente.png",
                "wait": LIST_READY,
                "highlight": [".o_data_row:has-text('Mouse Demo') button[name='action_line_details']"],
            },
            {
                "url": f"action={self.action_all.id}&menu_id={menu}&view_type=list",
                "name": "03_toate_produsele.png",
                "wait": LIST_READY,
            },
            {
                "url": f"action={self.action_details.id}&menu_id={menu}&view_type=list",
                "name": "04_detalii_produs.png",
                "wait": LIST_READY,
                "highlight": ["button[name='action_aml_details']", "button[name='action_slv_details']"],
            },
            {
                "url": f"action={self.action_aml.id}&menu_id={menu}&view_type=list",
                "name": "05_note_contabile.png",
                "wait": LIST_READY,
            },
            {
                "path": f"/odoo/action-purchase.purchase_form_action/{self.po_monitor.id}",
                "name": "06_activitate_factura_lipsa.png",
                "wait": ".o_form_view .o-mail-Activity",
                "hide_chatter": False,
                # „Încarcă factura": factura furnizorului se încarcă din comandă
                "highlight": [".o-mail-Activity", "button[data-hotkey='shift+i']"],
                "settle": 2000,
            },
            {
                "url": f"action={self.action_diff.id}&menu_id={menu}&view_type=list",
                "name": "07_fix_aml.png",
                "wait": LIST_READY,
                "eval": SELECT_MOUSE,
                "highlight": ["button[name='action_fix_aml']"],
            },
            self.account_move_shot(self.adjustment, "08_nota_ajustare.png"),
            {
                "path": f"/odoo/action-stock.action_picking_tree_all/{self.receipt_keyboard.id}?debug=1",
                "name": "09_corectie_evaluare.png",
                "wait": ".o_form_view",
                "click_btn": ".o_cp_action_menus .dropdown-toggle",
                "wait_after": ".o-dropdown--menu",
                "highlight": [".o-dropdown--menu .o-dropdown-item:has-text('Correction Valuation')"],
            },
        ]

    def _capture(self, lang="ro_RO"):
        shots = self._shots()
        self.capture_screenshots(shots[:-1], lang=lang)
        # în modul dezvoltator bara din dreapta-sus arată numele bazei de test
        self.capture_screenshots(shots[-1:], lang=lang, hide_systray=True)

    def test_capture_fise(self):
        self._capture()

    def test_capture_usage(self):
        self._capture(lang="en_US")

    def test_capture_gif(self):
        wizard = self.env.ref("l10n_ro_stock_account_check.action_stock_accounting_check")
        menu = self.env.ref("l10n_ro_stock_account_check.menu_stock_accounting_check")
        # corectarea din setUpClass a închis diferența Mouse Demo: în raportul calculat live rămâne
        # Monitor Demo, recepționat fără factură
        monitor_details = ".o_data_row:has-text('Monitor Demo') button[name='action_line_details']"
        self.capture_gif(
            [
                {"goto": f"action={wizard.id}&menu_id={menu.id}", "wait": WIZARD},
                {"caption": "The check compares stock valuation with account 371"},
                {"move": "div[name='check_purchase']", "hold": 800},
                {"caption": "Only the products that do not match are listed"},
                {"click": "button[name='button_show_report']", "wait_after": LIST_READY, "hold": 2500},
                {"caption": "Line details lead to the moves and journal items"},
                {"click": monitor_details, "wait_after": "button[name='action_aml_details']", "hold": 2500},
                {"caption": "", "hide_cursor": True, "hold": 600},
            ],
            lang="en_US",
        )
