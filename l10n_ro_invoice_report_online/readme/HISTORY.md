## 20.0.1.0.4 (2026-12-30)

**Fixed**

- The addresses in the PDF reports no longer have the icon names (`location_on`) printed over them: on Odoo 20 the icons are a font that the PDF engine does not load, so they are not printed.

## 20.0.1.0.3 (2026-12-25)

**Changed**

- Consultant sheet: the corrected invoice on credit notes, the price header for discounted lines and
  the legal mention missing from drafts.

## 20.0.1.0.2 (2026-12-25)

**Fixed**

- Credit notes print the number and date of the corrected invoice.
- The unit price column header states that the price is after discount, when the undiscounted price option is off.
- Draft invoices no longer print the "valid without signature and stamp" mention.

## 20.0.1.0.1 (2026-11-16)

- Am pus înapoi `__init__.py` gol: uneltele OCA (manifestoo, oca-checks-odoo-module) nu
  recunosc un modul fără el, așa că pica CI-ul suitelor care depind de acest modul.
  Modulul tot nu are cod Python și se importă în continuare pe Odoo Online.
- Marcaj Odoo Online explicit: `"online": true` în `static/description/banner.json`
  (bannerul nu îl mai deduce din lipsa fișierelor `.py`).

## 20.0.1.0.0

- Port to 20.0: the RO header replaces the `information_block` and `address` blocks of
  the invoice (no longer a `<div>`), the line description prints `label`, `t-esc` becomes
  `t-out`, `amount_in_words` gets its values as `t-call` attributes, `report_file` is dropped
  and the delegate also accepts the contacts of a company. The `transfer` branches of the
  payment report are dropped: in 20.0 a payment is only inbound or outbound.

## 19.0.1.0.0

- First version: the data-only variant of `l10n_ro_invoice_report`, importable on Odoo Online.
  The report templates are the same QWeb, on manual `x_` fields; the helpers of the report
  (deliveries, receipt detection, journal type and direction of the payments, amount in words)
  are computed in QWeb; the onchange of the delegate, the payment bank account of the partner
  and *Set origin from pickings* are automation rules and server actions; the settings are on
  the company form. The manifest excludes `l10n_ro_invoice_report`.
