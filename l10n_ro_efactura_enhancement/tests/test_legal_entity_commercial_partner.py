# ©  2026 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

from lxml import etree

from odoo.tests import tagged

from odoo.addons.l10n_ro_edi.tests.common import TestROEdiCommon

NS = {
    "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
    "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
}


@tagged("post_install_l10n", "post_install", "-at_install")
class TestLegalEntityCommercialPartner(TestROEdiCommon):
    """Factura pe un contact (persoană) al unei firme: PartyLegalEntity = firma.

    RegistrationName (BT-44) și CompanyID trebuie luate de pe commercial_partner_id,
    nu de pe contactul facturii; altfel SPV afișează o persoană fizică cu CUI-ul
    și nr. de registru al societății.
    """

    def _company_with_contact(self):
        company = (
            self.env["res.partner"]
            .with_context(no_vat_validation=True)
            .create(
                {
                    "name": "EAST ELECTRIC SRL",
                    "is_company": True,
                    "country_id": self.env.ref("base.ro").id,
                    "state_id": self.env.ref("base.RO_B").id,
                    "city": "SECTOR3",
                    "zip": "030352",
                    "street": "Bld. Basarabia 256",
                    "vat": "RO473645",
                    "nrc": "J40/3846/1991",
                    "invoice_edi_format": "ciusro",
                }
            )
        )
        contact = (
            self.env["res.partner"]
            .with_context(no_vat_validation=True)
            .create(
                {
                    "name": "Marian Petrut Tacea",
                    "parent_id": company.id,
                    "type": "contact",
                }
            )
        )
        return company, contact

    def _legal_entity(self, invoice, role):
        xml, _errors = self.env["account.edi.xml.ubl_ro"]._export_invoice(invoice)
        tree = etree.fromstring(xml)
        node = tree.find(f".//cac:Accounting{role}Party/cac:Party/cac:PartyLegalEntity", NS)
        return (
            node.findtext("cbc:RegistrationName", namespaces=NS),
            node.findtext("cbc:CompanyID", namespaces=NS),
        )

    def test_customer_contact_uses_commercial_partner_legal_entity(self):
        company, contact = self._company_with_contact()
        self.assertEqual(contact.nrc, company.nrc)
        invoice = self.create_invoice(partner_id=contact.id)
        name, company_id = self._legal_entity(invoice, "Customer")
        self.assertEqual(name, "EAST ELECTRIC SRL")
        self.assertEqual(company_id, "J40/3846/1991")

    def test_customer_company_unchanged(self):
        company, _contact = self._company_with_contact()
        invoice = self.create_invoice(partner_id=company.id)
        name, company_id = self._legal_entity(invoice, "Customer")
        self.assertEqual(name, "EAST ELECTRIC SRL")
        self.assertEqual(company_id, "J40/3846/1991")
