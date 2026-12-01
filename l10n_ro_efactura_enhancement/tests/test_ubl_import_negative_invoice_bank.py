# ©  2026 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

from odoo.tests import tagged

from odoo.addons.l10n_ro_edi.tests.common import TestROEdiCommon

SUPPLIER_IBAN = "RO49AAAA1B31007593840000"
COMPANY_IBAN = "RO09BCYP0000001234567890"

DOCUMENT_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<{root} xmlns="urn:oasis:names:specification:ubl:schema:xsd:{root}-2"
    xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
    xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
    <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1</cbc:CustomizationID>
    <cbc:ID>{number}</cbc:ID>
    <cbc:IssueDate>2026-11-02</cbc:IssueDate>
    <cbc:{type_tag}>{type_code}</cbc:{type_tag}>
    <cbc:DocumentCurrencyCode>RON</cbc:DocumentCurrencyCode>
    <cac:AccountingSupplierParty>
        <cac:Party>
            <cac:PostalAddress>
                <cbc:StreetName>Strada Furnizor 1</cbc:StreetName>
                <cbc:CityName>SECTOR1</cbc:CityName>
                <cbc:CountrySubentity>RO-B</cbc:CountrySubentity>
                <cac:Country><cbc:IdentificationCode>RO</cbc:IdentificationCode></cac:Country>
            </cac:PostalAddress>
            <cac:PartyTaxScheme>
                <cbc:CompanyID>{supplier_vat}</cbc:CompanyID>
                <cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme>
            </cac:PartyTaxScheme>
            <cac:PartyLegalEntity><cbc:RegistrationName>{supplier_name}</cbc:RegistrationName></cac:PartyLegalEntity>
        </cac:Party>
    </cac:AccountingSupplierParty>
    <cac:AccountingCustomerParty>
        <cac:Party>
            <cac:PostalAddress>
                <cbc:StreetName>Strada Client 2</cbc:StreetName>
                <cbc:CityName>SECTOR1</cbc:CityName>
                <cbc:CountrySubentity>RO-B</cbc:CountrySubentity>
                <cac:Country><cbc:IdentificationCode>RO</cbc:IdentificationCode></cac:Country>
            </cac:PostalAddress>
            <cac:PartyTaxScheme>
                <cbc:CompanyID>{customer_vat}</cbc:CompanyID>
                <cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme>
            </cac:PartyTaxScheme>
            <cac:PartyLegalEntity><cbc:RegistrationName>{customer_name}</cbc:RegistrationName></cac:PartyLegalEntity>
        </cac:Party>
    </cac:AccountingCustomerParty>
    <cac:PaymentMeans>
        <cbc:PaymentMeansCode>30</cbc:PaymentMeansCode>
        <cac:PayeeFinancialAccount><cbc:ID>{iban}</cbc:ID></cac:PayeeFinancialAccount>
    </cac:PaymentMeans>
    <cac:LegalMonetaryTotal>
        <cbc:LineExtensionAmount currencyID="RON">{amount}</cbc:LineExtensionAmount>
        <cbc:TaxExclusiveAmount currencyID="RON">{amount}</cbc:TaxExclusiveAmount>
        <cbc:TaxInclusiveAmount currencyID="RON">{amount}</cbc:TaxInclusiveAmount>
        <cbc:PayableAmount currencyID="RON">{amount}</cbc:PayableAmount>
    </cac:LegalMonetaryTotal>
    <cac:{line_tag}>
        <cbc:ID>1</cbc:ID>
        <cbc:{quantity_tag} unitCode="H87">{quantity}</cbc:{quantity_tag}>
        <cbc:LineExtensionAmount currencyID="RON">{amount}</cbc:LineExtensionAmount>
        <cac:Item><cbc:Name>Produs test</cbc:Name></cac:Item>
        <cac:Price><cbc:PriceAmount currencyID="RON">100.00</cbc:PriceAmount></cac:Price>
    </cac:{line_tag}>
</{root}>
"""


@tagged("post_install_l10n", "post_install", "-at_install")
class TestUblImportNegativeInvoiceBank(TestROEdiCommon):
    """Import UBL: contul din PayeeFinancialAccount pe un Invoice 380 cu total negativ."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.company_data["company"]
        cls.supplier = cls.env["res.partner"].create(
            {
                "name": "Furnizor test 380 negativ SRL",
                "is_company": True,
                "country_id": cls.env.ref("base.ro").id,
                "vat": "RO12345674",
            }
        )
        cls.customer = cls.env["res.partner"].create(
            {
                "name": "Client test 380 negativ SRL",
                "is_company": True,
                "country_id": cls.env.ref("base.ro").id,
                "vat": "RO18547290",
            }
        )

    def _import(self, journal, *, credit_note=False, amount=-100.0, iban=SUPPLIER_IBAN, sale=False):
        issuer, receiver = (
            (self.company.partner_id, self.customer) if sale else (self.supplier, self.company.partner_id)
        )
        values = {
            "number": f"TEST-{'381' if credit_note else '380'}-{'S' if sale else 'P'}-{abs(amount)}",
            "supplier_vat": issuer.vat,
            "supplier_name": issuer.name,
            "customer_vat": receiver.vat,
            "customer_name": receiver.name,
            "iban": iban,
            "amount": f"{amount:.2f}",
            "quantity": f"{amount / 100:.2f}",
        }
        if credit_note:
            values.update(
                root="CreditNote",
                type_tag="CreditNoteTypeCode",
                type_code="381",
                line_tag="CreditNoteLine",
                quantity_tag="CreditedQuantity",
            )
        else:
            values.update(
                root="Invoice",
                type_tag="InvoiceTypeCode",
                type_code="380",
                line_tag="InvoiceLine",
                quantity_tag="InvoicedQuantity",
            )
        attachment = self.env["ir.attachment"].create(
            {
                "name": f"{values['number']}.xml",
                "raw": DOCUMENT_TEMPLATE.format(**values).encode(),
                "mimetype": "application/xml",
            }
        )
        return journal._create_document_from_attachment(attachment.id)

    def _banks(self, iban):
        return self.env["res.partner.bank"].with_context(active_test=False).search([("acc_number", "=", iban)])

    def _assert_skip_logged(self, move):
        self.assertTrue(
            any("converted into a credit note" in (message.body or "") for message in move.message_ids),
            "Mesajul despre contul bancar nepreluat lipsește din chatter.",
        )

    def test_negative_invoice_purchase_does_not_use_supplier_iban(self):
        """380 negativ pe achiziții: devine notă de credit, contul furnizorului nu ajunge la companie."""
        move = self._import(self.company_data["default_journal_purchase"])

        self.assertEqual(move.move_type, "in_refund")
        self.assertEqual(move.partner_id, self.supplier)
        self.assertFalse(move.partner_bank_id)
        self.assertFalse(self._banks(SUPPLIER_IBAN))
        self._assert_skip_logged(move)

    def test_negative_invoice_purchase_keeps_default_company_account(self):
        """380 negativ pe achiziții, compania are cont: rămâne contul implicit al companiei.

        Pe o notă de credit furnizor Odoo propune singur contul companiei (calculul
        implicit al `partner_bank_id`); IBAN-ul furnizorului din XML nu e creat nicăieri.
        """
        company_bank = self.env["res.partner.bank"].create(
            {"acc_number": COMPANY_IBAN, "partner_id": self.company.partner_id.id}
        )
        move = self._import(self.company_data["default_journal_purchase"])

        self.assertEqual(move.move_type, "in_refund")
        self.assertEqual(move.partner_bank_id, company_bank)
        self.assertFalse(self._banks(SUPPLIER_IBAN))
        self._assert_skip_logged(move)

    def test_credit_note_purchase_keeps_core_behaviour(self):
        """CreditNote 381 original pe achiziții: contul companiei din XML e preluat ca înainte."""
        company_bank = self.env["res.partner.bank"].create(
            {"acc_number": COMPANY_IBAN, "partner_id": self.company.partner_id.id}
        )
        move = self._import(
            self.company_data["default_journal_purchase"], credit_note=True, amount=100.0, iban=COMPANY_IBAN
        )

        self.assertEqual(move.move_type, "in_refund")
        self.assertEqual(move.partner_bank_id, company_bank)

    def test_positive_invoice_purchase_keeps_core_behaviour(self):
        """380 pozitiv pe achiziții: contul furnizorului e creat la furnizor, ca înainte."""
        move = self._import(self.company_data["default_journal_purchase"], amount=100.0)

        self.assertEqual(move.move_type, "in_invoice")
        self.assertEqual(move.partner_bank_id.acc_number, SUPPLIER_IBAN)
        self.assertEqual(move.partner_bank_id.partner_id, self.supplier)

    def test_negative_invoice_sale_does_not_create_own_iban_on_customer(self):
        """380 negativ pe vânzări: contul nostru din XML nu e creat la client."""
        move = self._import(self.company_data["default_journal_sale"], iban=COMPANY_IBAN, sale=True)

        self.assertEqual(move.move_type, "out_refund")
        self.assertFalse(move.partner_bank_id)
        self.assertFalse(self._banks(COMPANY_IBAN).filtered(lambda bank: bank.partner_id == self.customer))
        self._assert_skip_logged(move)
