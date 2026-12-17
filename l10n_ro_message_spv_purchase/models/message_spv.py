import logging
import re

from odoo import api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class MessageSPV(models.Model):
    _inherit = "l10n.ro.message.spv"

    purchase_ref = fields.Char(string="Purchase Reference")
    purchase_order_id = fields.Many2one("purchase.order")
    purchase_order_ids = fields.Many2many(
        "purchase.order",
        string="Purchase Orders",
        compute="_compute_purchase_order_ids",
        compute_sudo=True,
        help="The order linked to the message or, when there is none, the orders of the invoice lines.",
    )

    @api.depends("purchase_order_id", "invoice_id.invoice_line_ids.purchase_line_id.order_id")
    def _compute_purchase_order_ids(self):
        for message in self:
            message.purchase_order_ids = (
                message.purchase_order_id or message.invoice_id.invoice_line_ids.purchase_line_id.order_id
            )

    def show_purchase_order(self):
        """Open the purchase order of the messages: the form for one order, the list for several."""
        orders = self.purchase_order_ids
        if len(orders) == 1:
            return self._action_open_purchase_form(orders)
        return self._action_open_purchase_list([("id", "in", orders.ids)])

    def process_xml(self, xml_tree, attachment_xml):
        values = super().process_xml(xml_tree, attachment_xml)
        order_reference = xml_tree.findtext("./{*}OrderReference/{*}ID")

        if order_reference:
            values["purchase_ref"] = order_reference

        return values

    def create_invoice(self):
        """Caz „PO legat înainte de factură": după crearea facturii din mesaj, o legăm
        efectiv de liniile comenzii de achiziție deja împerecheate cu mesajul.

        Astfel `purchase_line_id` se setează, `qty_invoiced` crește, iar comanda nu mai
        rămâne `invoice_status='to invoice'` (sursa facturilor duplicate).
        """
        res = super().create_invoice()
        for message in self.filtered(lambda m: m.invoice_id):
            if message.purchase_order_id:
                message.invoice_id._l10n_ro_link_spv_purchase_order(message.purchase_order_id)
            # Aliniere cross-stack: semnalează duplicatul față de cealaltă stivă SPV.
            message.invoice_id._l10n_ro_flag_cross_stack_duplicate()
        return res

    def _get_purchase_ref(self):
        self.ensure_one()
        return self.purchase_ref or self.ref

    def _post_spv_xml_on_purchase(self, purchase):
        """Postează un mesaj în chatter-ul comenzii de achiziție și atașează XML-ul SPV, dacă există.

        - Evită dublarea atașamentului: dacă același XML este deja atașat într-un mesaj al comenzii,
          nu mai atașează din nou, ci postează doar o notă informativă.
        """
        self.ensure_one()

        # Din cerință: atașamentul XML trebuie COPIAT pe comanda de achiziție, nu doar referențiat.
        # Clonăm (sau reutilizăm dacă există deja o copie cu același checksum pe PO). Nu ne oprim
        # dacă `attachment_xml_id` e gol — acel câmp e derivat din factură (vezi
        # `_clone_xml_attachment_for_purchase`) și e mereu gol când PO-ul se creează ÎNAINTE de
        # factură (tichet #9287); metoda are propriul fallback pe ZIP-ul brut.
        po_xml_attachment = self._clone_xml_attachment_for_purchase(purchase)

        # Conținutul mesajului
        ref_to_use = self._get_purchase_ref() or "-"
        body = self.env._(
            "Legat din mesajul SPV %(msg)s (Ref: %(ref)s).",
            msg=self.name or "-",
            ref=ref_to_use,
        )

        # Postăm mesajul; atașăm XML doar dacă există și nu este deja atașat
        post_kwargs = {
            "body": body,
            "subtype_xmlid": "mail.mt_note",
        }
        if po_xml_attachment:
            # atașăm COPIA legată de purchase.order
            post_kwargs["attachment_ids"] = [po_xml_attachment.id]

        # `purchase_ubl_skip_auto_import`: butoanele care ajung aici sunt apăsate de un om, așa
        # că importul UBL nu mai rulează nesupravegheat la atașare (acolo liniile neidentificate
        # se pierdeau): `_action_review_purchase_import` deschide wizard-ul de import în
        # previzualizare, unde utilizatorul decide pentru fiecare linie.
        purchase.with_context(purchase_ubl_skip_auto_import=True).message_post(**post_kwargs)

        # Caz „factura există deja, iar PO este legat ulterior": legăm efectiv factura
        # de liniile comenzii, ca să se alimenteze qty_invoiced și PO-ul să nu mai apară
        # ca „de facturat" (altfel se generează o a doua factură).
        if self.invoice_id:
            self.invoice_id._l10n_ro_link_spv_purchase_order(purchase)
        return po_xml_attachment

    def _action_review_purchase_import(self, purchase, xml_attachment):
        """Importă factura pe comandă cu wizard-ul UBL (deltatech_purchase_ubl).

        Când toate liniile sunt identificate după cod sau cod de bare și totalul comenzii bate
        cu factura, importul se face direct și utilizatorul primește doar o notificare. Altfel
        se deschide previzualizarea, unde alege pentru fiecare linie produsul, crearea unui
        produs nou sau ignorarea ei. Fără modulul de import sau fără XML, deschide comanda."""
        self.ensure_one()
        if xml_attachment and "purchase.ubl.import.wizard" in self.env:
            wizard = (
                self.env["purchase.ubl.import.wizard"]
                .with_context(active_model="purchase.order", active_id=purchase.id)
                .create(
                    {
                        "data_file": xml_attachment.raw,
                        "filename": xml_attachment.name,
                        "order_id": purchase.id,
                        "update_prices": True,
                        # factura din SPV există deja: alta din import ar fi un duplicat
                        "create_bill": not self.invoice_id,
                    }
                )
            )
            return wizard.action_preview_or_import()
        return self._action_open_purchase_form(purchase)

    def _clone_xml_attachment_for_purchase(self, purchase):
        """Creează o COPIE a atașamentului XML SPV pe comanda de achiziție.

        Evită dublurile verificând checksum-ul pe atașamentele deja legate de comanda respectivă.
        Returnează atașamentul de pe PO (existent sau nou creat) sau False dacă nu se poate copia.
        """
        self.ensure_one()
        xml_att = self.attachment_xml_id.sudo()
        xml_name = xml_att.name if xml_att else False
        xml_mimetype = (xml_att.mimetype if xml_att else False) or "application/xml"
        # Odoo 20: `ir.attachment.datas` nu mai există; `raw` întoarce BinaryValue (bytes brute).
        xml_raw = xml_att.raw.content if xml_att else b""

        if not xml_raw:
            # `attachment_xml_id` e un câmp derivat din atașamentele facturii (necesită
            # invoice_id + request_id) — rămâne gol când PO-ul se creează ÎNAINTE de factură.
            # Extragem XML-ul direct din ZIP-ul brut descărcat de la ANAF (tichet #9287:
            # fără acest fallback, deltatech_purchase_ubl nu primește niciodată XML-ul,
            # deci comanda rămâne fără linii).
            file_name, xml_bytes = self._get_xml_bytes()
            if not xml_bytes:
                return False
            xml_name = file_name or "spv.xml"
            xml_raw = xml_bytes

        Attachment = self.env["ir.attachment"].sudo()

        # Căutăm o copie deja existentă pe comanda curentă, bazat pe checksum (preferat) sau pe nume+mimetype.
        domain = [
            ("res_model", "=", "purchase.order"),
            ("res_id", "=", purchase.id),
        ]
        existing = False
        if xml_att and getattr(xml_att, "checksum", False):
            existing = Attachment.search(domain + [("checksum", "=", xml_att.checksum)], limit=1)
        if not existing:
            # fallback simplu
            name = xml_name or "spv.xml"
            existing = Attachment.search(domain + [("name", "=", name), ("mimetype", "=", xml_mimetype)], limit=1)

        if existing:
            return existing

        # Creăm copia pe purchase.order
        vals = {
            "name": xml_name or "spv.xml",
            "raw": xml_raw,
            "mimetype": xml_mimetype,
            "res_model": "purchase.order",
            "res_id": purchase.id,
            "company_id": purchase.company_id.id if purchase.company_id else self.env.company.id,
        }
        # Adăugăm o descriere pentru trasabilitate
        try:
            vals["description"] = self.env._(
                "Copie XML din mesajul SPV %(msg)s (Ref: %(ref)s)",
                msg=self.name or "-",
                ref=self._get_purchase_ref() or "-",
            )
        except Exception as e:
            _logger.error(e)

        return Attachment.create(vals)

    def _action_open_purchase_form(self, purchase):
        return {
            "type": "ir.actions.act_window",
            "res_model": "purchase.order",
            "res_id": purchase.id,
            "view_mode": "form",
            "target": "current",
        }

    def _action_open_purchase_list(self, domain):
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Purchase Orders"),
            "res_model": "purchase.order",
            "view_mode": "list,form",
            "domain": domain,
            "target": "current",
        }

    @api.model
    def _purchase_search_domain_from_ref(self, ref_to_use, partner_id=False, company_id=False, include_invoiced=False):
        # Build a FLAT domain (no nested lists). Prefix AND conditions, then the OR group.
        # OR group for matching by reference fields
        or_group = [
            "|",
            "|",
            ("partner_ref", "=", ref_to_use),
            ("origin", "=", ref_to_use),
            ("name", "=", ref_to_use),
        ]

        # Numărul comenzii scris de furnizor doar cu cifre (BT-13, ex. „1857”) se
        # potrivește și cu numele comenzii din Odoo (ex. „P01857”); candidații se
        # filtrează exact în `_purchase_search_from_ref` (tichet #10041).
        if ref_to_use and ref_to_use.isdigit() and ref_to_use.lstrip("0"):
            or_group = ["|", ("name", "=like", "%" + ref_to_use.lstrip("0"))] + or_group

        domain = or_group

        # O comandă deja complet facturată nu mai e candidat valid: o referință
        # reutilizată din greșeală (ex. #9290) nu trebuie să mai lege facturi noi
        # de o comandă epuizată.
        if not include_invoiced:
            domain = ["&", ("invoice_status", "!=", "invoiced")] + domain

        # Prepend AND conditions in flat form to avoid ValueError on nested lists
        if partner_id:
            domain = ["&", ("partner_id", "=", partner_id)] + domain
        if company_id:
            domain = ["&", ("company_id", "=", company_id)] + domain

        return domain

    @api.model
    def _purchase_ref_matches(self, purchase, ref_to_use):
        """True când comanda are exact referința, sau când referința e doar numerică
        și coincide cu cifrele de la sfârșitul numelui comenzii, fără zerourile din
        față: „1857” găsește „P01857”, dar nu și „P11857”."""
        if ref_to_use in (purchase.partner_ref, purchase.origin, purchase.name):
            return True
        if not ref_to_use.isdigit():
            return False
        digits = re.search(r"(\d+)$", purchase.name or "")
        return bool(digits) and digits.group(1).lstrip("0") == ref_to_use.lstrip("0")

    def _purchase_search_from_ref(self, ref_to_use, include_invoiced=False, limit=None):
        """Comenzile de achiziție ale furnizorului și companiei mesajului care au referința."""
        self.ensure_one()
        domain = self._purchase_search_domain_from_ref(
            ref_to_use,
            partner_id=self.partner_id.id if self.partner_id else False,
            company_id=self.company_id.id if self.company_id else False,
            include_invoiced=include_invoiced,
        )
        found = self.env["purchase.order"].search(domain)
        found = found.filtered(lambda po: self._purchase_ref_matches(po, ref_to_use))
        return found[:limit] if limit else found

    def action_create_or_link_purchase(self):
        """[DEPRECATED] Păstrat pentru compatibilitate înapoi.

        Redirecționează către `action_create_purchase` care implementează
        comportamentul cerut: caută și dacă nu găsește, creează.
        """
        return self.action_create_purchase()

    def action_find_purchase(self):
        """Găsește și leagă o comandă de achiziție după referință, fără creare.

        - Dacă găsește exact una: o leagă, postează nota și deschide formularul.
        - Dacă găsește mai multe: deschide lista cu domeniul de căutare.
        - Dacă nu găsește: ridică un mesaj informativ (nu creează nimic).
        - Dacă mesajul e deja legat de o comandă (al doilea click pe același
          mesaj): doar deschide comanda, fără să reproceseze XML-ul - reprocesarea
          declanșează importul automat din `deltatech_purchase_ubl`, care poate crea
          produse/linii/recepție/factură duplicate (vezi tichet #9055).
        """
        self.ensure_one()
        if self.message_type not in ("in_invoice", "in_receipt"):
            raise UserError(
                self.env._("Această acțiune este disponibilă doar pentru facturile de achiziție primite prin SPV.")
            )
        if self.purchase_order_id:
            # deja legat: doar deschidem comanda, fără să reimportăm XML-ul (tichet #9055)
            return self._action_open_purchase_form(self.purchase_order_id)
        ref_to_use = self._get_purchase_ref()
        if not ref_to_use:
            raise UserError(
                self.env._(
                    "Nu există o referință pentru a căuta comanda de achiziție. Completați câmpul Reference sau Purchase Reference."
                )
            )

        found = self._purchase_search_from_ref(ref_to_use)

        if len(found) == 1:
            self.purchase_order_id = found.id
            xml_attachment = self._post_spv_xml_on_purchase(found)
            return self._action_review_purchase_import(found, xml_attachment)

        if len(found) > 1:
            return self._action_open_purchase_list([("id", "in", found.ids)])

        # Niciun rezultat: spune dacă referința e pe o comandă deja facturată
        # (filtrul de mai sus o exclude intenționat, vezi #9290).
        invoiced = self._purchase_search_from_ref(ref_to_use, include_invoiced=True).filtered(
            lambda po: po.invoice_status == "invoiced"
        )[:5]
        if invoiced:
            raise UserError(
                self.env._(
                    "Comanda de achiziție %(orders)s are referința '%(ref)s', dar este "
                    "deja facturată complet (%(bills)s). Legați factura din câmpul "
                    "Factură sau verificați dacă nu e o factură duplicat.",
                    orders=", ".join(invoiced.mapped("name")),
                    ref=ref_to_use,
                    bills=", ".join(invoiced.invoice_ids.filtered(lambda m: m.state != "cancel").mapped("display_name"))
                    or "-",
                )
            )
        raise UserError(
            self.env._(
                "Nu a fost găsită nicio comandă de achiziție după referința '%s'.",
                ref_to_use,
            )
        )

    def action_create_purchase(self):
        """Caută mai întâi comanda după referință; dacă nu găsește, creează una.

        - 1 rezultat: leagă și deschide comanda, postează nota cu XML.
        - >1 rezultate: deschide lista de comenzi pentru alegere (nu creează).
        - 0 rezultate: creează un PO draft pe partenerul setat, îl leagă și deschide,
          apoi postează nota cu XML. Dacă lipsește partenerul, ridică eroare.
        - Dacă mesajul e deja legat de o comandă (al doilea click pe același
          mesaj): doar deschide comanda, fără să reproceseze XML-ul - reprocesarea
          declanșează importul automat din `deltatech_purchase_ubl`, care poate crea
          produse/linii/recepție/factură duplicate (vezi tichet #9055).
        """
        self.ensure_one()
        if self.message_type not in ("in_invoice", "in_receipt"):
            raise UserError(
                self.env._("Această acțiune este disponibilă doar pentru facturile de achiziție primite prin SPV.")
            )
        if self.purchase_order_id:
            # deja legat: doar deschidem comanda, fără să reimportăm XML-ul (tichet #9055)
            return self._action_open_purchase_form(self.purchase_order_id)
        ref_to_use = self._get_purchase_ref()
        if not ref_to_use:
            raise UserError(
                self.env._(
                    "Nu există o referință pentru a căuta sau crea comanda de achiziție. Completați câmpul Reference sau Purchase Reference."
                )
            )

        found = self._purchase_search_from_ref(ref_to_use)

        if len(found) == 1:
            self.purchase_order_id = found.id
            xml_attachment = self._post_spv_xml_on_purchase(found)
            return self._action_review_purchase_import(found, xml_attachment)

        if len(found) > 1:
            return self._action_open_purchase_list([("id", "in", found.ids)])

        # 0 rezultate: creăm
        if not self.partner_id:
            raise UserError(
                self.env._(
                    "Nu există un partener setat pe mesaj. Setați partenerul înainte de a crea comanda de achiziție."
                )
            )

        po_vals = {
            "partner_id": self.partner_id.id,
            "partner_ref": ref_to_use,
            "origin": self.name or ref_to_use,
            "company_id": self.company_id.id if self.company_id else False,
        }
        po = self.env["purchase.order"].create(po_vals)
        self.purchase_order_id = po.id
        xml_attachment = self._post_spv_xml_on_purchase(po)
        return self._action_review_purchase_import(po, xml_attachment)
