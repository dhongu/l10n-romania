# © 2026 Terrabit
# See README.rst file on addons root folder for license details
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestReportCommonTemplates(TransactionCase):
    def test_company_address_has_no_icons(self):
        company = self.env.company
        company.partner_id.write({"street": "Company Street 3", "phone": "0211000000"})
        html = str(
            self.env["ir.qweb"]._render(
                "l10n_ro_report_common_online.report_address_company", {"res_company": company, "o": None}
            )
        )

        self.assertIn("Company Street 3", html)
        self.assertNotRegex(
            html,
            r'data-icon="(location_on|phone|smartphone|public|mail)"',
            "the PDF engine prints the icon names as text",
        )
