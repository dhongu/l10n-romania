from datetime import timedelta
from unittest.mock import patch

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

from odoo.addons.l10n_ro_edi.models.account_move import AccountMove as NativeAccountMove


@tagged("post_install", "-at_install")
class TestSpvResetNotIndexed(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create(
            {
                "name": "Test Partner SPV Reset",
                "country_id": cls.env.ref("base.ro").id,
                "state_id": cls.env.ref("base.RO_B").id,
                "city": "Bucuresti",
                "street": "Str. Test 1",
            }
        )
        cls.product = cls.env["product.product"].create({"name": "Test Product SPV Reset"})

    def _create_posted_invoice(self):
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "invoice_line_ids": [(0, 0, {"product_id": self.product.id, "quantity": 1, "price_unit": 100})],
            }
        )
        invoice.action_post()
        return invoice

    def _create_not_indexed_invoice(self, age=timedelta(hours=2)):
        invoice = self._create_posted_invoice()
        document = self.env["l10n_ro_edi.document"].sudo().create({"invoice_id": invoice.id, "state": "invoice_sent"})
        document.flush_recordset()
        self.env.cr.execute(
            "UPDATE l10n_ro_edi_document SET create_date = %s WHERE id = %s",
            (fields.Datetime.now() - age, document.id),
        )
        document.invalidate_recordset(["create_date"])
        invoice.l10n_ro_edi_state = "invoice_not_indexed"
        return invoice

    def test_reset_not_indexed_marks_refused(self):
        """Negăsită în SPV la sincronizare: trimiterea devine refuzată și se poate retrimite."""
        invoice = self._create_not_indexed_invoice()
        with patch.object(NativeAccountMove, "_l10n_ro_edi_fetch_invoices", return_value=None) as sync:
            invoice.action_l10n_ro_edi_reset_not_indexed()
            sync.assert_called_once()
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_refused")
        self.assertEqual(invoice.l10n_ro_edi_document_ids.mapped("state"), ["invoice_refused"])
        self.assertIn("resetată manual", invoice.message_ids[0].body)

    def test_reset_not_indexed_found_at_sync(self):
        """Găsită în SPV la sincronizare: nu se resetează nimic, rămâne validată."""
        invoice = self._create_not_indexed_invoice()

        def _sync_validates(model, nb_days=1):
            invoice.l10n_ro_edi_document_ids.sudo().unlink()
            self.env["l10n_ro_edi.document"].sudo().create({"invoice_id": invoice.id, "state": "invoice_validated"})

        with patch.object(NativeAccountMove, "_l10n_ro_edi_fetch_invoices", _sync_validates):
            invoice.action_l10n_ro_edi_reset_not_indexed()
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_validated")
        self.assertEqual(invoice.l10n_ro_edi_document_ids.mapped("state"), ["invoice_validated"])

    def _accepted_message(self, name, index="5001", error=False):
        answer = {"error": "Timeout"} if error else {"invoice": {"name": name}, "signature": {}}
        return {"id": "1", "id_solicitare": index, "answer": answer}

    def _patch_spv_messages(self, accepted):
        """Mesajele din SPV, fără apel la ANAF; restul sincronizării e cel din nucleu."""
        return patch(
            "odoo.addons.l10n_ro_edi.models.account_move._request_ciusro_synchronize_invoices",
            return_value={
                "sent_invoices_accepted_messages": accepted,
                "sent_invoices_refused_messages": [],
                "received_bills_messages": [],
            },
        )

    def test_reset_sync_covers_days_since_upload(self):
        """Sincronizarea caută de la data trimiterii, nu doar ultima zi, cel mult 60 de zile."""
        for age, expected in ((timedelta(hours=2), 2), (timedelta(days=2), 4), (timedelta(days=59), 60)):
            invoice = self._create_not_indexed_invoice(age)
            with self._patch_spv_messages([]) as request:
                invoice.action_l10n_ro_edi_reset_not_indexed()
            self.assertEqual(request.call_args.kwargs["nb_days"], expected)
            self.assertEqual(invoice.l10n_ro_edi_state, "invoice_refused")

    def test_reset_blocked_by_unread_accepted_message(self):
        """O factură acceptată cu răspuns nedescărcat poate fi chiar aceasta: nu se resetează.

        Nici după cele 3 zile la care nucleul o marchează singur refuzată, în aceeași sincronizare.
        """
        for age in (timedelta(hours=2), timedelta(days=5)):
            invoice = self._create_not_indexed_invoice(age)
            with (
                self._patch_spv_messages([self._accepted_message(invoice.name, error=True)]),
                self.assertRaisesRegex(UserError, "5001"),
            ):
                invoice.action_l10n_ro_edi_reset_not_indexed()
            self.assertEqual(invoice.l10n_ro_edi_state, "invoice_not_indexed")

    def test_reset_blocked_by_upload_age(self):
        """Prea recentă (încă în prelucrare) sau peste 60 de zile: absența din SPV nu dovedește nimic."""
        for age, message in ((timedelta(minutes=5), "în prelucrare"), (timedelta(days=61), "peste 60")):
            invoice = self._create_not_indexed_invoice(age)
            with self._patch_spv_messages([]) as request, self.assertRaisesRegex(UserError, message):
                invoice.action_l10n_ro_edi_reset_not_indexed()
            request.assert_not_called()
            self.assertEqual(invoice.l10n_ro_edi_state, "invoice_not_indexed")

    def test_reset_ignores_unread_message_of_known_invoice(self):
        """Răspunsul nedescărcat al altei facturi, cu index cunoscut, nu blochează resetarea."""
        other = self._create_posted_invoice()
        self.env["l10n_ro_edi.document"].sudo().create({"invoice_id": other.id, "state": "invoice_sent"})
        other.write({"l10n_ro_edi_index": "5001", "l10n_ro_edi_state": "invoice_sent"})
        invoice = self._create_not_indexed_invoice()
        with self._patch_spv_messages([self._accepted_message(other.name, error=True)]):
            invoice.action_l10n_ro_edi_reset_not_indexed()
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_refused")

    def test_reset_requires_not_indexed(self):
        invoice = self._create_posted_invoice()
        with self.assertRaises(UserError):
            invoice.action_l10n_ro_edi_reset_not_indexed()
