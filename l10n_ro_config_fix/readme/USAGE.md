The module has no settings of its own: it installs automatically with `l10n_ro_config` and works
on every company.

**The problem it fixes**

Take a company whose **Fiscal Country** (**Invoicing → Configuration → Settings**, **Taxes**
block) is Romania, but whose chart of accounts (**Fiscal Localization**, **Initial Setup**
block) is not the Romanian one, for example the generic chart. Without this module, `l10n_ro_config` does not treat
it as Romanian: in **Settings**, the **România** app shows its block titles with no settings under
them.

![Settings, România app without the module: the Partners & Addresses, Accounting, ANAF Integration and Stock blocks only show their titles, with no settings](static/description/en/01_setari_ascunse_fara_modul.png)

**With the module**

Open **Invoicing → Configuration → Settings** and pick **România** in the left panel. The Romanian
settings are back: the Romanian module options under **Partners & Addresses**, and under
**Accounting** the **Romania - Use Romanian Accounting** option and the company settings
(**Romania - Share Capital**, **Romania - CAEN Code**, the fiscal positions for VAT on payment and
for inverse taxation). The chart of accounts is still the generic one: the fiscal country is
enough.

![Settings, România app with the module: the Romanian module options under Partners & Addresses, and under Accounting the Romania - Use Romanian Accounting option (1) and the Share Capital, CAEN Code and fiscal position settings (2)](static/description/en/02_setari_vizibile_cu_modul.png)

The same rule applies outside Settings, on the forms, lists and searches of the models that use
the `l10n_ro_config` mixin (journals, invoices, transfers, products...): Romanian fields, filters
and buttons are no longer hidden, and the Romanian actions come back in the **Action** menu.

**Good to know**

- The **România** app only shows when the company's fiscal country is Romania, and only for users
  in the **Romania Menus** group (the administrator has it by default).
- The module does not tick **Romania - Use Romanian Accounting**. OCA code that reads this option
  directly (part of the Romanian stock accounting, for example) still follows the chart of
  accounts.
- On a standard Romanian company, with the Romanian chart of accounts, nothing changes.
