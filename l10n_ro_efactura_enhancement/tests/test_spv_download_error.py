# ©  2026 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

import io
import zipfile
from datetime import timedelta
from unittest.mock import patch

import requests

from odoo import fields
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger

LOGGER = "odoo.addons.l10n_ro_efactura_enhancement.models.account_move"
SPV_LOGGER = "odoo.addons.l10n_ro_efactura_enhancement.models.spv_request"

STATUS_ANSWER = '<header xmlns="mfp:anaf:dgti:efactura:stareMesajFactura:v1" stare="{state}" id_descarcare="{index}"/>'
SIGNATURE = (
    b'<Signature xmlns="http://www.w3.org/2000/09/xmldsig#"><SignatureValue>SIG</SignatureValue>'
    b"<KeyInfo><X509Data><X509Certificate>CERT</X509Certificate></X509Data></KeyInfo></Signature>"
)
REFUSAL = (
    b'<header xmlns="mfp:anaf:dgti:efactura:mesajEroriFactuta:v1">'
    b'<Error errorMessage="BR-07 Buyer name missing"/></header>'
)
INVOICE = (
    b'<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" '
    b'xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"><cbc:ID>1</cbc:ID>'
    b"<cbc:IssueDate>2026-12-10</cbc:IssueDate></Invoice>"
)


class FakeResponse:
    def __init__(self, content=b"", status_code=200):
        self.content = content
        self.status_code = status_code

    def raise_for_status(self):
        return None


def _zip_answer(index, invoice_xml):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(f"{index}.xml", invoice_xml)
        archive.writestr(f"semnatura_{index}.xml", SIGNATURE)
    return FakeResponse(buffer.getvalue())


@tagged("post_install", "-at_install")
class TestSpvDownloadError(TransactionCase):
    """ANAF a prelucrat factura, dar răspunsul nu se poate descărca."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.l10n_ro_edi_access_token = "test-token"
        cls.partner = cls.env["res.partner"].create(
            {
                "name": "Test Partner RO",
                "country_id": cls.env.ref("base.ro").id,
                "state_id": cls.env.ref("base.RO_B").id,
                "city": "SECTOR1",
                "street": "Str. Test 1",
            }
        )

    def _create_sent_invoice(self, index):
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "invoice_date": fields.Date.today() - timedelta(days=3),
                "invoice_line_ids": [(0, 0, {"name": "Test", "quantity": 1, "price_unit": 100, "tax_ids": False})],
            }
        )
        invoice.action_post()
        self.env["l10n_ro_edi.document"].create(
            {
                "invoice_id": invoice.id,
                "state": "invoice_sent",
                "datetime": fields.Datetime.now() - timedelta(hours=1),
            }
        )
        invoice.l10n_ro_edi_index = index
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_sent")
        return invoice

    def _fetch(self, invoices, downloads, state="ok"):
        """Citește starea; ``downloads`` dă răspunsul ANAF la descărcare, pe index."""

        def request(_session, *args, **kwargs):
            params = kwargs["params"]
            if "id_incarcare" in params:
                answer = STATUS_ANSWER.format(state=state, index=params["id_incarcare"])
                return FakeResponse(answer.encode())
            return downloads[params["id"]]

        with patch.object(requests.Session, "request", autospec=True, side_effect=request):
            invoices._l10n_ro_edi_fetch_invoice_sent_documents()

    def _assert_still_sent(self, invoice, index, error):
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_sent")
        self.assertEqual(invoice.l10n_ro_edi_index, index)
        self.assertEqual(invoice.l10n_ro_edi_document_ids.mapped("state"), ["invoice_sent"])
        self.assertIn(error, invoice.message_ids[0].body)

    @mute_logger(LOGGER, SPV_LOGGER)
    def test_download_errors_keep_invoice_sent(self):
        """Eroarea la descărcare se scrie pe factură, care rămâne trimisă."""
        invoice = self._create_sent_invoice("101")
        for state in ("ok", "nok"):
            for response, error in (
                (FakeResponse(status_code=401), "unauthorized"),
                (FakeResponse(status_code=204), "limit of requests"),
                (FakeResponse(b'{"eroare": "Limita de descarcari atinsa"}'), "Limita de descarcari"),
            ):
                with self.subTest(state=state, error=error):
                    self._fetch(invoice, {"101": response}, state=state)
                    self._assert_still_sent(invoice, "101", error)

    @mute_logger(LOGGER, SPV_LOGGER)
    def test_download_error_does_not_stop_the_batch(self):
        """Facturile dinainte și de după cea cu eroare își primesc starea."""
        before = self._create_sent_invoice("201")
        failing = self._create_sent_invoice("202")
        after = self._create_sent_invoice("203")
        self._fetch(
            before | failing | after,
            {
                "201": _zip_answer("201", INVOICE),
                "202": FakeResponse(status_code=401),
                "203": _zip_answer("203", INVOICE),
            },
        )
        self.assertEqual(before.l10n_ro_edi_state, "invoice_validated")
        self._assert_still_sent(failing, "202", "unauthorized")
        self.assertEqual(after.l10n_ro_edi_state, "invoice_validated")

    @mute_logger(LOGGER, SPV_LOGGER)
    def test_state_is_read_again_on_the_same_index(self):
        """După reînnoirea tokenului, starea se citește pe același index."""
        invoice = self._create_sent_invoice("301")
        self._fetch(invoice, {"301": FakeResponse(status_code=401)})
        self._fetch(invoice, {"301": _zip_answer("301", INVOICE)})
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_validated")
        self.assertEqual(invoice.l10n_ro_edi_index, "301")

    @mute_logger(LOGGER, SPV_LOGGER)
    def test_refusal_is_still_a_refusal(self):
        """Respingerea de la ANAF rămâne respingere."""
        invoice = self._create_sent_invoice("401")
        self._fetch(invoice, {"401": _zip_answer("401", REFUSAL)}, state="nok")
        self.assertEqual(invoice.l10n_ro_edi_state, "invoice_refused")
