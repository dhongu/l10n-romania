# ©  2026 Terrabit
# See README.rst file on addons root folder for license details
"""Avizul Online: coloana „Data expirării” lângă lot, doar când lotul are dată de expirare."""

from datetime import datetime

from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestReportExpiry(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.group_ids |= (
            cls.env.ref("stock.group_production_lot")
            | cls.env.ref("stock.group_lot_on_delivery_slip")
            | cls.env.ref("product_expiry.group_expiry_date_on_delivery_slip")
        )
        cls.warehouse = cls.env["stock.warehouse"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.partner = cls.env["res.partner"].create({"name": "Client Aviz Expirare"})
        cls.product = cls.env["product.product"].create(
            {
                "name": "Iaurt Aviz",
                "is_storable": True,
                "tracking": "lot",
                "use_expiration_date": True,
            }
        )

    def _delivery(self, lot):
        stock = self.warehouse.lot_stock_id
        self.env["stock.quant"]._update_available_quantity(self.product, stock, 5, lot_id=lot)
        picking = self.env["stock.picking"].create(
            {
                "picking_type_id": self.warehouse.out_type_id.id,
                "partner_id": self.partner.id,
                "location_id": stock.id,
                "location_dest_id": self.env.ref("stock.stock_location_customers").id,
                "move_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product.id,
                            "product_uom_qty": 2,
                            "location_id": stock.id,
                            "location_dest_id": self.env.ref("stock.stock_location_customers").id,
                        },
                    )
                ],
            }
        )
        picking.action_confirm()
        picking.action_assign()
        return picking

    def _render(self, picking):
        html, _type = self.env["ir.actions.report"]._render_qweb_html(
            "l10n_ro_picking_report_online.report_delivery", picking.ids
        )
        return html.decode()

    def test_expiry_date_column(self):
        lot = self.env["stock.lot"].create(
            {"name": "LOT-EXP-1", "product_id": self.product.id, "expiration_date": datetime(2027, 3, 15, 10, 0)}
        )
        html = self._render(self._delivery(lot))
        self.assertIn("LOT-EXP-1", html)
        self.assertRegex(html, "Expiration Date|Data expir")
        # the date follows the format of the language of the database (en_US or ro_RO)
        self.assertRegex(html, r"03/15/2027|15\.03\.2027|15/03/2027")

    def test_no_column_without_expiry_date(self):
        lot = self.env["stock.lot"].create({"name": "LOT-FARA-EXP", "product_id": self.product.id})
        lot.expiration_date = False
        html = self._render(self._delivery(lot))
        self.assertIn("LOT-FARA-EXP", html)
        self.assertNotRegex(html, "Expiration Date|Data expir")
