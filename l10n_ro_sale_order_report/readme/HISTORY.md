## 20.0.1.1.5 (2026-12-30)

**Fixed**

- The addresses in the PDF reports no longer have the icon names (`location_on`) printed over them: on Odoo 20 the icons are a font that the PDF engine does not load, so they are not printed.
- The final percent pro-forma deducts the amount already paid also on an order without payment terms (with `deltatech_sale_payment`): it used to show 100% of the order.
- Consultant sheet: the final pro-forma on an order without payment terms.

## 20.0.1.1.4 (2026-12-30)

**Fixed**

- The PDF of the quotation and of the sale order prints again the company block and the name, address and tax ID of the customer: on Odoo 20 they were left outside the body of the page.
- The invoicing and shipping addresses are printed on the quotation and on the sale order when they differ from the customer.

## 20.0.1.1.3 (2026-12-25)

**Fixed**

- The percent pro-formas know again whether they are the initial or the final one: on Odoo 20 the value did not reach the document template ([#894](https://github.com/dhongu/l10n-romania/issues/894)).
- The invoicing and shipping addresses are printed again on the percent pro-formas, for the same reason.
- The initial percent pro-forma takes the first line of the payment term, not the last one (#820).
- The percent pro-forma no longer repeats the totals of the whole order under the advance (#821).
- The final percent pro-forma prints without Deltatech Sale Payment: the balance is what remains
  after the first line of the payment term (#822).
- The percent pro-forma prints the customer name, the untaxed amount in the "without taxes" column
  and a header on the total column; the balance is no longer labelled as an advance.

## 20.0.1.1.2 (2026-12-08)

**Fixed**

- The sale order report replaced the whole product cell, so the product image (*Display Product Images*) and what other modules print there, such as the sketch of `deltatech_sketch_3d`, disappeared. Only the text of the line is customized now ([#893](https://github.com/dhongu/l10n-romania/issues/893)).

## 20.0.1.1.1 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.1.1.0 (2026-11-16)

- The product image on the sale order lines (the `include_image_line` company setting and its report columns) moved to the new `deltatech_sale_order_image` module, which this module now depends on. The setting keeps its name and value; nothing changes on the printed report.
- License changed from AGPL-3 to OPL-1, as the module now depends on an OPL-1 module.
- Development status lowered from Mature to Production/Stable: the CI rule requires a module to be no more mature than its dependencies, and `deltatech_sale_order_image` is Production/Stable.
- Consultant sheet (`readme/FISA_CONSULTANT.md`, text only, `consultant_sheet: simple`) and `Proforma inițială` spelling fixed in `ro.po`.

## 20.0.1.0.14 (2026-10-22)

- Listed on Odoo Apps as *Romania - Proforma Invoice Report* (was *Terrabit Sale Order Report*). The technical name `l10n_ro_sale_order_report` does not change.

## 19.0.1.0.13 (2026-10-09)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`.

## 19.0.1.0.12 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.1.0.11 (2026-08-25)

- Keep combo-row colspan calculation compatible with older Odoo 19 builds
  where the core sale report still uses the inline colspan formula and does
  not define `colspan_count`. Prefer the dynamic counter when available and
  fall back to the legacy formula otherwise.

## 19.0.1.0.10 (2026-08-24)

- Combo rows: initialize `combo_name_colspan` from the core `colspan_count`
  instead of the hardcoded `3 + discount + taxes` formula that Odoo 19 no
  longer uses. The old formula would silently drift out of sync with the
  header if core adds or removes optional columns. The module-specific
  increments (numbering, image, lead time columns) are kept, since the
  headers injected by this module do not bump the core counter.
  Added a regression test asserting that a rendered combo row spans exactly
  the header column count. (#518)

## 19.0.1.0.9 (2026-08-24)

- Fix module installation on current Odoo 19: the section colspan XPath was
  anchored on the exact core formula `3 + (1 if display_discount else 0) +
  (1 if display_taxes else 0)`, which core replaced with the dynamic
  `colspan_count` variable. The anchor now targets
  `//tr[@name='tr_section']/t[@t-set='section_name_colspan']`, independent of
  the internal formula. Added a regression assertion on rendered section
  colspans. (#517)

## 19.0.1.0.8 (2026-08-03)

- Fix the line numbering column (`No.`): it now counts only product lines.
  The number came from `line_index`, the index of the report loop over *all*
  order lines, so sections, subsections and notes consumed numbers even though
  they are not numbered themselves — an order with a section, a note and three
  products printed 2, 4, 6 instead of 1, 2, 3. A dedicated counter is now
  incremented only on the rendered product rows, which also keeps collapsed
  composition lines from consuming numbers.

## 19.0.1.0.7 (2026-07-31)

- Fix `TypeError: replace() argument 1 must be str, not bool` when rendering the
  sale order report on a line without a product. `line.product_id.display_name`
  evaluates to `False` on an empty recordset, so `line_name.replace(product_name,
  '', 1)` was called with a boolean. The product name is now stripped from the
  line description only when a product is actually set.
  - `make_description_smaller` had no guard at all and raised on every such line.
  - `exclude_product_name_from_description_offer` guarded the replacement but
    still evaluated `product_name in line_name`, which raises
    `TypeError: 'in <string>' requires string as left operand` in the same case.
