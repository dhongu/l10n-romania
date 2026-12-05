# Copyright (C) 2026 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
from odoo.tests import tagged

from odoo.addons.l10n_ro_stock_account.tests.common import TestROStockCommon


@tagged("post_install", "-at_install")
class TestStockAccountingCheck(TestROStockCommon):
    """The stock side of the check against account 371.

    20.0 signs `stock.move.value` (negative on the outgoing moves); the report
    has to subtract a delivery from the stock, not add it.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # l10n_ro_efactura_enhancement refuses to post an invoice for a partner
        # without a full Romanian address; the CI installs it together with this module
        (cls.customer_1 | cls.supplier_1).write(
            {
                "country_id": cls.env.ref("base.ro").id,
                "state_id": cls.env.ref("base.RO_B").id,
                "city": "București",
                "street": "Strada Test 1",
            }
        )

    def _report_line(self, **vals):
        report = self.env["stock.accounting.check"].create(
            {
                "account_id": self.account_valuation.id,
                "product_id": self.product_fifo.id,
                "interval": False,
                **vals,
            }
        )
        report.do_compute_product()
        return report.line_ids.filtered(lambda line: line.product_id == self.product_fifo)

    def _receive_and_deliver(self):
        self.create_purchase(
            {
                "partner_id": "supplier_1",
                "product_id": "product_fifo",
                "qty": 10,
                "stock_qty": 10,
                "inv_qty": 10,
                "price": 100,
                "inv_price": 100,
                "index": "chk",
            }
        )
        self.create_sale_order(
            {
                "partner_id": "customer_1",
                "product_id": "product_fifo",
                "qty": 4,
                "stock_qty": 4,
                "inv_qty": 4,
                "price": 150,
                "advance": 0,
                "index": "chk",
            }
        )
        self.env.flush_all()

    def test_delivery_reduces_the_stock_side(self):
        self._receive_and_deliver()
        line = self._report_line()
        self.assertEqual(len(line), 1)
        self.assertAlmostEqual(line.quantity_svl, 6)
        self.assertAlmostEqual(line.amount_svl, 600)
        self.assertAlmostEqual(line.amount_aml, 600)

    def test_line_details_and_no_difference(self):
        self._receive_and_deliver()
        line = self._report_line(line_details=True)
        self.assertEqual(len(line.move_ids), 2)
        self.assertTrue(line.aml_ids)
        self.assertTrue(all(aml.account_id == self.account_valuation for aml in line.aml_ids))
        # without a product filter only the products with a difference are listed
        report = self.env["stock.accounting.check"].create({"account_id": self.account_valuation.id, "interval": False})
        report.do_compute_product()
        self.assertNotIn(self.product_fifo, report.line_ids.product_id)
