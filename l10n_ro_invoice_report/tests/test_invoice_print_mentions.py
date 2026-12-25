# © 2026 Terrabit / Deltatech
# License OPL-1

from odoo import Command, fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestInvoicePrintMentions(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # other modules of the suite refuse to post an invoice without a full Romanian address
        cls.partner_a.write(
            {
                "country_id": cls.env.ref("base.ro").id,
                "state_id": cls.env.ref("base.RO_B").id,
                "city": "Bucuresti",
                "street": "Strada Test 1",
            }
        )

    def _create_invoice_with_discount(self):
        return self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner_a.id,
                "invoice_date": fields.Date.from_string("2026-03-15"),
                "invoice_line_ids": [
                    Command.create({"product_id": self.product_a.id, "price_unit": 100.0, "discount": 10.0})
                ],
            }
        )

    def _render(self, move):
        report = self.env.ref("account.account_invoices")
        html = self.env["ir.actions.report"].with_context(lang="en_US")._render_qweb_html(report, move.ids)[0]
        return html.decode()

    def test_credit_note_prints_corrected_invoice(self):
        invoice = self._create_invoice_with_discount()
        invoice.action_post()
        refund = invoice._reverse_moves([{"invoice_date": fields.Date.from_string("2026-03-20")}])
        refund.action_post()

        html = self._render(refund)
        self.assertIn('name="reversed_entry"', html)
        self.assertIn(invoice.name, html)
        self.assertNotIn('name="reversed_entry"', self._render(invoice))

    def test_unit_price_header_mentions_discount(self):
        invoice = self._create_invoice_with_discount()
        self.env.company.show_undiscounted_price_on_invoice = False
        self.assertIn('name="price_after_discount"', self._render(invoice))

        self.env.company.show_undiscounted_price_on_invoice = True
        self.assertNotIn('name="price_after_discount"', self._render(invoice))

    def test_validity_mention_only_on_non_draft(self):
        invoice = self._create_invoice_with_discount()
        self.assertNotIn('name="legal_text"', self._render(invoice))
        invoice.action_post()
        self.assertIn('name="legal_text"', self._render(invoice))
