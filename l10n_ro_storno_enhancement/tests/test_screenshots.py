# © 2026 Terrabit
# See README.rst file on addons root folder for license details
#
# Capturi de ecran pentru fișa „Stornare în roșu a notelor contabile" — generate în timpul
# testelor, în limba RO, pe planul de conturi RO.
#
# Seed: compania RO cu planul de conturi din `l10n_ro`; o notă diversă de consum de combustibil
# (Dr 6022 / Cr 3022, 500 lei), inversată (notă storno), apoi nota storno inversată la rândul ei
# (notă normală); o notă diversă de corecție cu opțiunea „Storno (red reversal)", în ciornă și
# postată.
#
# Rulare:
#   ./odoo/odoo-bin -c odoo.conf -d <db> -i deltatech_doc_screenshots -u l10n_ro_storno_enhancement \
#       --test-tags=/l10n_ro_storno_enhancement:TestStornoScreenshots --stop-after-init
import json
import unittest

from odoo import fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.deltatech_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None


@tagged("-at_install", "post_install", "fise_screenshots")
class TestStornoScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_storno_enhancement"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("deltatech_doc_screenshots indisponibil")
        super().setUpClass()
        cls.prepare_ro_company(name="RO Company")
        env = cls.env
        company = env.company
        env.ref("base.user_admin").write({"company_ids": [(4, company.id)], "company_id": company.id})

        Account = env["account.account"].with_company(company)

        def account(code):
            return Account.search(
                [("code", "=like", f"{code}%"), ("company_ids", "in", company.id)], order="code", limit=1
            )

        cls.expense = account("6022")
        cls.stock = account("3022")
        cls.journal = env["account.journal"].search(
            [("type", "=", "general"), ("company_id", "=", company.id)], order="id", limit=1
        )
        # data de azi: asistentul de inversare propune tot data de azi
        cls.date = fields.Date.today()

        Move = env["account.move"].with_company(company)

        def misc_move(ref, amount, force_storno=False):
            return Move.create(
                {
                    "journal_id": cls.journal.id,
                    "move_type": "entry",
                    "date": cls.date,
                    "ref": ref,
                    "l10n_ro_force_storno": force_storno,
                    "line_ids": [
                        (0, 0, {"account_id": cls.expense.id, "name": ref, "balance": amount}),
                        (0, 0, {"account_id": cls.stock.id, "name": ref, "balance": -amount}),
                    ],
                }
            )

        # nota inițială: consum de combustibil, Dr 6022 / Cr 3022
        cls.move = misc_move("Bon de consum BC-12", 500.0)
        cls.move.action_post()
        # nota storno: inversarea notei inițiale
        cls.storno = cls._reverse(cls.move)
        # inversarea notei storno: notă normală
        cls.restored = cls._reverse(cls.storno)
        # corecție manuală în roșu: 200 lei consumați în plus, ciornă și postată
        cls.manual_draft = misc_move("Corecție BC-12", -200.0, force_storno=True)
        cls.manual = misc_move("Corecție BC-12", -200.0, force_storno=True)
        cls.manual.action_post()

        cls.act_moves = env.ref("account.action_move_journal_line").id
        cls.reverse_action = env.ref("account.action_view_account_move_reversal").id

    @classmethod
    def _reverse(cls, move):
        wizard = (
            cls.env["account.move.reversal"]
            .with_context(active_model="account.move", active_ids=move.ids, lang="ro_RO")
            .create({"journal_id": cls.journal.id, "date": cls.date})
        )
        wizard.refund_moves()
        return cls.env["account.move"].search([("reversed_entry_id", "=", move.id)], limit=1)

    def _move_form(self, move):
        return f"action={self.act_moves}&id={move.id}&model=account.move&view_type=form"

    def _items_eval(self):
        domain = [("account_id", "in", (self.expense | self.stock).ids), ("parent_state", "=", "posted")]
        context = {"group_by": ["account_id"]}
        return (
            "async () => { const sleep = (ms) => new Promise((r) => setTimeout(r, ms));"
            "await odoo.__WOWL_DEBUG__.root.env.services.action.doAction({"
            "type: 'ir.actions.act_window', res_model: 'account.move.line', "
            f"domain: {json.dumps(domain)}, views: [[false, 'list']], "
            f"context: {json.dumps(context)}, name: 'Elemente jurnal'}}, {{clearBreadcrumbs: true}});"
            "await sleep(1500);"
            # panoul de previzualizare a atașamentelor nu are obiect aici
            "const style = document.createElement('style');"
            "style.textContent = '.o_attachment_preview{display:none !important}';"
            "document.head.appendChild(style);"
            "for (const row of document.querySelectorAll('.o_group_header')) { row.click(); await sleep(500); } }"
        )

    def test_capture_fise(self):
        reverse_btn = f"button[name='{self.reverse_action}']"
        lines = "div[name='line_ids'] .o_list_table"
        self.capture_screenshots(
            [
                # 1. Nota inițială, postată: Dr 6022 / Cr 3022, cu butonul de inversare
                dict(
                    self.account_move_shot(self.move, "01_nota_initiala.png"),
                    highlight=[reverse_btn],
                    settle=2000,
                ),
                # 2. Asistentul de inversare
                dict(
                    self.account_move_shot(self.move, "02_asistent_inversare.png"),
                    click_btn=reverse_btn,
                    wait_after=".modal-dialog button[name='refund_moves']",
                    # fără focus pe câmpul Jurnal, ca valoarea lui să nu apară selectată
                    eval="() => document.activeElement && document.activeElement.blur()",
                    highlight=[".modal div[name='date']", ".modal button[name='refund_moves']"],
                    settle=2000,
                ),
                # 3. Nota storno: aceleași conturi, pe aceleași părți, cu minus
                dict(
                    self.account_move_shot(self.storno, "03_nota_storno.png"),
                    highlight=[lines],
                    settle=2000,
                ),
                # 4. Tab-ul Alte informații al notei storno: Este storno bifat, nota inversată
                {
                    "url": self._move_form(self.storno),
                    "name": "04_nota_storno_alte_informatii.png",
                    "wait": ".o_form_view",
                    "click_tab": "Other Info",
                    "highlight": ["div[name='reversed_entry_id']", "label:has-text('Este storno')"],
                    "full": True,
                    "settle": 2000,
                },
                # 5. Inversarea notei storno: notă normală
                dict(
                    self.account_move_shot(self.restored, "05_inversare_nota_storno.png"),
                    highlight=[lines],
                    settle=2000,
                ),
                # 6. Opțiunea Storno (red reversal) pe o notă diversă în ciornă
                {
                    "url": self._move_form(self.manual_draft),
                    "name": "06_optiune_storno_manual.png",
                    "wait": ".o_form_view",
                    "click_tab": "Other Info",
                    "highlight": ["label:has-text('Storno (red reversal)')"],
                    "full": True,
                    "settle": 2000,
                },
                # 7. Nota storno manuală, postată
                dict(
                    self.account_move_shot(self.manual, "07_nota_storno_manuala.png"),
                    highlight=[lines],
                    settle=2000,
                ),
                # 8. Elementele de jurnal ale celor două conturi, grupate pe cont, cu rulajele
                {
                    "url": f"action={self.act_moves}",
                    "name": "08_elemente_jurnal_rulaje.png",
                    "wait": ".o_list_view",
                    "eval": self._items_eval(),
                    "eval_wait": 4000,
                    "highlight": ["th[data-name='debit']", "th[data-name='credit']"],
                    "full": True,
                    "settle": 2000,
                },
            ],
            hide_systray=True,
        )
