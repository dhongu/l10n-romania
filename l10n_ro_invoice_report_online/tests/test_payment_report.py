# © 2026 Terrabit
# See README.rst file on addons root folder for license details
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPaymentReport(TransactionCase):
    def test_payment_addresses_have_no_icons(self):
        partner = self.env["res.partner"].create(
            {"name": "Client SRL", "street": "Partner Street 1", "phone": "0744000000"}
        )
        self.env.company.partner_id.write({"street": "Company Street 3", "phone": "0211000000"})
        journal = self.env["account.journal"].create({"name": "Cash Test", "type": "cash", "code": "CSHT"})
        payment = self.env["account.payment"].create(
            {
                "payment_type": "outbound",
                "partner_type": "supplier",
                "partner_id": partner.id,
                "amount": 10.0,
                "journal_id": journal.id,
            }
        )

        html = (
            self.env["ir.actions.report"]
            ._render_qweb_html("l10n_ro_invoice_report_online.report_payment", payment.ids)[0]
            .decode()
        )

        self.assertIn("Partner Street 1", html)
        self.assertIn("Company Street 3", html)
        self.assertNotRegex(
            html,
            r'data-icon="(location_on|phone|smartphone|public|mail)"',
            "the PDF engine prints the icon names as text",
        )
