# ©  2026 Terrabit
# See README.rst file on addons root folder for license details

import zipfile
from datetime import timedelta
from unittest.mock import patch

import requests

from odoo import fields
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger

DOCUMENT = "odoo.addons.l10n_ro_edi.models.ciusro_document.L10nRoEdiDocument"
SEND_METHOD = f"{DOCUMENT}._request_ciusro_send_invoice"
FETCH_METHOD = f"{DOCUMENT}._request_ciusro_fetch_status"
DOWNLOAD_METHOD = f"{DOCUMENT}._request_ciusro_download_answer"
LOGGER = "odoo.addons.l10n_ro_efactura_enhancement.models.account_move"
DOCUMENT_LOGGER = "odoo.addons.l10n_ro_efactura_enhancement.models.l10n_ro_edi_document"

INDEX = "7165305166"
UNAUTHORIZED = {"error": "Access token is unauthorized."}
FETCH_OK = {"key_download": "KEY", "state_status": "ok"}
FETCH_NOK = {"key_download": "KEY", "state_status": "nok"}
DOWNLOAD_VALIDATED = {
    "attachment_raw": b"<Signature/>",
    "key_signature": "SIG",
    "key_certificate": "CERT",
    "error": False,
}
DOWNLOAD_REFUSED = {
    "attachment_raw": b"<header/>",
    "key_signature": None,
    "key_certificate": None,
    "error": "[BR-07]-An Invoice shall contain the Buyer name (BT-44).",
}


@tagged("post_install", "-at_install")
class TestSpvFetchError(TransactionCase):
    """O eroare la citirea stării nu înseamnă că factura a fost respinsă."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.ref("base.main_company")
        cls.company.l10n_ro_edi_access_token = "TESTTOKEN"
        cls.partner = cls.env["res.partner"].create(
            {
                "name": "Test Partner RO",
                "country_id": cls.env.ref("base.ro").id,
                "state_id": cls.env.ref("base.RO_B").id,
                "city": "Bucuresti",
                "street": "Str. Test 1",
            }
        )
        cls.product = cls.env["product.product"].create({"name": "Test Product"})

    def _create_sent_invoice(self):
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "invoice_date": fields.Date.today() - timedelta(days=3),
                "invoice_line_ids": [(0, 0, {"product_id": self.product.id, "quantity": 1, "price_unit": 100})],
            }
        )
        invoice.action_post()
        with patch(SEND_METHOD, return_value={"key_loading": INDEX}):
            invoice._l10n_ro_edi_send_invoice(b"<Invoice/>")
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_sent")
        return invoice

    def _fetch(self, invoice, fetch, download=None):
        def mock_kwargs(value):
            is_error = isinstance(value, Exception)
            return {"side_effect": value} if is_error else {"return_value": value and dict(value)}

        with (
            patch(FETCH_METHOD, **mock_kwargs(fetch)) as mock_fetch,
            patch(DOWNLOAD_METHOD, **mock_kwargs(download)) as mock_download,
        ):
            invoice._l10n_ro_edi_fetch_invoice_sent_documents()
        return mock_fetch, mock_download

    def _assert_still_sent(self, invoice):
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_sent")
        self.assertEqual(invoice.l10n_ro_edi_index, INDEX)
        self.assertEqual(invoice.l10n_ro_edi_document_ids.mapped("state"), ["invoice_sent"])

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_expired_token_keeps_invoice_sent_and_retries_same_index(self):
        """Token expirat la citire: după reînnoire se citește starea pe același index, fără altă trimitere."""
        invoice = self._create_sent_invoice()
        self._fetch(invoice, UNAUTHORIZED)
        self._assert_still_sent(invoice)

        # neither the cron nor a manual send may upload it again
        with patch(SEND_METHOD) as mock_send:
            invoice._l10n_ro_edi_send_invoice(b"<Invoice/>")
        mock_send.assert_not_called()

        mock_fetch, mock_download = self._fetch(invoice, FETCH_OK, DOWNLOAD_VALIDATED)
        self.assertEqual(mock_fetch.call_args.kwargs["key_loading"], INDEX)
        mock_download.assert_called_once()
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_validated")
        self.assertEqual(invoice.l10n_ro_edi_document_ids.key_loading, INDEX)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_auto_send_cron_does_not_resend_after_fetch_error(self):
        """Scenariul real: cronul citește starea cu tokenul expirat și nu mai ia factura la trimitere."""
        invoice = self._create_sent_invoice()
        sent = self.env["account.move"]
        MoveSend = type(self.env["account.move.send"])

        def generate(_self, moves, **kwargs):
            nonlocal sent
            sent |= moves

        with (
            patch(FETCH_METHOD, return_value=dict(UNAUTHORIZED)),
            patch.object(MoveSend, "_generate_and_send_invoices", autospec=True, side_effect=generate),
            # auto_send commits the SPV sends unless the registry is in test mode
            patch.object(self.env.registry, "in_test_mode", return_value=True),
        ):
            self.env["account.move"]._cron_l10n_ro_edi_auto_send(limit=1000)
        self.assertNotIn(invoice, sent)
        self._assert_still_sent(invoice)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_missing_token_keeps_invoice_sent(self):
        invoice = self._create_sent_invoice()
        self.company.l10n_ro_edi_access_token = False
        mock_fetch, _mock_download = self._fetch(invoice, FETCH_OK, DOWNLOAD_VALIDATED)
        mock_fetch.assert_not_called()
        self._assert_still_sent(invoice)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_fetch_exceptions_keep_invoice_sent(self):
        invoice = self._create_sent_invoice()
        self._fetch(invoice, requests.ReadTimeout("timeout"))
        self._assert_still_sent(invoice)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_download_technical_error_keeps_invoice_sent(self):
        """Limita de cereri sau un răspuns care nu e ZIP la descărcare nu sunt respingeri."""
        invoice = self._create_sent_invoice()
        for state in (FETCH_OK, FETCH_NOK):
            for error in (UNAUTHORIZED, requests.ReadTimeout("timeout"), zipfile.BadZipFile("not a zip")):
                with self.subTest(state=state["state_status"], error=error):
                    self._fetch(invoice, state, error)
                    self._assert_still_sent(invoice)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_refused_by_anaf_can_be_resent(self):
        """Respingerea reală de la ANAF rămâne eșec și permite retrimiterea."""
        invoice = self._create_sent_invoice()
        self._fetch(invoice, FETCH_NOK, DOWNLOAD_REFUSED)
        self.assertFalse(invoice.l10n_ro_edi_state)
        self.assertEqual(invoice.l10n_ro_edi_document_ids.mapped("state"), ["invoice_sending_failed"])
        with patch(SEND_METHOD, return_value={"key_loading": "9999999999"}) as mock_send:
            invoice._l10n_ro_edi_send_invoice(b"<Invoice/>")
        mock_send.assert_called_once()

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_same_error_is_logged_once(self):
        """Aceeași eroare, la citiri consecutive, apare o singură dată în istoric."""
        invoice = self._create_sent_invoice()
        for _i in range(3):
            self._fetch(invoice, UNAUTHORIZED)
        messages = invoice.message_ids.filtered(lambda m: "Access token is unauthorized" in (m.body or ""))
        self.assertEqual(len(messages), 1)

    @mute_logger(LOGGER, DOCUMENT_LOGGER)
    def test_error_on_one_invoice_does_not_affect_the_others(self):
        failing = self._create_sent_invoice()
        accepted = self._create_sent_invoice()
        accepted.l10n_ro_edi_index = "2"

        def fetch(_self, company, key_loading, session):
            return dict(FETCH_OK if key_loading == "2" else UNAUTHORIZED)

        with (
            patch(FETCH_METHOD, autospec=True, side_effect=fetch),
            patch(DOWNLOAD_METHOD, return_value=dict(DOWNLOAD_VALIDATED)),
        ):
            (failing | accepted)._l10n_ro_edi_fetch_invoice_sent_documents()
        self._assert_still_sent(failing)
        self.assertEqual(accepted.l10n_ro_edi_state, "invoice_validated")
