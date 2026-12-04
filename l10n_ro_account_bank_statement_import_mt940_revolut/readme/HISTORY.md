## 20.0.1.0.6 (2026-12-04)

**Changed**

- Migration to 20.0, with the consultant sheet, the screenshots test and `readme/USAGE.md` from 19.0.

## 19.0.1.0.5 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 19.0.1.0.4 (2026-10-22)

- Listed on Odoo Apps as *Revolut MT940 Statement Import* (was *MT940 Revolut Format Bank Statements Import*). The technical name `l10n_ro_account_bank_statement_import_mt940_revolut` does not change.

## 19.0.1.0.3 (2026-10-09)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`.

## 19.0.1.0.2 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.1.0.1 (2026-09-05)

- Fix: `_revolut_journal_exists` looked up the matching journal by IBAN alone
  (`limit=1`, no currency filter), so it always returned the first journal
  found on that IBAN regardless of which currency wallet was being checked.
  With a single journal per IBAN this happened to work, but as soon as a
  second journal (a different currency) is linked to the same IBAN - the
  intended way to import all of a Revolut account's currency wallets - every
  wallet other than the first journal's currency was silently dropped as
  "no matching journal", even though one existed. The lookup now checks all
  journals sharing that IBAN.
- Fix: the same currency-blind lookup also existed in the base wizard's
  `_match_journal` (shared `account_statement_import_file` module, not
  touched here) - overridden locally for Revolut imports.
- Fix: the currency lookup in `_revolut_journal_exists` didn't set
  `active_test=False`, so a currency inactive in Settings (but still used
  by a journal) was treated as "not found" and its wallet dropped.
  Ported from 18.0.

## 19.0.1.0.0

- Initial version: MT940 parser for Revolut Business exports (multiple
  currency-wallet blocks under the same IBAN), matching each wallet to its
  own bank journal.
