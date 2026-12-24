## 19.0.1.0.3 (2026-12-24)

**Changed**

- Consultant sheet: the corrected invoice on credit notes, the price header for discounted lines and
  the legal mention missing from drafts.

## 19.0.1.0.2 (2026-12-24)

**Fixed**

- Credit notes print the number and date of the corrected invoice.
- The unit price column header states that the price is after discount, when the undiscounted price option is off.
- Draft invoices no longer print the "valid without signature and stamp" mention.

## 19.0.1.0.1 (2026-11-16)

- Am pus înapoi `__init__.py` gol: uneltele OCA (manifestoo, oca-checks-odoo-module) nu
  recunosc un modul fără el, așa că pica CI-ul suitelor care depind de acest modul.
  Modulul tot nu are cod Python și se importă în continuare pe Odoo Online.
- Marcaj Odoo Online explicit: `"online": true` în `static/description/banner.json`
  (bannerul nu îl mai deduce din lipsa fișierelor `.py`).

## 19.0.1.0.0

- First version: the data-only variant of `l10n_ro_invoice_report`, importable on Odoo Online.
  The report templates are the same QWeb, on manual `x_` fields; the helpers of the report
  (deliveries, receipt detection, journal type and direction of the payments, amount in words)
  are computed in QWeb; the onchange of the delegate, the payment bank account of the partner
  and *Set origin from pickings* are automation rules and server actions; the settings are on
  the company form. The manifest excludes `l10n_ro_invoice_report`.
