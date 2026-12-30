## 20.0.3.4.32 (2026-12-30)

**Fixed**

- The addresses in the PDF reports no longer have the icon names (`location_on`) printed over them: on Odoo 20 the icons are a font that the PDF engine does not load, so they are not printed.

## 20.0.3.4.31 (2026-12-25)

**Changed**

- Consultant sheet: the corrected invoice on credit notes, the price header for discounted lines and
  the legal mention missing from drafts.

## 20.0.3.4.30 (2026-12-25)

**Fixed**

- Credit notes print the number and date of the corrected invoice.
- The unit price column header states that the price is after discount, when the undiscounted price option is off.
- Draft invoices no longer print the "valid without signature and stamp" mention.

## 20.0.3.4.29 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.3.4.28 (2026-10-22)

- Listed on Odoo Apps as *Romania - Invoice Report* (was *Romania - Invoice Report Terrabit*), with the same title on the Apps banner.
  The technical name `l10n_ro_invoice_report` does not change.

## 20.0.3.4.27 (2026-10-13)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`, with the Odoo 20 badge.

## 20.0.3.4.25 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.3.4.24 (2026-09-24)

- Fix: vendor bills showed `payment_reference` twice. The `header_left_group` xpath added `delegate_id`/`mean_transp`/`payment_reference` for customer invoices only, but the `invisible` condition was set on the `<xpath>` node itself instead of on each field — Odoo's inheritance engine drops attributes on a `position="inside"` xpath and only copies its children, so the condition was silently ignored and all three fields showed on every move type, duplicating the `payment_reference` already shown (correctly) by the core view for vendor bills.

## 19.0.3.4.23 (2026-09-21)

- Cash voucher / payment disposal (14-4-1 / 14-4-4): dropped the signature block (Manager, Cashier, Amount received/deposited) and renamed `Depositor` to `Payer`. The models in Annex 3 to OMFP 2634/2015 do carry signature rows, but art. 4 (2) of the same order lets each entity adapt the models: what stays mandatory is the minimum content, which the document keeps in full. The pre-printed rows were never filled in — signatures go on the printed copy.

## 19.0.3.4.20 (2026-08-31)

- Fix invoice reports with manual cash reconciliations that are not linked to an `account.payment` and therefore do not provide `payment_type` in Odoo's payment widget.

## 19.0.3.4.19 (2026-08-15)

- Imp: `account.move.delegate_id` is now indexed. It is a foreign key to `res_partner` on a table above 400 MB on high-volume instances; without an index, deleting or merging a partner scans the whole table for each row touched.
  Context: `res_partner` is referenced by ~158 foreign-key columns; on a production database 77 of them had no index, so a single partner deletion triggered sequential scans over 3.180 MB of tables. Deleting 5.350 merged partner records took over 8 minutes without indexes and 190 seconds with them, foreign keys left ENABLED.
