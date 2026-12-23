This module extends Odoo's storno accounting for the Romanian localization: corrections
are booked "in red", with negative amounts on the same side of the account as the
original entry, so the turnover of the accounts is not inflated by a reversal on the
opposite side.

**Key features:**

- **Reversed entries marked as storno:** when the "Storno accounting" setting of the company
  is on (enabled automatically when Romania is the fiscal country), standard Odoo already posts
  the lines of a reversed miscellaneous entry in red, but leaves the entry itself unmarked. The
  module marks the whole entry as storno, so the "Is Storno" field on the Other Info tab shows
  the result, and reversing a storno entry gives back a normal entry.
- **Manual storno on journal entries:** the "Storno (red reversal)" option on a draft
  miscellaneous entry marks it as storno, for corrections recorded by hand in red: enter the
  amounts as negative values, on the side of the corrected entry. It also needs the "Storno
  accounting" setting of the company.
- **Account usage:** the "Usage" field on accounts (Activ, Pasiv or Bifunctional) comes from
  `l10n_ro_account_function`, which fills it from the Romanian chart of accounts
  (OMFP 1802/2014) and is installed together with this module.
- **Former name:** the module was previously called `l10n_ro_account_storno`. When it is
  installed on a database that has the former module, it takes over its data
  automatically, keeping the account usage values.
