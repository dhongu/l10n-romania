## Select the SPV messages

Go to **Invoicing → Accounting → SPV → Messages SPV** (**Accounting** app when Odoo
Accounting is installed). Filter the messages to hand over, for instance the received
invoices of one month by **Invoice Date**, and select them (the header checkbox selects
every message shown). Open **Actions** and choose **Export Attachments**.

Only messages whose ANAF archive was downloaded bring a file. To group the files by
supplier, process the messages into vendor bills first (**Get Invoice** / **Create
Invoice**).

![Messages SPV list with four received invoices selected, the Actions menu open and the Export Attachments option highlighted](static/description/en/01_lista_mesaje_spv.png)

## Choose the export options

- **Group by VAT** (checked by default): one folder per supplier, named after the
  fiscal code of the vendor bill partner (e.g. `RO14567890/`); messages without a
  vendor bill go to `no_vat/`. Unchecked, all the files are at the root of the archive.
- **What to download**: **All**, **Only zip** (the signed ANAF ZIP: invoice XML and
  signature) or **Only PDF** (the ANAF PDF, exported only when a `<upload id>.pdf`
  file is attached to the vendor bill; recent versions of `l10n_ro_message_spv` no
  longer store it).

Click **Apply**.

![Export Attachments wizard with Group by VAT checked, What to download set to All and the Apply button highlighted](static/description/en/02_asistent_export.png)

## Download the archive

The dialog shows **Export Complete** and the file `attached_files.zip`; click it to
download. The signed ZIP files inside are named after the ANAF upload id:

```text
attached_files.zip
├── RO14567890/
│   ├── 4720311901.zip
│   └── 4720312050.zip
├── RO21908765/
│   └── 4720311877.zip
└── no_vat/
    └── 4720312199.zip
```

![Export Complete dialog with the attached_files.zip file ready to download and the Exit button](static/description/en/03_export_finalizat.png)

## Known limitation

The archives downloaded by the scheduled action belong to the system user until they
are moved to the vendor bill (**Get Invoice**, or automatically when the bill is
posted). A user without administration rights therefore gets an access error on
**Apply** when the selection holds unprocessed messages or messages processed with
**Create Invoice**: run **Get Invoice** first and leave the unprocessed messages out,
or run the export with an administrator, until this is fixed.
