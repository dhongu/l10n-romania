# ©  2026 Terrabit
# See README.rst file on addons root folder for license details
#
# Capturi de ecran pentru fișa „Acțiuni pe UIT-ul eTransport al unui lot de transferuri”.
#
# Seedează un lot cu două livrări cu UIT validat, fără apel la ANAF, și pozează fila „Documente eTransport”:
# o dată cu butoanele de acțiune marcate (fișa) și o dată fără marcaje (bannerul Apps Store).
#
# Rulare — RESTRÂNSĂ LA CLASĂ, altfel se rescriu capturile tuturor modulelor cu test de fișe:
#   ./odoo/odoo-bin -c odoo.conf -d <db> -i l10n_ro_etransport_uit_actions_batch,l10n_ro_doc_screenshots \
#       --test-tags=/l10n_ro_etransport_uit_actions_batch:TestEtransportUitActionsBatchScreenshots --stop-after-init
import unittest

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None


@tagged("-at_install", "post_install", "fise_screenshots")
class TestEtransportUitActionsBatchScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_etransport_uit_actions_batch"

    # interfața mărită de două ori, ca textul să rămână clar în fereastra mică a bannerului
    _BANNER_JS = "document.documentElement.style.zoom = '2'"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        company = cls.prepare_ro_company(name="Distribuție Demo SRL")
        env = cls.env
        ro = env.ref("base.ro")
        admin = env.ref("base.user_admin")
        # fusul orar al operatorului: altfel data planificată apare în UTC, cu ora de noapte
        admin.write({"company_ids": [(4, company.id)], "company_id": company.id, "tz": "Europe/Bucharest"})
        for xmlid in ("stock.group_stock_user", "stock.group_stock_manager"):
            admin.group_ids = [(4, env.ref(xmlid).id)]

        company.l10n_ro_edi_access_token = "test-token"
        # starea declarației și tab-ul eTransport există doar pentru țara fiscală RO
        company.account_fiscal_country_id = ro

        cls.warehouse = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
        # numele implicite ale companiei de test („company_1_data”) ar apărea pe fiecare transfer
        cls.warehouse.write({"name": "Depozit Central", "code": "DC", "partner_id": company.partner_id.id})
        cls.warehouse.out_type_id.name = "Livrări"
        if "auto_batch" in cls.warehouse.out_type_id._fields:
            cls.warehouse.out_type_id.auto_batch = False

        cls.customer = env["res.partner"].create(
            {
                "name": "Magazinul Tehnic SRL",
                "street": "Strada General Traian Moșoiu 24",
                "city": "Brașov",
                "zip": "500024",
                "state_id": env.ref("base.RO_BV").id,
                "country_id": ro.id,
            }
        )
        cls.product = env["product.product"].create(
            {"name": "Laptop 15 inch", "type": "consu", "weight": 2.0, "hs_code": "8471.30.00"}
        )

        cls.batch = env["stock.picking.batch"].create(
            {
                "picking_ids": [(6, 0, (cls._create_delivery(10) | cls._create_delivery(4)).ids)],
                "picking_type_id": cls.warehouse.out_type_id.id,
                "company_id": company.id,
                "l10n_ro_edi_stock_vehicle_number": "BV 12 RCT",
            }
        )
        cls.batch.action_confirm()
        cls.batch._l10n_ro_edi_stock_create_document_stock_validated(
            {"l10n_ro_edi_stock_load_id": 6001, "l10n_ro_edi_stock_uit": "ACDEFHJKLMNPQR92", "raw_xml": "<eTransport/>"}
        )
        env.flush_all()

    @classmethod
    def _create_delivery(cls, qty):
        """Livrare confirmată, cu cantitatea pregătită."""
        customers = cls.env.ref("stock.stock_location_customers")
        picking = cls.env["stock.picking"].create(
            {
                "partner_id": cls.customer.id,
                "picking_type_id": cls.warehouse.out_type_id.id,
                "location_id": cls.warehouse.lot_stock_id.id,
                "location_dest_id": customers.id,
                "l10n_ro_edi_stock_required": True,
                "move_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": cls.product.id,
                            "product_uom_qty": qty,
                            "product_uom": cls.product.uom_id.id,
                            "location_id": cls.warehouse.lot_stock_id.id,
                            "location_dest_id": customers.id,
                        },
                    )
                ],
            }
        )
        picking.action_confirm()
        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
        return picking

    def test_capture_fise(self):
        action = self.env.ref("stock_picking_batch.stock_picking_batch_action")
        shot = {
            "url": f"action={action.id}&id={self.batch.id}&model=stock.picking.batch&view_type=form",
            "wait": ".o_form_view",
            "click_btn": ".nav-link:has-text('Documente eTransport')",
            "wait_after": "div[name='l10n_ro_edi_stock_document_ids']",
            # responsabilul vine din utilizatorul de test, irelevant aici
            "hide_fields": ["user_id"],
            "settle": 2500,
        }
        self.capture_screenshots(
            [
                # Pasul 1 — UIT-ul validat și butoanele Șterge UIT, Confirmă UIT, Schimbă vehiculul
                dict(
                    shot,
                    name="01_lot_uit_butoane.png",
                    highlight=["button[name='action_l10n_ro_etransport_open_action_wizard'] >> visible=true"],
                ),
            ],
            hide_systray=True,
        )
        # Același ecran pentru bannerul Apps Store (banner.json): fără marcaje și mărit de două ori
        self.capture_screenshots(
            [dict(shot, name="banner_uit.png", eval=self._BANNER_JS)],
            viewport=(1500, 1300),
            hide_systray=True,
        )
