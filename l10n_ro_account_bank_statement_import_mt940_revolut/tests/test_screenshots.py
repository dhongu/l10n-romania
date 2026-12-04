# © 2026 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
# Capturi de ecran pentru fișa „Import extrase MT940 Revolut Business".
# Seedează contul IBAN din fișierul de test cu BIC-ul Revolut (REVOLT21) și două jurnale de
# bancă pe același IBAN (RON și EUR), apoi importă `test_files/test_revolut_940.txt` pe drumul
# real (asistentul deschis din jurnalul RON, cu `journal_id` în context). Portofelele GBP și
# USD din fișier nu au jurnal și sunt sărite.
#
# Rulare:
#   ./odoo/odoo-bin -c odoo.conf -d <db> \
#       -i l10n_ro_account_bank_statement_import_mt940_revolut,l10n_ro_doc_screenshots \
#       --test-tags=fise_screenshots --stop-after-init
import base64
import json
import unittest

from odoo.tests import tagged
from odoo.tools.misc import file_path

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None

MODULE = "l10n_ro_account_bank_statement_import_mt940_revolut"
TEST_FILE = f"{MODULE}/test_files/test_revolut_940.txt"
FILE_NAME = "revolut_business_940.txt"
# lista „Potrivire bancă": ascunde panoul de previzualizare, ca eticheta să aibă loc
HIDE_PREVIEW_JS = "document.querySelectorAll('.o_attachment_preview').forEach(e => e.remove());"
TRANSFER = "TEST BUYER SPOLKA JAWNA"


@tagged("-at_install", "post_install", "fise_screenshots")
class TestMT940RevolutScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = MODULE

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        company = cls.prepare_ro_company(name="Firma Demo SRL")
        company.l10n_ro_accounting = True
        admin = cls.env.ref("base.user_admin")
        admin.write(
            {
                "company_ids": [(4, company.id)],
                "company_id": company.id,
                # câmpul Monedă din jurnal e vizibil doar cu multi-monedă
                "group_ids": [(4, cls.env.ref("base.group_multi_currency").id)],
            }
        )

        with open(file_path(TEST_FILE), "rb") as datafile:
            cls.file_content = datafile.read()

        eur = cls.env.ref("base.EUR")
        eur.active = True
        # pe 20 nu mai există `res.bank`: numele băncii și BIC-ul stau direct pe contul bancar
        cls.bank_account = cls.env["res.partner.bank"].create(
            {
                "account_number": "RO21REVO0000000000000000",
                "partner_id": company.partner_id.id,
                "company_id": company.id,
                "bank_name": "Revolut Bank UAB",
                "bank_bic": "REVOLT21",
            }
        )
        # un jurnal per portofel, pe același IBAN: RON (moneda companiei) și EUR
        cls.journal = cls.env["account.journal"].create(
            {
                "name": "Revolut RON",
                "code": "REVR",
                "type": "bank",
                "bank_account_id": cls.bank_account.id,
                "company_id": company.id,
            }
        )
        cls.journal_eur = cls.env["account.journal"].create(
            {
                "name": "Revolut EUR",
                "code": "REVE",
                "type": "bank",
                "bank_account_id": cls.bank_account.id,
                "currency_id": eur.id,
                "company_id": company.id,
            }
        )
        # tabloul de bord arată doar jurnalele fluxului: cele din datele de test (Cash, Credit Journal,
        # Tax Return Journal, Bancă) ar apărea în engleză pe capturile RO
        ours = cls.env["account.journal"].search([("bank_account_id", "=", cls.bank_account.id)])
        others = cls.env["account.journal"].search(
            [("company_id", "=", company.id), ("type", "not in", ("sale", "purchase")), ("id", "not in", ours.ids)]
        )
        others.show_on_dashboard = False
        cls.dashboard_action = cls.env.ref("account.open_account_journal_dashboard_kanban").id
        cls.journal_action = cls.env.ref("account.action_account_journal_form").id
        cls.statement_action = cls.env.ref("account.action_bank_statement_tree").id
        cls.lines_action = cls.env.ref("account_accountant.action_bank_statement_line_transactions").id
        cls.menu_accounting = cls.env.ref("account.menu_finance").id

    def _import_file(self):
        """Importul pe drumul real: asistentul pornit din jurnalul RON (`journal_id` în context)."""
        wizard = (
            self.env["account.statement.import"]
            .with_context(journal_id=self.journal.id)
            .create({"statement_filename": FILE_NAME, "statement_file": base64.b64encode(self.file_content).decode()})
        )
        wizard.import_file_button()
        self.env.flush_all()

    def _js_set_file(self):
        """JS care pune fișierul de test în câmpul de încărcare al asistentului, ca un utilizator."""
        content = json.dumps(self.file_content.decode())
        return (
            "(() => {const input = document.querySelector('.modal .o_field_binary input[type=file]');"
            f"const dt = new DataTransfer(); dt.items.add(new File([{content}], '{FILE_NAME}', "
            "{type: 'text/plain'})); input.files = dt.files;"
            "input.dispatchEvent(new Event('change', {bubbles: true}));})()"
        )

    def _card(self):
        return f".o_kanban_record:has-text('{self.journal.name}')"

    def _journal_shot(self, journal, name, highlight):
        return {
            "url": f"action={self.journal_action}&id={journal.id}&model=account.journal&view_type=form",
            "name": name,
            "wait": ".o_form_view",
            # conturile de diferențe din datele de test (999001/999002) nu sunt din planul RO
            "hide_fields": ["profit_account_id", "loss_account_id"],
            "highlight": highlight,
            "settle": 2000,
        }

    def _shots(self):
        return [
            self._journal_shot(
                self.journal,
                "01_jurnal_revolut_ron.png",
                ["div[name='bank_account_id']", "div[name='bank_bic']", "div[name='bank_statements_source']"],
            ),
            self._journal_shot(
                self.journal_eur,
                "02_jurnal_revolut_eur.png",
                ["div[name='bank_account_id']", "div[name='currency_id']"],
            ),
            {
                "url": f"id={self.bank_account.id}&model=res.partner.bank&view_type=form",
                "name": "03_banca_bic_revolut.png",
                "wait": ".o_form_view",
                "highlight": ["div[name='account_number']", "div[name='bank_bic']"],
            },
            {
                "url": f"action={self.dashboard_action}&menu_id={self.menu_accounting}",
                "name": "04_tablou_bord_import.png",
                "wait": ".o_kanban_record",
                "highlight": [f"{self._card()} button[name='import_account_statement']"],
                "settle": 2500,
            },
            {
                "url": f"action={self.dashboard_action}&menu_id={self.menu_accounting}",
                "name": "05_asistent_incarcare_fisier.png",
                "wait": ".o_kanban_record",
                "click_btn": f"{self._card()} button[name='import_account_statement']",
                "wait_after": ".modal .o_form_view",
                "eval": self._js_set_file(),
                "eval_wait": 1500,
                "highlight": [".modal .o_field_binary", ".modal button[name='import_file_button']"],
            },
        ]

    def _result_shots(self):
        return [
            {
                "url": f"action={self.statement_action}&menu_id={self.menu_accounting}",
                "name": "06_extrase_ron_eur.png",
                "wait": ".o_list_view",
                "highlight": [
                    ".o_data_row:has-text('Revolut RON') td[name='journal_id']",
                    ".o_data_row:has-text('Revolut EUR') td[name='journal_id']",
                ],
            },
            {
                "url": f"action={self.lines_action}&active_id={self.journal.id}&menu_id={self.menu_accounting}",
                "name": "07_tranzactii_revolut_ron.png",
                "wait": ".o_list_view",
                "eval": HIDE_PREVIEW_JS,
                "highlight": [
                    f".o_data_row:has-text('{TRANSFER}') td[name='payment_ref']",
                    f".o_data_row:has-text('{TRANSFER}') td[name='amount']",
                ],
                "settle": 2500,
            },
        ]

    def test_capture_fise(self):
        self.capture_screenshots(self._shots(), hide_systray=True)
        self._import_file()
        self.capture_screenshots(self._result_shots(), hide_systray=True)

    def test_capture_usage(self):
        self.capture_screenshots(self._shots(), hide_systray=True, lang="en_US")
        self._import_file()
        self.capture_screenshots(self._result_shots(), hide_systray=True, lang="en_US")

    def _gif_steps(self):
        button = f"{self._card()} button[name='import_account_statement']"
        return [
            {"goto": f"action={self.dashboard_action}&menu_id={self.menu_accounting}", "wait": ".o_kanban_record"},
            {"caption": "Revolut RON and Revolut EUR share one IBAN", "move": button, "hold": 1500},
            {"caption": "The whole Revolut Business export is uploaded once", "click": button, "wait_after": ".modal"},
            {"eval": self._js_set_file(), "hold": 1500},
            {
                "caption": "Each currency wallet becomes its own statement",
                "click": ".modal button[name='import_file_button']",
                "wait_after": ".o_list_view",
                "hold": 3000,
            },
            {
                "caption": "Card payments and transfers keep their description",
                "goto": f"action={self.lines_action}&active_id={self.journal.id}&menu_id={self.menu_accounting}",
                "wait": ".o_list_view",
                "move": f".o_data_row:has-text('{TRANSFER}')",
                "hold": 3000,
            },
            {"caption": "", "hide_cursor": True, "hold": 600},
        ]

    def test_capture_gif(self):
        self.capture_gif(self._gif_steps(), lang="en_US")
