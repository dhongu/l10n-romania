# © 2026 Terrabit
# See README.rst file on addons root folder for license details
#
# Capturi de ecran pentru fișa „Exportul fișierelor e-Factura într-o arhivă ZIP" (RO, fișă),
# pentru readme/USAGE.md (EN, Apps Store) și GIF-ul demo (EN). Mesajele SPV au arhive ZIP
# construite local, fără apeluri la ANAF.
#
# Rulare — RESTRÂNSĂ LA CLASĂ, altfel se rescriu capturile tuturor modulelor cu test de fișe:
#   ./odoo/odoo-bin -c odoo.conf -d <db> \
#       -i l10n_ro_einvoice_download,l10n_ro,l10n_ro_doc_screenshots \
#       --test-tags=/l10n_ro_einvoice_download:TestEinvoiceDownloadScreenshots --stop-after-init
import base64
import io
import unittest
import zipfile

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None

# (furnizor, CUI, număr factură, data, total, id descărcare, id încărcare)
SUPPLIERS = [
    ("Termo Instal Distribuție SRL", "RO14567890", "TID 4521", "2026-11-03", 1210.0, "5120656685", "4720311901"),
    ("Clima Parts Europe SRL", "RO21908765", "CPE-2026-1187", "2026-11-05", 2420.0, "5120656671", "4720311877"),
    ("Termo Instal Distribuție SRL", "RO14567890", "TID 4588", "2026-11-12", 605.0, "5120656702", "4720312050"),
]
# mesaj descărcat, dar încă neprocesat în factură: ajunge în folderul „no_vat"
UNPROCESSED = ("Electro Automatizări SRL", "RO33018422", "EA 00917", "2026-11-14", 726.0, "5120656730", "4720312199")

INVOICE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
  <cbc:ID>{ref}</cbc:ID>
  <cbc:IssueDate>{date}</cbc:IssueDate>
</Invoice>
"""

# pașii din listă, rulați în ordine într-o singură funcție async (un `evaluate` așteaptă o promisiune)
SELECT_ALL = (
    "const all = document.querySelector('thead .o_list_record_selector input');"
    "if (all && !all.checked) { all.click(); }"
    "await new Promise((r) => setTimeout(r, 1000));"
)
OPEN_ACTIONS = (
    "const btn = document.querySelector('.o_cp_action_menus .dropdown-toggle, .o_cp_action_menus button');"
    "if (btn) { btn.click(); }"
    "await new Promise((r) => setTimeout(r, 1000));"
)
APPLY = (
    "const apply = document.querySelector(\".modal button[name='do_export']\");"
    "if (apply) { apply.click(); }"
    "await new Promise((r) => setTimeout(r, 2500));"
)


def _click_export(label):
    return (
        f"const item = [...document.querySelectorAll('.o-dropdown-item')].find((i) => i.innerText.trim() === '{label}');"
        "if (item) { item.click(); }"
        "await new Promise((r) => setTimeout(r, 2000));"
    )


# coloanele opționale care nu țin de export sunt ascunse, ca CIF-ul și numele furnizorului să apară
# întregi; meniul Acțiuni lasă vizibilă bulina de marcaj a opțiunii de export
TIDY = (
    "const style = document.createElement('style');"
    "style.textContent = ['message_type', 'invoice_date_due', 'date', 'currency_id', 'review_state']"
    "  .map((n) => `th[data-name='${n}'], td[name='${n}']`).join(', ') + ' { display: none !important; }'"
    "  + ' .o-dropdown--menu { overflow: visible !important; }'"
    "  + ' .o_list_table { table-layout: auto !important; width: 100% !important; }'"
    "  + ' .o_list_table th { width: auto !important; min-width: 0 !important; }';"
    "document.head.appendChild(style);"
)


def _js(*parts):
    # la final scoatem focusul, ca valoarea câmpului activ să nu apară selectată pe captură
    return "(async () => {" + TIDY + "".join(parts) + "document.activeElement && document.activeElement.blur();})()"


EXPORT_LABEL = {"ro_RO": "Exporta atasamente", "en_US": "Export Attachments"}


@tagged("-at_install", "post_install", "fise_screenshots")
class TestEinvoiceDownloadScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_einvoice_download"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        cls.prepare_ro_company(name="RO Company")
        env = cls.env
        company = env.company
        admin = env.ref("base.user_admin")
        admin.write({"company_ids": [(6, 0, company.ids)], "company_id": company.id})
        admin.group_ids = [(3, env.ref("base.group_multi_company").id)]

        partners = {}
        messages = env["l10n.ro.message.spv"]
        for name, vat, ref, date, total, download_id, request_id in [*SUPPLIERS, UNPROCESSED]:
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as archive:
                archive.writestr(f"{request_id}.xml", INVOICE_XML.format(ref=ref, date=date))
                archive.writestr(f"semnatura_{request_id}.xml", "<Signature/>")
            attachment = env["ir.attachment"].create(
                {"name": f"{request_id}.zip", "raw": buffer.getvalue(), "mimetype": "application/zip"}
            )
            vals = {
                "name": download_id,
                "request_id": request_id,
                "cif": vat,
                "partner_name": name,
                "ref": ref,
                "invoice_date": date,
                "date": f"{date} 09:15:00",
                "message_type": "in_invoice",
                "state": "downloaded",
                "amount_untaxed": round(total / 1.21, 2),
                "amount_tax": round(total - total / 1.21, 2),
                "amount": total,
                "attachment_id": attachment.id,
                "file_name": f"{request_id}.zip",
                "company_id": company.id,
            }
            if ref != UNPROCESSED[2]:
                if vat not in partners:
                    partners[vat] = env["res.partner"].create({"name": name, "vat": vat, "is_company": True})
                partner = partners[vat]
                bill = env["account.move"].create(
                    {
                        "move_type": "in_invoice",
                        "partner_id": partner.id,
                        "ref": ref,
                        "invoice_date": date,
                        "invoice_line_ids": [
                            (0, 0, {"name": "Materiale", "quantity": 1, "price_unit": vals["amount_untaxed"]})
                        ],
                    }
                )
                bill.action_post()
                vals.update({"invoice_id": bill.id, "partner_id": partner.id, "state": "done", "invoice_amount": total})
            messages |= messages.create(vals)
        cls.messages = messages
        env.flush_all()

    def _list_url(self):
        action = self.env.ref("l10n_ro_message_spv.action_l10n_ro_message_spv")
        menu = self.env.ref("l10n_ro_message_spv.menu_l10n_ro_message_spv")
        return f"action={action.id}&menu_id={menu.id}&view_type=list"

    def _shots(self):
        export_item = {lang: f".o-dropdown-item:has-text('{label}')" for lang, label in EXPORT_LABEL.items()}
        open_wizard = {lang: (SELECT_ALL, OPEN_ACTIONS, _click_export(label)) for lang, label in EXPORT_LABEL.items()}
        return [
            {
                "url": self._list_url(),
                "name": "01_lista_mesaje_spv.png",
                "wait": ".o_list_view .o_data_row",
                "eval": _js(SELECT_ALL, OPEN_ACTIONS),
                "eval_wait": 1500,
                "highlight": [".o_selection_box", ".o_cp_action_menus .dropdown-toggle", export_item],
                "settle": 1500,
            },
            {
                "url": self._list_url(),
                "name": "02_asistent_export.png",
                "wait": ".o_list_view .o_data_row",
                "eval": {lang: _js(*parts) for lang, parts in open_wizard.items()},
                "eval_wait": 2000,
                "highlight": [
                    ".modal div[name='group_by_vat']",
                    ".modal div[name='files_to_download']",
                    ".modal button[name='do_export']",
                ],
                "settle": 1500,
            },
            {
                "url": self._list_url(),
                "name": "03_export_finalizat.png",
                "wait": ".o_list_view .o_data_row",
                "eval": {lang: _js(*parts, APPLY) for lang, parts in open_wizard.items()},
                "eval_wait": 3000,
                "highlight": [".modal div[name='data_file']"],
                "settle": 1500,
            },
        ]

    def test_capture_fise(self):
        """RO: capturile fișei consultant."""
        self.capture_screenshots(self._shots(), viewport=(1920, 950))

    def test_capture_usage(self):
        """EN: capturile pentru readme/USAGE.md."""
        self.capture_screenshots(self._shots(), lang="en_US", viewport=(1920, 950))

    def test_archive_content(self):
        """Conținutul arhivei din capturi, cum îl arată fișa: un folder pe CUI, „no_vat" pentru mesajul
        fără factură, doar ZIP-urile semnate (PDF-ul ANAF nu e stocat pe facturile noi)."""
        wizard = (
            self.env["invoice.files.export"]
            .with_context(active_model="l10n.ro.message.spv", active_ids=self.messages.ids)
            .create({"group_by_vat": True, "files_to_download": "all"})
        )
        wizard.do_export()
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(wizard.data_file))) as archive:
            names = sorted(archive.namelist())
        self.assertEqual(wizard.name, "attached_files.zip")
        self.assertEqual(
            names,
            [
                "RO14567890/4720311901.zip",
                "RO14567890/4720312050.zip",
                "RO21908765/4720311877.zip",
                "no_vat/4720312199.zip",
            ],
        )

    def _gif_steps(self):
        return [
            {"goto": self._list_url(), "wait": ".o_list_view .o_data_row"},
            {"caption": "Received e-Invoices arrive as SPV messages", "hold": 1800},
            {"caption": "The accountant selects the month's invoices"},
            {"click": "thead .o_list_record_selector input", "hold": 900},
            {
                "click": ".o_cp_action_menus .dropdown-toggle, .o_cp_action_menus button",
                "wait_after": ".o-dropdown-item",
            },
            {"click": ".o-dropdown-item:has-text('Export Attachments')", "wait_after": ".modal .o_form_view"},
            {
                "caption": "Files are grouped in one folder per supplier",
                "move": ".modal div[name='group_by_vat']",
                "hold": 1500,
            },
            {"caption": "One ZIP archive holds all the signed files"},
            {"click": ".modal button[name='do_export']", "wait_after": ".modal div[name='data_file']"},
            {"move": ".modal div[name='data_file']", "hold": 2500},
            {"caption": "", "hide_cursor": True, "hold": 600},
        ]

    def test_capture_gif(self):
        """GIF-ul demo, în limba paginii de Apps (EN)."""
        self.capture_gif(self._gif_steps(), lang="en_US")
