# Copyright (C) 2025 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

import logging

from lxml import etree

from odoo import Command
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import BinaryBytes, file_open

_logger = logging.getLogger(__name__)


@tagged("post_install", "-at_install")
class TestSaleOrderReport(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.logo = False
        # Partner
        cls.partner = cls.env["res.partner"].create(
            {
                "name": "Test Customer",
                "street": "Test Street 1",
                "city": "Bucharest",
                "country_id": cls.env.ref("base.ro").id,
                "email": "customer@example.com",
            }
        )

        # Simple 1x1 transparent PNG for product image_256
        # Odoo 20: Binary fields take raw bytes
        png_1x1 = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
            b"\x00\x00\x00\x0cIDATx\x9cc``\x00\x00\x00\x02\x00\x01\xe2!\xbc3\x00\x00\x00\x00IEND\xaeB`\x82"
        )

        cls.product = cls.env["product.product"].create(
            {
                "name": "Test Product",
                "list_price": 10.0,
                "image_256": png_1x1,
                "type": "consu",
            }
        )

        # Payment term with exactly two percent lines (50/50) so the template renders the "Transa" blocks
        # Provide the lines at creation time to avoid the default 100% line injected by the model's default.
        cls.pay_term = cls.env["account.payment.term"].create(
            {
                "name": "50/50",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "value": "percent",
                            "value_amount": 50.0,
                            "nb_days": 0,
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "value": "percent",
                            "value_amount": 50.0,
                            "nb_days": 30,
                        },
                    ),
                ],
            }
        )

        # Create a sale order with one line
        cls.so = cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "payment_term_id": cls.pay_term.id,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": cls.product.id,
                            "product_uom_qty": 2,
                            "price_unit": 10.0,
                            # Odoo 20: no "name" — a product without sales description gets an empty name
                        },
                    )
                ],
            }
        )

    def test_render_standard_sale_order_report_with_custom_columns(self):
        # Render the standard sale order report which our module customizes via xpath
        action = self.env.ref("sale.action_report_saleorder")
        html_bytes, _ = self.env["ir.actions.report"]._render_qweb_html(action, [self.so.id])
        html = html_bytes.decode("utf-8", errors="ignore")

        # Our template injects a numbering column header and a Customer label block
        self.assertIn("No.", html, "Expected 'No.' column header injected by l10n_ro_sale_order_report")
        self.assertIn("Customer", html, "Expected 'Customer' block injected by l10n_ro_sale_order_report")
        # Odoo 20: `name` is empty for a product without sales description; the product must still show
        tree = etree.fromstring(html, etree.HTMLParser())
        product_cells = tree.xpath("//td[@name='td_product_name']")
        self.assertTrue(product_cells, "The report must render the product cells")
        self.assertIn(
            "Test Product",
            "".join(product_cells[0].itertext()),
            "The product name must be printed in the product cell",
        )

        # # The image column should embed the product image as data URI
        # self.assertIn("data:image/", html, "Expected product image embedded as data URI in the report lines")

        # Since we set a 50/50 payment term with 2 lines, our template should render the "Transa:" labels
        self.assertIn("Transa:", html, "Expected 'Transa:' block rendered from payment terms")

        # Log for quick visual diagnostics when running tests with --log-level=info
        _logger.info("Rendered Sale Order report length: %s", len(html))

    def test_product_cell_keeps_standard_structure(self):
        # Only the text of the line is customized: the product image of the standard cell
        # and the elements other modules add there (e.g. a sketch) must still be printed.
        self.company.display_product_images_on_so = True
        # the standard cell prints `image_128`, computed from the main image
        with file_open("base/static/img/avatar_grey.png", "rb") as f:
            self.product.image_1920 = BinaryBytes(f.read())
        action = self.env.ref("sale.action_report_saleorder")
        html_bytes, _ = self.env["ir.actions.report"]._render_qweb_html(action, [self.so.id])
        tree = etree.fromstring(html_bytes, etree.HTMLParser())

        cell = tree.xpath("//td[@name='td_product_name']")[0]
        self.assertTrue(
            cell.xpath(".//div[contains(@class, 'o_product_name_cell')]"),
            "The standard name container of the cell must stay",
        )
        self.assertTrue(
            cell.xpath(".//img[contains(@class, 'o_sale_report_product_image')]"),
            "The product image of the standard cell must be printed",
        )
        self.assertIn("Test Product", "".join(cell.itertext()))

    def test_line_numbering_skips_notes_and_sections(self):
        # A section and a note interleaved with the products must not consume numbers:
        # the three product lines have to come out numbered 1, 2, 3.
        so = self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "order_line": [
                    (0, 0, {"display_type": "line_section", "name": "Section A"}),
                    (0, 0, {"product_id": self.product.id, "product_uom_qty": 1}),
                    (0, 0, {"display_type": "line_note", "name": "A note"}),
                    (0, 0, {"product_id": self.product.id, "product_uom_qty": 2}),
                    (0, 0, {"display_type": "line_section", "name": "Section B"}),
                    (0, 0, {"product_id": self.product.id, "product_uom_qty": 3}),
                ],
            }
        )
        self.assertTrue(self.company.counter_on_sale_order, "The counter column must be on for this test")

        action = self.env.ref("sale.action_report_saleorder")
        html_bytes, _ = self.env["ir.actions.report"]._render_qweb_html(action, [so.id])
        tree = etree.fromstring(html_bytes, etree.HTMLParser())

        numbers = ["".join(td.itertext()).strip() for td in tree.xpath("//td[@name='td_number']")]
        self.assertEqual(numbers, ["1", "2", "3"], "Only product lines should be numbered, consecutively")

        section_cells = tree.xpath("//td[@name='td_section_name']")
        self.assertTrue(section_cells, "The report must render section rows")
        self.assertTrue(
            all(int(td.get("colspan")) >= 4 for td in section_cells),
            "Section rows must span the custom numbering column",
        )

    def test_combo_row_spans_all_header_columns(self):
        # The combo row colspan must track the real header width: it starts from
        # the core colspan_count and grows by our custom columns, so with any
        # combination of optional columns the combo name cell plus the price
        # cell have to cover exactly one full table row.
        combo = self.env["product.combo"].create(
            {
                "name": "Combo content",
                "combo_item_ids": [(0, 0, {"product_id": self.product.id})],
            }
        )
        combo_product = self.env["product.product"].create(
            {
                "name": "Test Combo",
                "type": "combo",
                "combo_ids": [(6, 0, combo.ids)],
                "list_price": 10.0,
            }
        )
        so = self.env["sale.order"].create({"partner_id": self.partner.id})
        combo_line = self.env["sale.order.line"].create({"order_id": so.id, "product_id": combo_product.id})
        self.env["sale.order.line"].create(
            {
                "order_id": so.id,
                "product_id": self.product.id,
                "combo_item_id": combo.combo_item_ids.id,
                "linked_line_id": combo_line.id,
            }
        )
        self.assertTrue(self.company.counter_on_sale_order, "The counter column must be on for this test")

        action = self.env.ref("sale.action_report_saleorder")
        html_bytes, _ = self.env["ir.actions.report"]._render_qweb_html(action, [so.id])
        tree = etree.fromstring(html_bytes, etree.HTMLParser())

        header_cols = len(tree.xpath("//table[contains(@class, 'o_main_table')]/thead/tr/th"))
        combo_cells = tree.xpath("//td[@name='td_combo_name']")
        self.assertTrue(combo_cells, "The report must render the combo row")
        for td in combo_cells:
            # combo name cell + the price cell = one full row
            self.assertEqual(
                int(td.get("colspan")),
                header_cols - 1,
                "The combo row must span all header columns, including the custom ones",
            )

    def test_render_custom_proforma_template(self):
        # Ensure the custom proforma template compiles with a basic context
        qweb = self.env["ir.qweb"]
        values = {
            "doc": self.so.with_context(lang=self.so.partner_id.lang or self.env.lang),
            "docs": self.so,
            "proforma_type": "init",  # drive the percent path
        }
        html = qweb._render("l10n_ro_sale_order_report.saleorder_proforma_percent_document", values)
        self.assertTrue(html and isinstance(html, str), "Custom proforma template should render to a string")

    def _render_percent_proforma(self, proforma_type, term_lines):
        self.partner.lang = "en_US"
        term = self.env["account.payment.term"].create(
            {
                "name": "Test advance",
                "line_ids": [
                    Command.create({"value": "percent", "value_amount": amount, "nb_days": days})
                    for amount, days in term_lines
                ],
            }
        )
        self.so.payment_term_id = term
        action = self.env.ref(f"l10n_ro_sale_order_report.action_report_percent_proforma_{proforma_type}")
        html = self.env["ir.actions.report"]._render_qweb_html(action, self.so.ids)[0]
        return html.decode()

    def test_initial_proforma_uses_first_payment_line(self):
        html = self._render_percent_proforma("init", [(30.0, 0), (70.0, 30)])

        self.assertRegex(html, r">\s*30\s*</span>\s*%")
        self.assertNotRegex(html, r">\s*70\s*</span>\s*%")
        self.assertIn(self.partner.name, html)
        # the totals of the whole order are not repeated under the advance
        self.assertNotIn("so_total_summary", html)

    def test_final_proforma_prints_the_balance(self):
        # without deltatech_sale_payment the balance comes from the payment term
        html = self._render_percent_proforma("final", [(30.0, 0), (70.0, 30)])

        if "payment_amount" in self.env["sale.order"]._fields:
            self.skipTest("deltatech_sale_payment installed: the balance comes from the payments")
        self.assertIn("Balance", html)
        self.assertRegex(html, r">\s*70\s*</span>\s*%")

    def test_final_proforma_with_a_single_payment_line(self):
        html = self._render_percent_proforma("final", [(100.0, 30)])

        self.assertRegex(html, r">\s*100\s*</span>\s*%")
        self.assertNotIn("Balance", html)

    def test_proforma_type_reaches_the_document(self):
        # Odoo 20: a `t-set` in a `t-call` body is not visible in the called template
        term = [(30.0, 0), (70.0, 30)]

        self.assertNotIn("/2</span>", self._render_percent_proforma("init", term))
        self.assertIn("/2</span>", self._render_percent_proforma("final", term))

    def test_proforma_prints_the_invoicing_and_shipping_addresses(self):
        shipping = self.env["res.partner"].create(
            {"parent_id": self.partner.id, "type": "delivery", "street": "Warehouse Street 2"}
        )
        self.so.partner_shipping_id = shipping

        html = self._render_percent_proforma("init", [(30.0, 0), (70.0, 30)])

        self.assertIn("Shipping Address:", html)
        self.assertIn("Warehouse Street 2", html)

    def _render_pdf_body(self, order):
        # The PDF keeps only the header, the footer and the `article` nodes of the rendered HTML
        report = self.env.ref("sale.action_report_saleorder")
        html, _ = self.env["ir.actions.report"]._render_qweb_html(report, order.ids)
        bodies = report._prepare_html(html, report_model="sale.order")[0]
        self.assertEqual(len(bodies), len(order))
        return "".join(bodies)

    def test_pdf_body_prints_the_company_and_the_customer(self):
        self.partner.vat = "RO1234567897"
        self.company.partner_id.street = "Company Street 7"

        def check(state):
            body = self._render_pdf_body(self.so)
            for text in ("Test Customer", "Test Street 1", "RO1234567897", self.company.name, "Company Street 7"):
                self.assertIn(text, body, f"{text} is missing from the PDF of the {state}")
            self.assertNotIn('name="other_addresses"', body)

        check("quotation")
        self.so.action_confirm()
        check("order")

    def test_pdf_body_prints_the_invoicing_and_shipping_addresses(self):
        invoicing, shipping = self.env["res.partner"].create(
            [
                {"parent_id": self.partner.id, "type": "invoice", "street": "Office Street 3"},
                {"parent_id": self.partner.id, "type": "delivery", "street": "Warehouse Street 2"},
            ]
        )
        self.so.partner_shipping_id = shipping
        body = self._render_pdf_body(self.so)
        self.assertIn("Shipping Address", body)
        self.assertEqual(body.count("Warehouse Street 2"), 1)
        self.assertNotIn("Invoicing Address", body)

        self.so.partner_invoice_id = invoicing
        body = self._render_pdf_body(self.so)
        self.assertEqual(body.count("Office Street 3"), 1)
        self.assertEqual(body.count("Warehouse Street 2"), 1)
        self.assertIn("Test Street 1", body)

    def test_pdf_body_prints_the_recipient_of_another_module_once(self):
        # e.g. a customer module that prints the billing company instead of the buyer
        self.env["ir.ui.view"].create(
            {
                "name": "test recipient",
                "type": "qweb",
                "mode": "extension",
                "inherit_id": self.env.ref("sale.report_saleorder_document").id,
                "priority": 200,
                "arch": """
                    <xpath expr="//div[@id='address'] | //t[@t-set='address']" position="replace">
                        <t t-set="address"><div>Other Recipient</div></t>
                    </xpath>
                """,
            }
        )
        body = self._render_pdf_body(self.so)
        self.assertEqual(body.count("Other Recipient"), 1)
        self.assertNotIn("Test Street 1", body)

    def test_pdf_addresses_have_no_icons(self):
        self.partner.phone = "0744000000"
        self.company.partner_id.write({"street": "Company Street 3", "phone": "0211000000"})

        html = self._render_pdf_body(self.so)

        self.assertIn("Test Street 1", html)
        self.assertIn("Company Street 3", html)
        self.assertNotRegex(
            html,
            r'data-icon="(location_on|phone|smartphone|public|mail)"',
            "the PDF engine prints the icon names as text",
        )

    def test_final_proforma_without_payment_term_deducts_the_payment(self):
        if "payment_amount" not in self.env["sale.order"]._fields:
            self.skipTest("needs deltatech_sale_payment")
        self.partner.lang = "en_US"
        self.so.payment_term_id = False
        self.so.payment_amount = 5.0
        action = self.env.ref("l10n_ro_sale_order_report.action_report_percent_proforma_final")

        html = self.env["ir.actions.report"]._render_qweb_html(action, self.so.ids)[0].decode()

        self.assertIn("Balance", html)
        self.assertIn(f"{self.so.amount_total - 5.0:,.2f}", html)
        self.assertNotRegex(html, r">\s*100\s*</span>\s*%")
