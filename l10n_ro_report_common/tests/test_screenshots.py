# © 2026 Terrabit
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl.html).
"""Capturile fișei consultant, rulate doar la cerere.

./odoo/odoo-bin -c odoo.conf -d <db> -i l10n_ro_report_common,l10n_ro_doc_screenshots,contacts \
    --test-tags=/l10n_ro_report_common:TestReportCommonScreenshots --stop-after-init
"""

import unittest

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None


@tagged("-at_install", "post_install", "fise_screenshots")
class TestReportCommonScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_report_common"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        cls.prepare_ro_company(name="TEST Exemplu Distribuție SRL")
        env = cls.env
        company = env.company
        admin = env.ref("base.user_admin")
        admin.write({"company_ids": [(4, company.id)], "company_id": company.id})
        company.l10n_ro_share_capital = 200
        company.partner_id.write(
            {
                "vat": "RO18547290",
                "nrc": "J12/1234/2020",
                "street": "Strada Fabricii 10",
                "city": "Cluj-Napoca",
                "state_id": env.ref("base.RO_CJ").id,
                "zip": "400001",
                "phone": "0264 000 000",
            }
        )
        company.partner_id.bank_ids.unlink()
        # fără conturile demo în lista din captură
        env["res.partner.bank"].search([]).action_archive()
        cls.bank_ron = env["res.partner.bank"].create(
            {
                "account_number": "RO49BTRL01301202K12345XX",
                "partner_id": company.partner_id.id,
                "bank_name": "Banca Transilvania",
                "l10n_ro_print_report": True,
            }
        )
        env["res.partner.bank"].create(
            {
                "account_number": "RO66BTRL01302202K12345XX",
                "partner_id": company.partner_id.id,
                "bank_name": "Banca Transilvania",
                "l10n_ro_print_report": False,
            }
        )

    def _header_html(self):
        company = self.env.company.with_context(lang="ro_RO")
        qweb = self.env["ir.qweb"].with_context(lang="ro_RO")
        block = qweb._render("l10n_ro_report_common.report_address_company", {"res_company": company, "o": None})
        ron = self.env.ref("base.RON")
        rows = "".join(
            f"<tr><td style='padding:2px 24px 2px 0'>{value}</td><td>{ron.amount_to_text(value)}</td></tr>"
            for value in (500, 12000, 21000, 1.01, 2000000, -500.25)
        )
        return (
            "<html><body style='font-family:Arial,sans-serif;font-size:16px;padding:24px;width:760px'>"
            f"{block}<table><tr><th align='left'>Sumă</th><th align='left'>Sumă în litere</th></tr>{rows}</table>"
            "</body></html>"
        )

    def test_capture_fise(self):
        action_company = self.env.ref("base.action_res_company_form")
        action_bank = self.env.ref("base.action_res_partner_bank_account_form")
        self.env["res.lang"]._activate_lang("ro_RO")
        self.env["ir.module.module"]._load_module_terms(["base", "l10n_ro", "l10n_ro_report_common"], ["ro_RO"])
        self.capture_screenshots(
            [
                {
                    "url": f"action={action_company.id}&id={self.env.company.id}&model=res.company&view_type=form",
                    "name": "01_capital_social.png",
                    "wait": ".o_form_view",
                    "highlight": "div[name='l10n_ro_share_capital']",
                },
                {
                    "url": f"action={action_bank.id}&id={self.bank_ron.id}&model=res.partner.bank&view_type=form",
                    "name": "02_cont_bancar.png",
                    "wait": ".o_form_view",
                    "highlight": "div[name='l10n_ro_print_report']",
                },
                {
                    "url": f"action={action_bank.id}&model=res.partner.bank&view_type=list",
                    "name": "03_lista_conturi_bancare.png",
                    "wait": ".o_list_view",
                    # antetul coloanei ar ieși trunchiat la lățimea implicită
                    "eval": (
                        "const s = document.createElement('style');"
                        "s.textContent = 'th[data-name=l10n_ro_print_report], th[data-name=l10n_ro_print_report] * "
                        "{white-space: normal !important; overflow: visible !important; text-overflow: clip !important}';"
                        "document.head.appendChild(s)"
                    ),
                    "highlight": "th[data-name='l10n_ro_print_report']",
                },
                {"html": self._header_html(), "name": "04_antet_raport.png", "full": True},
            ]
        )
