# © 2026 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

import io
import math
import zipfile

from lxml import etree
from lxml.builder import E

from odoo import api, fields, models
from odoo.tools.misc import format_date, formatLang

TEMPLATE_DOCUMENT = "l10n_ro_message_spv_side_panel.spv_invoice_document"
TEMPLATE_LINES = "l10n_ro_message_spv_side_panel.spv_invoice_lines"


def _text(node, path):
    """Stripped text of the first element at `path`, or an empty string."""
    if node is None:
        return ""
    value = node.findtext(path)
    return value.strip() if value else ""


def _to_float(value):
    """The number written in the XML, or None when it is not a finite one."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    # float() also accepts "nan", "inf" and "-Infinity": they cannot be formatted
    return number if math.isfinite(number) else None


class L10nRoMessageSpv(models.Model):
    _inherit = "l10n.ro.message.spv"

    # Read from the invoice XML when the record is opened, not stored: they are shown
    # for one record at a time, in the side panel.
    spv_party_vat = fields.Char(
        string="VAT (XML)",
        compute="_compute_spv_invoice",
        help="The VAT number of the other party, as written in the invoice XML.",
    )
    spv_document_html = fields.Html(
        string="Document",
        compute="_compute_spv_invoice",
        sanitize=False,
    )
    spv_lines_html = fields.Html(
        string="XML Lines",
        compute="_compute_spv_invoice",
        sanitize=False,
    )

    @api.depends("attachment_id", "message_type")
    def _compute_spv_invoice(self):
        qweb = self.env["ir.qweb"]
        for message in self:
            data = message._spv_read_invoice()
            message.spv_party_vat = data.get("party", {}).get("vat", "")
            if data:
                message.spv_document_html = qweb._render(TEMPLATE_DOCUMENT, data)
                message.spv_lines_html = qweb._render(TEMPLATE_LINES, data)
            else:
                message.spv_document_html = False
                message.spv_lines_html = False

    def _spv_xml_root(self):
        """The root of the invoice XML kept in the ZIP of the message, or None.

        The XML comes from a third party: it is read with a parser that does not resolve
        entities, does not load the DTD and does not go to the network."""
        self.ensure_one()
        # the web client reads with `bin_size`: the content of the ZIP would be its size
        attachment = self.attachment_id.sudo().with_context(bin_size=False)
        if not attachment:
            return None
        try:
            archive = zipfile.ZipFile(io.BytesIO(attachment.raw))
        except zipfile.BadZipFile:
            return None
        names = [name for name in archive.namelist() if "semnatura" not in name]
        if not names:
            return None
        parser = etree.XMLParser(recover=True, resolve_entities=False, no_network=True, load_dtd=False)
        try:
            with archive.open(names[0]) as xml_file:
                return etree.parse(xml_file, parser).getroot()
        except etree.XMLSyntaxError:
            # an empty file, or a page of text instead of the XML
            return None

    def _spv_read_invoice(self):
        """Read the invoice XML of the message into what the panel shows.

        Returns an empty dict when the message has no invoice XML (not downloaded yet,
        or the ZIP holds none). Amounts are formatted strings, in the language of the
        user."""
        self.ensure_one()
        root = self._spv_xml_root()
        if root is None:
            return {}

        is_credit_note = etree.QName(root).localname == "CreditNote"
        supplier = self._spv_read_party(root.find("./{*}AccountingSupplierParty/{*}Party"))
        customer = self._spv_read_party(root.find("./{*}AccountingCustomerParty/{*}Party"))
        incoming = self.message_type in ("in_invoice", "in_receipt")
        party = supplier if incoming else customer

        def money(value):
            number = _to_float(value)
            if number is None:
                return value or ""
            return formatLang(self.env, number, digits=2)

        def show_date(value):
            try:
                return format_date(self.env, fields.Date.to_date(value)) if value else ""
            except (TypeError, ValueError):
                return value or ""

        lines = []
        line_nodes = root.findall("./{*}InvoiceLine") + root.findall("./{*}CreditNoteLine")
        for index, line in enumerate(line_nodes, start=1):
            qty_node = line.find("./{*}InvoicedQuantity")
            if qty_node is None:
                qty_node = line.find("./{*}CreditedQuantity")
            quantity = qty_node.text.strip() if qty_node is not None and qty_node.text else ""
            lines.append(
                {
                    "number": index,
                    "code": (
                        _text(line, "./{*}Item/{*}SellersItemIdentification/{*}ID")
                        or _text(line, "./{*}Item/{*}StandardItemIdentification/{*}ID")
                        or _text(line, "./{*}Item/{*}BuyersItemIdentification/{*}ID")
                    ),
                    "name": _text(line, "./{*}Item/{*}Name") or _text(line, "./{*}Item/{*}Description"),
                    "unit": qty_node.get("unitCode", "") if qty_node is not None else "",
                    "quantity": quantity,
                    "price": money(_text(line, "./{*}Price/{*}PriceAmount")),
                    "tax_percent": _text(line, "./{*}Item/{*}ClassifiedTaxCategory/{*}Percent"),
                    "amount": money(_text(line, "./{*}LineExtensionAmount")),
                }
            )

        def total(path):
            number = _to_float(_text(root, f".//{{*}}LegalMonetaryTotal/{{*}}{path}"))
            return number or 0.0

        untaxed = total("TaxExclusiveAmount")
        with_tax = total("TaxInclusiveAmount")
        return {
            "is_credit_note": is_credit_note,
            "incoming": incoming,
            "number": _text(root, "./{*}ID"),
            "issue_date": show_date(_text(root, "./{*}IssueDate")),
            "due_date": show_date(_text(root, "./{*}DueDate") or _text(root, "./{*}PaymentMeans/{*}PaymentDueDate")),
            "currency": _text(root, "./{*}DocumentCurrencyCode"),
            # BT-13 and BT-16: the purchase order of the buyer and the delivery note.
            "order_ref": _text(root, "./{*}OrderReference/{*}ID"),
            "despatch_ref": _text(root, "./{*}DespatchDocumentReference/{*}ID"),
            "supplier": supplier,
            "customer": customer,
            "party": party,
            "lines": lines,
            "untaxed": money(untaxed),
            "tax": money(with_tax - untaxed) if with_tax else "",
            "total": money(total("PayableAmount") or with_tax),
            "note": _text(root, "./{*}Note"),
        }

    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        """Add the button of the purchase order to the panel when `l10n_ro_message_spv_purchase`
        is installed: this module does not depend on it."""
        arch, view = super()._get_view(view_id, view_type, **options)
        quick_view = self.env.ref("l10n_ro_message_spv_side_panel.view_l10n_ro_message_spv_form_quick", False)
        if quick_view and view == quick_view and "purchase_order_ids" in self._fields:
            for button in arch.xpath("//header/button[@name='show_invoice']"):
                button.addnext(
                    E.button(
                        name="show_purchase_order",
                        string=self.env._("Order"),
                        type="object",
                        icon="fa-shopping-cart",
                        title=self.env._("Open the purchase order"),
                        invisible="not purchase_order_ids",
                    )
                )
                button.addnext(E.field(name="purchase_order_ids", invisible="1"))
        return arch, view

    @api.model
    def _spv_read_party(self, party):
        """Name, VAT and address of a party node of the UBL invoice."""
        if party is None:
            return {}
        address = party.find("./{*}PostalAddress")
        address_parts = [
            _text(address, "./{*}StreetName"),
            _text(address, "./{*}CityName"),
            _text(address, "./{*}Country/{*}IdentificationCode"),
        ]
        return {
            "name": _text(party, "./{*}PartyLegalEntity/{*}RegistrationName") or _text(party, "./{*}PartyName/{*}Name"),
            "vat": _text(party, "./{*}PartyTaxScheme/{*}CompanyID")
            or _text(party, "./{*}PartyLegalEntity/{*}CompanyID"),
            "address": ", ".join(part for part in address_parts if part),
        }
