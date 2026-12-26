# ©  2026 Terrabit
# See README.rst file on addons root folder for license details

import logging
import zipfile

import requests
from lxml import etree

from odoo import api, models

_logger = logging.getLogger(__name__)

# Errors raised when ANAF does not answer, or answers with something else than
# the expected XML/ZIP (e.g. a JSON or HTML error page with status 200).
SPV_TECHNICAL_EXCEPTIONS = (requests.RequestException, zipfile.BadZipFile, etree.XMLSyntaxError)


class L10nRoEdiDocument(models.Model):
    _inherit = "l10n_ro_edi.document"

    @api.model
    def _request_ciusro_fetch_status(self, company, key_loading, session):
        """Report a technical error as "no answer yet" when the invoice state is read.

        The core treats every error as a refusal: it replaces the 'invoice_sent'
        document with a failed one, so the invoice looks unsent and is uploaded a
        second time. ANAF refuses an invoice only through the 'nok' state, whose
        reason comes with the downloaded answer. Any other error (expired token,
        request limit, SPV down) says nothing about the invoice, which must stay
        'invoice_sent' and be read again later with the same upload index.

        The answer is downloaded here, because the core has no "try again later"
        for the download; it is handed over by `_request_ciusro_download_answer`.
        """
        answers = self.env.context.get("l10n_ro_spv_answers")
        if answers is None:
            return super()._request_ciusro_fetch_status(company=company, key_loading=key_loading, session=session)

        try:
            result = super()._request_ciusro_fetch_status(company=company, key_loading=key_loading, session=session)
            error = result.get("error")
            if not error and result.get("key_download"):
                answer = self._request_ciusro_download_answer(
                    company=company,
                    key_download=result["key_download"],
                    session=session,
                    status=result["state_status"],
                )
                # a refusal comes with the file received from ANAF, a technical error does not
                if answer.get("error") and not answer.get("attachment_raw"):
                    error = answer["error"]
                else:
                    answers[result["key_download"]] = answer
        except SPV_TECHNICAL_EXCEPTIONS as e:
            error = str(e) or type(e).__name__

        if error:
            _logger.warning("SPV state not read for upload index %s: %s", key_loading, error)
            self.env.context["l10n_ro_spv_errors"][key_loading] = error
            return {}
        return result

    @api.model
    def _request_ciusro_download_answer(self, company, key_download, session, status=None):
        answers = self.env.context.get("l10n_ro_spv_answers") or {}
        if key_download in answers:
            return answers.pop(key_download)
        return super()._request_ciusro_download_answer(
            company=company, key_download=key_download, session=session, status=status
        )
