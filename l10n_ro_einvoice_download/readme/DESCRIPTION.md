This module adds a wizard that exports, as a single ZIP archive, the files
attached to the SPV messages downloaded from ANAF (e-Factura).

The wizard is available as the **Export Attachments** list action on **Messages SPV**
and lets you choose:

- **Group by VAT** - the exported files are placed in a folder named after the
  fiscal code of the commercial partner of the invoice linked to the message, so an
  archive covering several partners stays readable; messages without a linked
  invoice, or whose partner has no fiscal code, go to a `no_vat` folder;
- **What to download** - the signed ANAF ZIP file, the ANAF PDF, or both. The ANAF
  PDF is exported only when a `<upload id>.pdf` file is attached to the linked
  invoice; current versions of `l10n_ro_message_spv` render it on demand and no
  longer store it, so for recently processed invoices only the ZIP is exported.

It is meant for the periodic hand-over of the received invoices to the
accounting department or to an external accounting service.
