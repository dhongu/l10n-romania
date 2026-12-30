# © 2026 Terrabit
# See README.rst file on addons root folder for license details
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestReportAddresses(TransactionCase):
    def test_delivery_addresses_have_no_icons(self):
        partner = self.env["res.partner"].create(
            {"name": "Client SRL", "street": "Client Street 1", "phone": "0744000000"}
        )
        warehouse = self.env["stock.warehouse"].search([("company_id", "=", self.env.company.id)], limit=1)
        warehouse.partner_id.write({"street": "Depot Street 2", "phone": "0211000000"})
        picking = self.env["stock.picking"].create(
            {
                "partner_id": partner.id,
                "picking_type_id": warehouse.out_type_id.id,
                "location_id": warehouse.lot_stock_id.id,
                "location_dest_id": self.env.ref("stock.stock_location_customers").id,
            }
        )

        html = (
            self.env["ir.actions.report"]
            ._render_qweb_html("l10n_ro_picking_report_online.report_delivery", picking.ids)[0]
            .decode()
        )

        self.assertIn("Client Street 1", html)
        self.assertIn("Depot Street 2", html)
        self.assertNotRegex(
            html,
            r'data-icon="(location_on|phone|smartphone|public|mail)"',
            "the PDF engine prints the icon names as text",
        )
