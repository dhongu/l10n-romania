# Copyright (C) 2025 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

import re

from odoo.tests.common import TransactionCase

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class TestL10nRoStockPickingReport(TransactionCase):
    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        super().setUpClass()
        # Basic partner for customer/supplier
        cls.partner_customer = cls.env["res.partner"].create({"name": "Client SRL"})
        cls.partner_supplier = cls.env["res.partner"].create({"name": "Furnizor SRL"})
        cls.env.user.group_ids += cls.env.ref("stock.group_stock_multi_locations")
        # Simple storable product
        cls.env.company.logo = False
        cls.product = cls.env["product.product"].create(
            {
                "name": "Produs Test",
                "is_storable": True,
                "standard_price": 10.0,
                "list_price": 20.0,
            }
        )

        # Picking types (must exist from stock module setup)
        cls.picking_type_out = cls.env["stock.picking.type"].search([("code", "=", "outgoing")], limit=1)
        cls.picking_type_in = cls.env["stock.picking.type"].search([("code", "=", "incoming")], limit=1)
        cls.picking_type_int = cls.env["stock.picking.type"].search([("code", "=", "internal")], limit=1)
        if not cls.picking_type_int:
            cls.picking_type_int = cls.env["stock.picking.type"].create(
                {
                    "name": "Internal Transfer",
                    "code": "internal",
                    "use_create_lots": True,
                    "use_existing_lots": True,
                    "sequence_code": "INT1",
                    "default_location_src_id": cls.env.ref("stock.stock_location_stock").id,
                    "default_location_dest_id": cls.env.ref("stock.stock_location_stock").id,
                }
            )

        assert cls.picking_type_out and cls.picking_type_in and cls.picking_type_int, "Picking types missing"

    # -----------------------------
    # Helpers
    # -----------------------------
    def _create_picking(self, picking_type, qty=1.0, partner=None, scheduled_date="2025-01-15"):
        picking_vals = {
            "picking_type_id": picking_type.id,
            "location_id": picking_type.default_location_src_id.id,
            "location_dest_id": picking_type.default_location_dest_id.id,
            "origin": "TEST",
            "scheduled_date": scheduled_date,
        }
        if partner:
            picking_vals["partner_id"] = partner.id
        picking = self.env["stock.picking"].create(picking_vals)
        move = self.env["stock.move"].create(
            {
                "product_id": self.product.id,
                "product_uom_qty": qty,
                "uom_id": self.product.uom_id.id,
                "picking_id": picking.id,
                "location_id": picking.location_id.id,
                "location_dest_id": picking.location_dest_id.id,
            }
        )

        picking.action_assign()
        for move in picking.move_ids:
            if move.product_uom_qty > 0 and move.product_qty == 0:
                move._set_quantity_done(move.product_uom_qty)
        picking.move_ids.picked = True
        picking._action_done()

        return picking

    def _render_report_html(self, action_xmlid, record):
        """Render report to HTML and return as decoded string."""

        html_bytes, _ = self.env["ir.actions.report"]._render_qweb_html(action_xmlid, [record.id])
        return html_bytes.decode("utf-8") if isinstance(html_bytes, (bytes, bytearray)) else str(html_bytes)

    # -----------------------------
    # Single picking reports
    # -----------------------------
    def test_report_delivery(self):
        picking = self._create_picking(self.picking_type_out, qty=2.0, partner=self.partner_customer)
        html = self._render_report_html("l10n_ro_picking_report.action_report_delivery", picking)
        # Basic sanity checks: title and company/customer blocks from templates
        self.assertIn("Delivery:", html)
        self.assertIn("Company", html)
        self.assertIn("Customer", html)

    def test_report_delivery_with_price(self):
        picking = self._create_picking(self.picking_type_out, qty=1.0, partner=self.partner_customer)
        html = self._render_report_html("l10n_ro_picking_report.action_report_delivery_price", picking)
        # Presence of the same blocks; price columns may be empty without SO link, but template should render
        self.assertIn("Delivery:", html)
        self.assertIn("Price", html)
        self.assertIn("Amount", html)

    def test_delivery_price_fallback_without_sale_order(self):
        """Livrare fără comandă de vânzare (ex. aviz): prețul cade pe lista de prețuri / list_price."""
        picking = self._create_picking(self.picking_type_out, qty=2.0, partner=self.partner_customer)
        move = picking.move_ids[0]
        self.assertFalse(move.sale_line_id)
        handler = self.env["report.l10n_ro_picking_report.report_delivery_price"]
        res = handler._get_line(move)
        self.assertAlmostEqual(res["price"], 20.0, places=2)
        self.assertAlmostEqual(res["amount"], 40.0, places=2)
        self.assertAlmostEqual(res["amount_tax"], res["amount"] + res["tax"], places=2)
        totals = handler._get_totals(picking.move_ids)
        self.assertAlmostEqual(totals["amount"], 40.0, places=2)

    def _make_box_uom(self, name="Cutie 13 kg (livrare)"):
        return self.env["uom.uom"].create(
            {"name": name, "relative_uom_id": self.product.uom_id.id, "relative_factor": 13.0}
        )

    def test_delivery_price_with_packaging_uom_without_sale_order(self):
        """Avizul fără comandă de vânzare trebuie calculat în unitatea documentului.

        `product.list_price` e per unitatea de referință (20 lei/kg), iar cantitatea
        folosită la calculul taxelor era `move.product_qty` — tot în unitatea de
        referință — deși prețul din lista de prețuri venea deja per cutie. Amestecul
        dădea o valoare de 13 ori mai mare decât rândul tipărit, fără nicio eroare.
        """
        self.env["ir.config_parameter"].sudo().set_bool("stock.propagate_uom", True)
        uom_box = self._make_box_uom()
        picking = self.env["stock.picking"].create(
            {
                "picking_type_id": self.picking_type_out.id,
                "location_id": self.picking_type_out.default_location_src_id.id,
                "location_dest_id": self.picking_type_out.default_location_dest_id.id,
                "partner_id": self.partner_customer.id,
            }
        )
        move = self.env["stock.move"].create(
            {
                "product_id": self.product.id,
                "product_uom_qty": 3.0,
                "uom_id": uom_box.id,
                "picking_id": picking.id,
                "location_id": picking.location_id.id,
                "location_dest_id": picking.location_dest_id.id,
            }
        )
        picking.action_confirm()
        move.quantity = move.product_uom_qty
        picking.move_ids.picked = True
        picking._action_done()

        self.assertAlmostEqual(move.quantity, 3.0)
        self.assertAlmostEqual(move.product_qty, 39.0)

        handler = self.env["report.l10n_ro_picking_report.report_delivery_price"]
        res = handler._get_line(move)
        # 20 lei/kg × 13 kg = 260 lei cutia
        self.assertAlmostEqual(res["price"], 260.0, places=2, msg="prețul trebuie exprimat per cutie")
        self.assertAlmostEqual(res["amount"], 780.0, places=2, msg="valoarea = 3 cutii × 260 lei, nu 39 kg × 260 lei")
        self.assertAlmostEqual(res["amount"], res["price"] * move.quantity, places=2)

    def test_delivery_price_with_packaging_uom_from_sale_order(self):
        """Și avizul emis dintr-o comandă de vânzare în cutii trebuie să se închidă.

        Prețul venea de pe linia comenzii (per cutie), iar cantitatea din
        `move.product_qty` (în kg). Testul acoperă ambele configurări de
        `stock.propagate_uom`, fiindcă ele schimbă unitatea de pe mișcare.
        """
        for propagate in ("1", "0"):
            with self.subTest(propagate_uom=propagate):
                self.env["ir.config_parameter"].sudo().set_bool("stock.propagate_uom", propagate == "1")
                uom_box = self._make_box_uom(f"Cutie 13 kg (SO {propagate})")
                order = self.env["sale.order"].create(
                    {
                        "partner_id": self.partner_customer.id,
                        "order_line": [
                            (
                                0,
                                0,
                                {
                                    "product_id": self.product.id,
                                    "product_uom_qty": 3.0,
                                    "product_uom_id": uom_box.id,
                                    "price_unit": 260.0,
                                    "tax_ids": [(6, 0, [])],
                                },
                            )
                        ],
                    }
                )
                order.action_confirm()
                picking = order.picking_ids[:1]
                self.assertTrue(picking, "comanda de vânzare nu a generat livrare")
                for move in picking.move_ids:
                    move.quantity = move.product_uom_qty
                picking.move_ids.picked = True
                picking._action_done()

                move = picking.move_ids[0]
                handler = self.env["report.l10n_ro_picking_report.report_delivery_price"]
                res = handler._get_line(move)
                printed_qty = move.quantity or move.product_uom_qty
                self.assertAlmostEqual(
                    res["amount"],
                    780.0,
                    places=2,
                    msg="valoarea avizului trebuie să fie 3 cutii × 260 lei, indiferent de unitatea mișcării",
                )
                self.assertAlmostEqual(
                    res["amount"],
                    res["price"] * printed_qty,
                    places=2,
                    msg="prețul unitar și cantitatea tipărită trebuie să fie în aceeași unitate",
                )

    def test_report_delivery_notice_title(self):
        """Livrarea marcată ca aviz se tipărește cu titlul de aviz de însoțire."""
        if "l10n_ro_notice" not in self.env["stock.picking"]._fields:
            self.skipTest("l10n_ro_stock_account is not installed (no l10n_ro_notice field)")
        picking = self._create_picking(self.picking_type_out, qty=1.0, partner=self.partner_customer)
        picking.l10n_ro_notice = True
        html = self._render_report_html("l10n_ro_picking_report.action_report_delivery_price", picking)
        self.assertIn("Goods Dispatch Note:", html)
        self.assertNotIn("Delivery:", html)

    def test_report_reception(self):
        picking = self._create_picking(self.picking_type_in, qty=3.0, partner=self.partner_supplier)
        html = self._render_report_html("l10n_ro_picking_report.action_report_reception", picking)
        self.assertIn("Reception:", html)
        self.assertIn("Supplier", html)
        self.assertIn(self.product.display_name, html)

    def test_report_reception_no_tax(self):
        picking = self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        html = self._render_report_html("l10n_ro_picking_report.action_report_reception_no_tax", picking)
        self.assertIn("Reception:", html)

    def test_report_reception_sale_price(self):
        picking = self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        html = self._render_report_html("l10n_ro_picking_report.action_report_reception_sale_price", picking)
        self.assertIn("Reception:", html)
        # Template includes Sale Price column
        self.assertIn("Sale price", html)

    def test_report_internal_transfer(self):
        picking = self._create_picking(self.picking_type_int, qty=1.0)
        try:
            html = self._render_report_html("l10n_ro_picking_report.action_report_internal_transfer", picking)
        except Exception as e:
            if "rlPyCairo" in str(e) or "_rl_renderPM" in str(e) or "barcode" in str(e).lower():
                self.skipTest("rlPyCairo not installed, skipping barcode render test")
            raise
        # For internal, the title prints the picking type name followed by ':'
        self.assertIn(self.picking_type_int.name, html)
        self.assertIn("Location source", html)
        self.assertIn("Location destination", html)

    def test_report_consume_voucher(self):
        # Use internal picking; template will still render consume table/signature
        picking = self._create_picking(self.picking_type_int, qty=2.0)
        html = self._render_report_html("l10n_ro_picking_report.action_report_consume_voucher", picking)
        self.assertIn("Consume", html)  # generic text in section ids/titles
        self.assertIn("Signature", html)  # signature block wording

    def _render_internal_transfer(self, picking):
        try:
            return self._render_report_html("l10n_ro_picking_report.action_report_internal_transfer", picking)
        except Exception as e:
            if "rlPyCairo" in str(e) or "_rl_renderPM" in str(e) or "barcode" in str(e).lower():
                self.skipTest("rlPyCairo not installed, skipping barcode render test")
            raise

    def test_internal_transfer_scanned_product_is_printed(self):
        """Un produs adăugat prin scanare apare pe documentul validat și intră în total.

        Linia scanată fără mișcare creează o mișcare cu cererea 0 (`product_qty` 0). Filtrul
        pe cerere scotea produsul de pe documentul validat, care ieșea gol, cu total 0.
        """
        picking = self.env["stock.picking"].create(
            {
                "picking_type_id": self.picking_type_int.id,
                "location_id": self.picking_type_int.default_location_src_id.id,
                "location_dest_id": self.picking_type_int.default_location_dest_id.id,
            }
        )
        self.env["stock.move.line"].create(
            {
                "picking_id": picking.id,
                "product_id": self.product.id,
                "uom_id": self.product.uom_id.id,
                "quantity": 3.0,
                "location_id": picking.location_id.id,
                "location_dest_id": picking.location_dest_id.id,
            }
        )
        picking.move_ids.picked = True
        picking._action_done()
        move = picking.move_ids
        self.assertEqual(move.state, "done")
        self.assertEqual(move.product_qty, 0.0, "precondiție: mișcarea scanată nu are cerere")

        html = self._render_internal_transfer(picking)
        self.assertIn(self.product.display_name, html)

        handler = self.env["report.l10n_ro_picking_report.report_internal_transfer"]
        self.assertAlmostEqual(handler._get_totals(picking.move_ids)["amount"], handler._get_line(move)["amount"])

    def test_delegate_on_internal_transfer_and_consume_voucher(self):
        """Delegatul apare la semnătura de recepție pe nota de transfer și pe bonul de consum."""
        picking = self._create_picking(self.picking_type_int, qty=1.0)
        picking.delegate_id = self.env["res.partner"].create({"name": "Ion Delegat"})
        self.assertIn("Ion Delegat", self._render_internal_transfer(picking))
        html = self._render_report_html("l10n_ro_picking_report.action_report_consume_voucher", picking)
        self.assertIn("Ion Delegat", html)

    # -----------------------------
    # Cumulative reports
    # -----------------------------
    def test_report_cumulative_internal_transfer(self):
        # Create a couple of done internal moves in date range
        self._create_picking(self.picking_type_int, qty=1.0)
        self._create_picking(self.picking_type_int, qty=2.0)
        wiz = self.env["stock.picking.cumulative"].create(
            {
                "picking_type_id": self.picking_type_int.id,
                "report_id": self.env.ref("l10n_ro_picking_report.action_report_c_internal_transfer").id,
            }
        )
        # Fill move_ids through button_show domain or directly
        wiz.button_show()
        html = self._render_report_html("l10n_ro_picking_report.action_report_c_internal_transfer", wiz)
        self.assertIn("Quantity", html)
        self.assertIn("Product", html)

    # -----------------------------
    # Tests for l10n_ro_sale_price fix
    # -----------------------------
    def test_sale_price_stored_at_reception(self):
        """La validarea recepției, l10n_ro_sale_price trebuie populat cu list_price curent."""
        self.product.list_price = 25.0
        picking = self._create_picking(self.picking_type_in, qty=2.0, partner=self.partner_supplier)
        for move in picking.move_ids:
            self.assertAlmostEqual(
                move.l10n_ro_sale_price,
                25.0,
                msg="l10n_ro_sale_price trebuie să fie egal cu list_price la momentul recepției",
            )

    def test_sale_price_not_affected_by_later_price_change(self):
        """Modificarea list_price după recepție nu trebuie să afecteze l10n_ro_sale_price stocat."""
        self.product.list_price = 30.0
        picking = self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        # Modificăm prețul de vânzare după recepție
        self.product.list_price = 99.0
        for move in picking.move_ids:
            self.assertAlmostEqual(
                move.l10n_ro_sale_price,
                30.0,
                msg="l10n_ro_sale_price nu trebuie modificat după schimbarea list_price",
            )
            # list_price curent este diferit
            self.assertAlmostEqual(move.product_id.list_price, 99.0)

    def test_sale_price_used_in_report_values(self):
        """Raportul NIR trebuie să folosească l10n_ro_sale_price, nu list_price curent."""
        self.product.list_price = 40.0
        picking = self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        # Modificăm prețul după recepție
        self.product.list_price = 80.0
        report_model = self.env["report.abstract_report.reception_report"]
        for move in picking.move_ids:
            res = report_model._get_line(move)
            self.assertAlmostEqual(
                res["list_price"],
                40.0,
                msg="Raportul trebuie să folosească prețul stocat la recepție (40.0), nu cel curent (80.0)",
            )

    def test_reception_amount_with_packaging_uom(self):
        """Suma de pe NIR trebuie calculată cu prețul și cantitatea în ACEEAȘI unitate.

        `move.price_unit` vine în unitatea de referință a produsului (lei/kg), iar
        cantitatea de pe document e în unitatea liniei (cutii). Înmulțite ca atare,
        NIR-ul ieșea mai mic cu exact factorul unității — la Inedit, o recepție de
        1.344 de cutii a 13 kg la 2,90 lei/kg afișa 3.897,60 lei în loc de 50.668,80.

        Cazul apare DOAR cu `stock.propagate_uom = 1`. Implicit, Odoo convertește
        mișcarea în unitatea de referință a produsului (`_adjust_uom_quantities`),
        deci preț și cantitate ajung amândouă în kg și suma iese corectă — de aceea
        eroarea a trecut neobservată în configurația standard.
        """
        self.env["ir.config_parameter"].sudo().set_bool("stock.propagate_uom", True)
        uom_kg = self.product.uom_id
        uom_box = self.env["uom.uom"].create(
            {
                "name": "Cutie 13 kg (test)",
                "relative_uom_id": uom_kg.id,
                "relative_factor": 13.0,
            }
        )
        purchase = self.env["purchase.order"].create(
            {
                "partner_id": self.partner_supplier.id,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product.id,
                            "product_qty": 10.0,
                            "uom_id": uom_box.id,
                            "price_unit": 37.70,
                            "tax_ids": [(6, 0, [])],
                        },
                    )
                ],
            }
        )
        purchase.button_confirm()
        picking = purchase.picking_ids[:1]
        self.assertTrue(picking, "comanda de achiziție nu a generat recepție")
        for move in picking.move_ids:
            move.move_line_ids.quantity = move.product_uom_qty
        picking.move_ids.picked = True
        picking._action_done()

        move = picking.move_ids[0]
        # prețul de pe mișcare e per kg (unitatea de referință)
        self.assertAlmostEqual(move.price_unit, 37.70 / 13.0, places=4)
        # cantitatea de pe document e în cutii
        self.assertAlmostEqual(move.quantity, 10.0)
        self.assertAlmostEqual(move.product_qty, 130.0)

        res = self.env["report.abstract_report.reception_report"]._get_line(move)
        self.assertAlmostEqual(
            res["price"],
            37.70,
            places=2,
            msg="Prețul afișat trebuie să fie per cutie, nu per kg",
        )
        self.assertAlmostEqual(
            res["amount"],
            377.00,
            places=2,
            msg="Suma trebuie să fie 10 cutii × 37,70 lei, nu 10 × 2,90",
        )

    def _create_packaging_reception(self, price_unit=37.70, qty_boxes=10.0):
        """Recepție dintr-o comandă de achiziție exprimată în cutii de 13 kg.

        Returnează (picking, move, uom_box). Cazul are sens doar cu
        `stock.propagate_uom = 1`; altfel Odoo convertește mișcarea în kg.
        """
        self.env["ir.config_parameter"].sudo().set_bool("stock.propagate_uom", True)
        uom_box = self.env["uom.uom"].create(
            {
                "name": "Cutie 13 kg (test)",
                "relative_uom_id": self.product.uom_id.id,
                "relative_factor": 13.0,
            }
        )
        purchase = self.env["purchase.order"].create(
            {
                "partner_id": self.partner_supplier.id,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product.id,
                            "product_qty": qty_boxes,
                            "uom_id": uom_box.id,
                            "price_unit": price_unit,
                            "tax_ids": [(6, 0, [])],
                        },
                    )
                ],
            }
        )
        purchase.button_confirm()
        picking = purchase.picking_ids[:1]
        self.assertTrue(picking, "comanda de achiziție nu a generat recepție")
        for move in picking.move_ids:
            move.move_line_ids.quantity = move.product_uom_qty
        picking.move_ids.picked = True
        picking._action_done()
        return picking, picking.move_ids[0], uom_box

    def test_reception_quantity_column_in_document_uom(self):
        """Coloana „Cantitate" de pe NIR trebuie tipărită în unitatea documentului.

        Înainte, celula afișa `move.product_qty` — cantitatea convertită în unitatea
        de REFERINȚĂ (130 kg) — dar o eticheta cu unitatea documentului („Cutie"),
        deci rândul tipărit se citea „130 Cutie × 37,70 = 377,00": valoarea corectă,
        lângă o cantitate care nu se potrivea cu ea. Nimic nu semnala problema.
        """
        self.env.user.group_ids += self.env.ref("uom.group_uom")
        picking, move, uom_box = self._create_packaging_reception()
        self.assertAlmostEqual(move.quantity, 10.0)
        self.assertAlmostEqual(move.product_qty, 130.0)

        html = self._render_report_html("l10n_ro_picking_report.action_report_reception", picking)
        body = re.sub(r"\s+", " ", html)
        row = re.search(r"<tbody>(.*?)</tbody>", body)
        self.assertTrue(row, "raportul nu conține niciun rând de produs")
        cells = [c.strip() for c in re.sub(r"<[^>]+>", "|", row.group(1)).split("|") if c.strip()]
        self.assertIn("10.00", cells, f"cantitatea trebuie tipărită în cutii, nu în kg: {cells}")
        self.assertNotIn("130.0", cells, f"cantitatea în unitatea de referință nu are ce căuta pe NIR: {cells}")
        self.assertIn("377.00", cells, f"valoarea trebuie să rămână 10 × 37,70: {cells}")

    def test_reception_sale_price_in_document_uom(self):
        """„Preț vânzare" de pe NIR trebuie să fie tot pe unitatea documentului.

        `list_price` (și prețul din lista de prețuri a locației) sunt per unitatea de
        referință. Netransformate, NIR-ul punea pe același rând un preț de achiziție
        per cutie lângă un preț de vânzare per kg — două unități diferite în coloane
        alăturate, fără nicio eroare.
        """
        self.product.list_price = 5.0  # lei/kg
        picking, move, uom_box = self._create_packaging_reception()
        res = self.env["report.abstract_report.reception_report"]._get_line(move)
        self.assertAlmostEqual(
            res["list_price"], 65.0, places=2, msg="prețul de vânzare trebuie exprimat per cutie (5 lei/kg × 13)"
        )
        self.assertAlmostEqual(
            res["amount_sale"], 650.0, places=2, msg="valoarea la preț de vânzare = 10 cutii × 65 lei"
        )

    def test_reception_without_purchase_order_uom(self):
        """Și recepția FĂRĂ comandă de achiziție trebuie să calculeze în unitatea documentului.

        Aici prețul vine din valorizare (`move.value / move.quantity`), deci era deja
        per cutie; cantitatea folosită la calculul taxelor era însă `move.product_qty`
        (în kg), așa că valoarea ieșea de 13 ori mai mare decât rândul tipărit.
        """
        self.env["ir.config_parameter"].sudo().set_bool("stock.propagate_uom", True)
        uom_box = self.env["uom.uom"].create(
            {"name": "Cutie 13 kg (fara PO)", "relative_uom_id": self.product.uom_id.id, "relative_factor": 13.0}
        )
        picking = self.env["stock.picking"].create(
            {
                "picking_type_id": self.picking_type_in.id,
                "location_id": self.picking_type_in.default_location_src_id.id,
                "location_dest_id": self.picking_type_in.default_location_dest_id.id,
                "partner_id": self.partner_supplier.id,
            }
        )
        move = self.env["stock.move"].create(
            {
                "product_id": self.product.id,
                "product_uom_qty": 4.0,
                "uom_id": uom_box.id,
                "picking_id": picking.id,
                "location_id": picking.location_id.id,
                "location_dest_id": picking.location_dest_id.id,
                "price_unit": 2.90,  # lei/kg, ca pe mișcările generate de Odoo
            }
        )
        picking.action_confirm()
        move.move_line_ids.quantity = move.product_uom_qty
        picking.move_ids.picked = True
        picking._action_done()

        self.assertAlmostEqual(move.quantity, 4.0)
        self.assertAlmostEqual(move.product_qty, 52.0)

        res = self.env["report.abstract_report.reception_report"]._get_line(move)
        # costul produsului e 10 lei/kg, deci 130 lei pe o cutie de 13 kg
        self.assertAlmostEqual(res["price"], 130.0, places=2, msg="prețul trebuie exprimat per cutie")
        self.assertAlmostEqual(
            res["amount"],
            520.0,
            places=2,
            msg="valoarea = 4 cutii × 130 lei; înainte se înmulțea cu cele 52 de kg",
        )
        self.assertAlmostEqual(res["amount"], res["price"] * move.quantity, places=2)

    def test_reception_into_location_with_store_pricelist(self):
        """Recepția într-o locație cu listă de prețuri nu trebuie să crape.

        Apelul `_get_product_price(product, 1, False)` păstra al treilea argument
        pozițional din API-ul vechi (partenerul). În Odoo 19 semnătura nu îl mai
        acceptă, deci atât validarea recepției (`_action_done`) cât și randarea
        raportului cădeau cu `TypeError: _compute_price_rule() takes 3 positional
        arguments but 4 were given`.
        """
        pricelist = self.env["product.pricelist"].create(
            {"name": "Preț raft magazin", "currency_id": self.env.company.currency_id.id}
        )
        self.env["product.pricelist.item"].create(
            {
                "pricelist_id": pricelist.id,
                "applied_on": "0_product_variant",
                "product_id": self.product.id,
                "compute_price": "fixed",
                "fixed_price": 33.0,
            }
        )
        self.picking_type_in.default_location_dest_id.store_pricelist_id = pricelist.id
        try:
            picking = self._create_picking(self.picking_type_in, qty=2.0, partner=self.partner_supplier)
            move = picking.move_ids[0]
            # prețul de vânzare înghețat vine din lista de prețuri a locației, nu din list_price
            self.assertAlmostEqual(move.l10n_ro_sale_price, 33.0, places=2)
            html = self._render_report_html("l10n_ro_picking_report.action_report_reception_sale_price", picking)
            self.assertIn("Sale price", html)
        finally:
            self.picking_type_in.default_location_dest_id.store_pricelist_id = False

    def test_sale_price_not_set_for_outgoing(self):
        """l10n_ro_sale_price nu trebuie populat pentru livrări (outgoing)."""
        self.product.list_price = 50.0
        picking = self._create_picking(self.picking_type_out, qty=1.0, partner=self.partner_customer)
        for move in picking.move_ids:
            self.assertAlmostEqual(
                move.l10n_ro_sale_price,
                0.0,
                msg="l10n_ro_sale_price nu trebuie setat pentru livrări",
            )

    def test_report_cumulative_reception_sale_price(self):
        # Ensure some incoming moves exist
        self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        wiz = self.env["stock.picking.cumulative"].create(
            {
                "picking_type_id": self.picking_type_in.id,
                "report_id": self.env.ref("l10n_ro_picking_report.action_report_c_recep_sale_price").id,
            }
        )
        wiz.button_show()
        html = self._render_report_html("l10n_ro_picking_report.action_report_c_recep_sale_price", wiz)
        self.assertIn("Sale price", html)
        self.assertIn("Product", html)

    def test_doc_type_reaches_report_title(self):
        """`doc_type` setat în corpul `web.external_layout` ajunge în `report_title`.

        O recepție tipărită pe raportul de livrare (retur) trebuie să aibă titlul de
        livrare, iar o livrare tipărită pe NIR titlul de recepție — în 20.0 QWeb nu mai
        propagă `t-set`-urile imbricate direct în `t-call`, deci verificăm explicit.
        """
        incoming = self._create_picking(self.picking_type_in, qty=1.0, partner=self.partner_supplier)
        html = self._render_report_html("l10n_ro_picking_report.action_report_delivery", incoming)
        self.assertIn("Delivery:", html)
        self.assertNotIn("Reception:", html)
        outgoing = self._create_picking(self.picking_type_out, qty=1.0, partner=self.partner_customer)
        html = self._render_report_html("l10n_ro_picking_report.action_report_reception_no_tax", outgoing)
        self.assertIn("Reception:", html)
        self.assertNotIn("Delivery:", html)

    def test_reception_origin_is_vendor_reference(self):
        """Originea recepției din comanda de achiziție e referința furnizorului."""
        purchase = self.env["purchase.order"].create(
            {
                "partner_id": self.partner_supplier.id,
                "partner_ref": "FACT-2026-001",
                "order_line": [(0, 0, {"product_id": self.product.id, "product_qty": 2.0, "price_unit": 10.0})],
            }
        )
        purchase.button_confirm()
        self.assertEqual(purchase.picking_ids.origin, "FACT-2026-001")

    def test_invoice_from_sale_wizard_takes_delegate(self):
        """Factura creată din wizard-ul `sale.advance.payment.inv` preia delegatul livrării."""
        self.env["stock.quant"]._update_available_quantity(
            self.product, self.picking_type_out.default_location_src_id, 5.0
        )
        delegate = self.env["res.partner"].create({"name": "Delegat Test", "mean_transp": "B 01 ABC"})
        order = self.env["sale.order"].create(
            {
                "partner_id": self.partner_customer.id,
                "order_line": [(0, 0, {"product_id": self.product.id, "product_uom_qty": 2.0, "price_unit": 20.0})],
            }
        )
        order.action_confirm()
        picking = order.picking_ids
        picking.write({"delegate_id": delegate.id, "mean_transp": "B 01 ABC"})
        picking.move_ids.quantity = 2.0
        picking.move_ids.picked = True
        picking._action_done()
        wizard = (
            self.env["sale.advance.payment.inv"]
            .with_context(active_model="sale.order", active_ids=order.ids)
            .create({"advance_payment_method": "delivered"})
        )
        wizard.create_invoices()
        invoice = order.invoice_ids
        self.assertEqual(invoice.delegate_id, delegate)
        self.assertEqual(invoice.mean_transp, "B 01 ABC")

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
            ._render_qweb_html("l10n_ro_picking_report.report_delivery", picking.ids)[0]
            .decode()
        )

        self.assertIn("Client Street 1", html)
        self.assertIn("Depot Street 2", html)
        self.assertNotRegex(
            html,
            r'data-icon="(location_on|phone|smartphone|public|mail)"',
            "the PDF engine prints the icon names as text",
        )
