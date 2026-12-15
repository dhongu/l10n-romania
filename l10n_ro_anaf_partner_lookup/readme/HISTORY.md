## 20.0.1.4.2 (2026-12-15)

- A CUI unknown to ANAF is reported as `not_found` instead of `unavailable`: ANAF answers 404 in this
  case, with the usual body.

## 20.0.1.4.1 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.1.4.0 (2026-11-04)

- `vies_lookup(vat)` looks an intra-community VAT number up in VIES, the REST service of the European
  Commission (free, no key), with the same shape of answer as `lookup()`: the state, and the partner
  values with the name, the street, the postal code and the city split from the free text address
  VIES gives. Greece is `EL` and Northern Ireland `XI`, as in VIES. The check digits are checked
  before VIES is asked; a member state that keeps the name to itself (Germany, Spain) gives only
  the Tax ID and the country (`has_details` false). Whether the number is registered comes from
  `isValid`; `userError` only says whether VIES could process the request.
- As in `lookup()`, the partner values carry no `is_company`: Odoo 20 computes it from the Tax ID.
  The VIES system parameters are read with `get_str` / `get_int`: an invalid timeout falls back to
  the 10 s default.

## 20.0.1.3.0 (2026-10-29)

- The answer also says whether the company applies VAT on payment (`vat_on_payment`, from the ANAF
  RTVAI register). Where `l10n_ro_anaf_partner` defines the *VAT on Payment (RTVAI)* flag, the
  partner values carry it too; an answer without the RTVAI block leaves it untouched.

## 20.0.1.2.1 (2026-10-28)

- Migration to 20.0. `is_company` is computed from the Tax ID and the CUI is the Company ID
  (`RO_EN`) deduced from it: the partner values returned by `lookup` no longer carry `is_company`.
- The request timeout is read with `get_int`: an invalid value falls back to the 10 s default.

## 19.0.1.2.1 (2026-10-24)

- The registered office comes first, the fiscal domicile only when ANAF gives no registered office:
  the invoice must show the registered office (Law 31/1990, art. 74). The address still comes
  whole from one block.

## 19.0.1.2.0 (2026-10-24)

- The whole address comes from one ANAF block: the fiscal domicile, else the registered office.
  The postal code is no longer taken from the other block or from the general data, which gave
  addresses that do not exist (a street in Sector 2 with a postal code from Sector 6).
- When the block has no postal code and `l10n_ro_zip` is installed, it is looked up in `res.zip`
  by street, locality and county, with the number ranges of long streets (odd and even apart); a
  village without streets gets the postal code of the locality. Without a single match it stays
  empty.

## 19.0.1.1.0 (2026-10-23)

- Where the partner has a `city_id` (base_address_extended, with the cities of `l10n_ro_city`),
  it is filled in too: the Bucharest sector, else the locality by name in its county, told apart
  by the commune ANAF writes next to a village and then by the postal code, else by the postal
  code (street by street with `l10n_ro_zip`). Without a single match it is left empty.

## 19.0.1.0.3 (2026-10-23)

- Main image for the Odoo Apps Store (banner); the manifest points to it in `images`.

## 19.0.1.0.2 (2026-10-23)

- The caller can choose how long to wait for ANAF (`timeout`); the result also gives the date the
  company became inactive and the trade register number, even when the partner has no field for
  it.

## 19.0.1.0.1 (2026-10-23)

- A village is the locality without its commune or town: "Sat Filipești Com. Filipești" gives
  "Filipești"; the "Orș." prefix of a town is removed too.
- The trade register number (J…) goes only to the NRC field: the Company ID stays the CUI,
  as `l10n_ro` computes it from the Tax ID and e-Factura uses it.

## 19.0.1.0.0 (2026-10-22)

- Initial version: ANAF lookup by CUI (v9 service) returning the partner data, the VAT payer,
  inactive and struck off status, with the CUI control digit checked first and the Bucharest
  sector as the locality (taken from the postal code when ANAF does not write it).
- Named `l10n_ro_anaf_partner_lookup` (first published as `l10n_ro_anaf_lookup`, renamed
  before any installation); the system parameters are `l10n_ro_anaf_partner_lookup.url` and
  `l10n_ro_anaf_partner_lookup.timeout`.
