## 20.0.1.1.0 (2026-12-25)

- The entries of the cash receipts and disposals get the matching document type of
  `l10n_ro_account_move_document_type` (*Receipt*, *Supplier Receipt*, *Payment Disposal*,
  *Cash Collection Disposal*), shown in the Romanian journals instead of *Cash Document*. The
  module is installed as a dependency; the existing entries that still have a default type (*Cash
  Document*, *Journal Entry* or empty) are updated on upgrade; any other type is kept.
- A payment created on a bank journal without an explicit journal keeps the bank document type.
- Consultant sheet (`readme/FISA_CONSULTANT.md`).
- Ported from 19.0.1.1.0.

## 20.0.1.0.7 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.1.0.6 (2026-10-22)

- Listed on Odoo Apps as *Romania - Cash Journal Numbering* (was *Romania - Cash Sequence*), with the same title on the Apps banner.
  The technical name `l10n_ro_account_sequence` does not change.

## 20.0.1.0.5 (2026-10-13)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`, with the Odoo 20 badge.

## 20.0.1.0.4 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.
