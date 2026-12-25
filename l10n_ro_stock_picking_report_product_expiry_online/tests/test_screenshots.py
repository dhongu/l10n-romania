# ©  2026 Terrabit
# See README.rst file on addons root folder for license details
#
# Capturi de ecran pentru fișa „Data expirării loturilor pe avizul de însoțire (Odoo Online)".
#
# Seedează un produs urmărit pe loturi, cu date de expirare, și o livrare cu două loturi
# care expiră la date diferite, ca avizul să arate data fiecărui lot.
#
# Rulare — RESTRÂNSĂ LA CLASĂ, altfel se rescriu capturile tuturor modulelor cu test de fișe:
#   ./odoo/odoo-bin -c odoo.conf -d <db> \
#       -i l10n_ro_stock_picking_report_product_expiry_online,l10n_ro_doc_screenshots \
#       --test-tags=/l10n_ro_stock_picking_report_product_expiry_online:TestExpiryReportScreenshots \
#       --stop-after-init
import unittest
from datetime import datetime

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None


@tagged("-at_install", "post_install", "fise_screenshots")
class TestExpiryReportScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_stock_picking_report_product_expiry_online"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        company = cls.prepare_ro_company(name="Lactate Demo SRL")
        env = cls.env
        ro = env.ref("base.ro")
        admin = env.ref("base.user_admin")
        # fusul orar al operatorului: data de expirare se tipărește în ziua locală
        admin.write({"company_ids": [(4, company.id)], "company_id": company.id, "tz": "Europe/Bucharest"})
        for xmlid in ("stock.group_stock_user", "stock.group_stock_manager", "uom.group_uom"):
            grp = env.ref(xmlid, raise_if_not_found=False)
            if grp:
                admin.group_ids = [(4, grp.id)]

        # cele trei opțiuni din Setări: loturi, loturi pe aviz, date de expirare pe aviz
        env["res.config.settings"].create(
            {
                "group_stock_production_lot": True,
                "group_lot_on_delivery_slip": True,
                "group_expiry_date_on_delivery_slip": True,
            }
        ).execute()

        cls.warehouse = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
        # numele implicite ale companiei de test („company_1_data”) ar apărea pe aviz
        cls.warehouse.write({"name": "Depozit Central", "code": "DC", "partner_id": company.partner_id.id})
        cls.warehouse.out_type_id.name = "Livrări"

        cls.customer = env["res.partner"].create(
            {
                "name": "Magazinul Alimentar SRL",
                "vat": "RO1234567897",
                "street": "Strada Republicii 12",
                "city": "Brașov",
                "zip": "500030",
                "state_id": env.ref("base.RO_BV").id,
                "country_id": ro.id,
            }
        )
        cls.product = env["product.product"].create(
            {
                "name": "Iaurt natural 400 g",
                # pe firma demo: prețul apare în lei, nu în moneda altei companii
                "company_id": company.id,
                # altfel responsabilul e utilizatorul de test, cu nume englezesc
                "responsible_id": admin.id,
                "is_storable": True,
                "tracking": "lot",
                "use_expiration_date": True,
                # termenul de valabilitate propus la recepție; loturile demo au data lor
                "expiration_time": 90,
                "list_price": 6.5,
            }
        )
        stock = cls.warehouse.lot_stock_id
        cls.lot_1, cls.lot_2 = env["stock.lot"].create(
            [
                {
                    "name": "L2027-03",
                    "product_id": cls.product.id,
                    "expiration_date": datetime(2027, 3, 15, 10, 0),
                },
                {
                    "name": "L2027-04",
                    "product_id": cls.product.id,
                    "expiration_date": datetime(2027, 4, 10, 10, 0),
                },
            ]
        )
        env["stock.quant"]._update_available_quantity(cls.product, stock, 6, lot_id=cls.lot_1)
        env["stock.quant"]._update_available_quantity(cls.product, stock, 4, lot_id=cls.lot_2)

        customers = env.ref("stock.stock_location_customers")
        delegate = env["res.partner"].create({"name": "Ion Popescu", "parent_id": cls.customer.id})
        cls.picking = env["stock.picking"].create(
            {
                "picking_type_id": cls.warehouse.out_type_id.id,
                "partner_id": cls.customer.id,
                "location_id": stock.id,
                "location_dest_id": customers.id,
                "x_l10n_ro_notice": True,
                "x_l10n_ro_delegate_id": delegate.id,
                "x_l10n_ro_mean_transp": "BV 12 RCT",
                "move_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": cls.product.id,
                            "product_uom_qty": 10,
                            "location_id": stock.id,
                            "location_dest_id": customers.id,
                        },
                    )
                ],
            }
        )
        cls.picking.action_confirm()
        cls.picking.action_assign()
        # livrarea validată: avizul nu mai are în titlu starea „Pregătit”
        cls.picking.move_ids.picked = True
        cls.picking.button_validate()
        # o recepție ulterioară din lotul L2027-03: lotul are din nou stoc în depozit
        env["stock.quant"]._update_available_quantity(cls.product, stock, 14, lot_id=cls.lot_1)
        env.flush_all()

    def _form_url(self, action_xmlid, record):
        action = self.env.ref(action_xmlid)
        return f"action={action.id}&id={record.id}&model={record._name}&view_type=form"

    # ------------------------------------------------------------------
    def test_capture_fise(self):
        settings_action = self.env.ref("stock.action_stock_config_settings")
        scroll_to = "(() => { document.getElementById('full_traceability').scrollIntoView({block: 'center'}); })()"
        self.capture_screenshots(
            [
                # 1. Setările de trasabilitate: loturi, loturi pe aviz, date de expirare pe aviz
                {
                    "url": f"action={settings_action.id}",
                    "name": "01_setari_trasabilitate.png",
                    "wait": "#full_traceability",
                    "timeout": 60000,
                    "eval": scroll_to,
                    "eval_wait": 1000,
                    "highlight": [
                        "#full_traceability",
                        "#group_lot_on_delivery_slip",
                        "#group_expiry_date_on_delivery_slip",
                    ],
                    "settle": 2000,
                },
                # 2. Produsul urmărit pe loturi
                {
                    "url": self._form_url("stock.product_template_action_product", self.product.product_tmpl_id),
                    "name": "02_produs_loturi.png",
                    "wait": ".o_form_view",
                    "hide_fields": ["responsible_id"],
                    "highlight": ["div[name='tracking']"],
                    "settle": 2000,
                },
                # 3. Produsul cu date de expirare
                {
                    "url": self._form_url("stock.product_template_action_product", self.product.product_tmpl_id),
                    "name": "03_produs_expirare.png",
                    "wait": ".o_form_view",
                    "click_tab": "Inventar",
                    # responsabilul vine din utilizatorul de test
                    "hide_fields": ["responsible_id"],
                    "highlight": ["div[name='use_expiration_date']", "div[name='expiration_time']"],
                    "settle": 2000,
                },
                # 4. Lotul cu data de expirare
                {
                    "url": self._form_url("stock.action_production_lot_form", self.lot_1),
                    "name": "04_lot_data_expirare.png",
                    "wait": ".o_form_view",
                    "highlight": ["div[name='expiration_date']"],
                    "settle": 2000,
                },
                # 5. Livrarea cu cele două loturi și meniul de tipărire
                {
                    "url": self._form_url("stock.action_picking_tree_all", self.picking),
                    "name": "05_livrare_tiparire.png",
                    "wait": ".o_form_view",
                    "click_btn": ".o_cp_action_menus button:has(i[data-icon='more_vert'])",
                    "wait_after": ".o-dropdown--menu",
                    "eval": (
                        "(async () => {"
                        " for (let i = 0; i < 40; i++) {"
                        "  const e = document.querySelector('.o-dropdown--menu button:has(i[data-icon=\"print\"])');"
                        "  if (e) { e.click(); return; }"
                        "  await new Promise(r => setTimeout(r, 200));"
                        " }"
                        "})()"
                    ),
                    "eval_wait": 1500,
                    "highlight": [
                        ".o-dropdown--menu button:has(i[data-icon='print'])",
                        ".o-dropdown-item:text-is('Aviz')",
                    ],
                    "settle": 2000,
                },
                # 6. Avizul: coloana „Data expirării” lângă lot
                self.report_shot(
                    "l10n_ro_picking_report_online.report_delivery",
                    self.picking,
                    "06_aviz_data_expirare.png",
                    highlight=["table.table-borderless >> nth=0"],
                ),
            ],
            hide_systray=True,
        )
