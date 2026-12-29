## 19.0.1.1.1 (2026-12-29)

- Romanian translation: the option "Storno (red reversal)" and its help are shown as "Storno în roșu"
  in the Romanian interface.

## 19.0.1.1.0 (2026-12-22)

- The account usage field (`l10n_ro_usage`) moved to the new module `l10n_ro_account_function`,
  which fills it from the OMFP 1802/2014 table, the same one used by SAF-T. The code lists of this
  module are removed. Existing values are kept.
- Upgrade script, on the companies with Romania as fiscal country: accounts left on a wrong function
  by the former lists are corrected (4423 was activ, 5187 was pasiv, and accounts on Bifunctional
  where OMFP gives Activ or Pasiv, such as 1175, 467, 490, 616-618, 694, 697, 794). Other values
  set by hand are kept; a Bifunctional set by hand on such an account cannot be told apart from the
  default and is corrected too. The script is covered by a test.

## 19.0.1.0.1 (2026-10-09)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`.

## 19.0.1.0.0 (2026-10-07)

- Module renamed from `l10n_ro_account_storno` to `l10n_ro_storno_enhancement`: the
  former technical name is already registered on Odoo Apps by another publisher.
- Databases with the former module installed are migrated automatically when the new
  module is installed: fields, views and the account usage values are kept, and the
  former module is removed from the module list (same steps as `merge_module` from
  Odoo upgrade-util, without depending on it).

## 19.0.0.0.5 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.
