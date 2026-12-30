## 20.0.2.0.6 (2026-12-30)

- Adresele din rapoartele PDF nu mai au numele iconițelor (`location_on`) tipărit peste ele: în Odoo 20 iconițele sunt un font pe care motorul PDF nu îl încarcă, așa că nu se mai tipăresc.

## 20.0.2.0.5 (2026-12-25)

- A validated transfer prints every product that was moved, including products added by scanning
  in the Barcode app. Such a product has no demand, and the internal transfer note, the receptions
  and the delivery with price left it out of the lines and of the total, so the validated document
  could come out empty.
- The delegate of the transfer is printed under *Signature reception > Name* on the internal
  transfer note (instead of the destination location's user) and under *Name* on the consume
  voucher.
- Romanian labels on the printed documents: *Semnătura de recepție* (was missing the ă),
  *Locație de plecare* for the source location block (was a second *Sursa*) and *Comisia de
  recepție* written with ț (comma below).
- Ported from 19.0.2.0.3.

## 20.0.2.0.4 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.2.0.3 (2026-10-22)

- Listed on Odoo Apps as *Romania - Stock Picking Reports* (was *Romania - Terrabit - Picking Reports*). The technical name `l10n_ro_picking_report` does not change.

## 20.0.2.0.2 (2026-10-19)

- The settings screen is back: **Inventory > Configuration > Settings > Romanian Stock
  Documents** shows the options *Show taxes on reception report* (tax columns on the NIR)
  and *Show banks on picking report* (company bank accounts on stock documents). The screen
  was lost in the migration to 19.0, so the options could only be changed on the company
  record.

## 20.0.2.0.1 (2026-10-13)

- Banner Odoo Apps (`static/description/main_screenshot.png`), generat din `banner.json`, cu insigna Odoo 20.

## 20.0.2.0.0 (2026-10-12)

- Module renamed from `l10n_ro_stock_picking_report` to `l10n_ro_picking_report`: the
  former technical name is already registered on Odoo Apps by another publisher.
- Databases with the former module installed are migrated automatically when the new
  module is installed: fields, views, reports and settings are kept, and the former
  module is removed from the module list. Custom modules that inherit its templates or
  reports must use the new prefix `l10n_ro_picking_report.`.

## 20.0.1.3.10 (2026-10-05)

- The sale price of a reception is frozen on the move before the stock entries are created, not
  after, so the store entry of `l10n_ro_stock_account_store` (markup 378, uneligible VAT 4428)
  uses the same price as the NIR. The price is taken from the store pricelist of the location,
  else from the product variant price (`lst_price`, which includes the variant extra) instead of
  the template price. A backorder no longer inherits the frozen price of the first reception.
- The NIR and the transfer note use the same price source for moves without a frozen price.

## 20.0.1.3.9 (2026-10-05)

- A location marked as *Store* (`Romania - Merchandise type`, from
  `l10n_ro_stock_account_store`) is again a store location: the reception prints the
  NIR at sale price and the reports show the sale price columns, as in 18.0.

## 20.0.1.3.8 (2026-10-01)

- A contact of a company (with a parent) is accepted as delegate whatever
  `is_company` says (Odoo 20 computes `is_company` from the CUI).

## 20.0.1.3.7 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.1.3.6 (2026-09-22)

- **Avizul: aceeași eroare de unitate ca NIR-ul, acum închisă.** Fixul din 19.0.1.3.4
  acoperise doar rapoartele de recepție și de transfer; `report_delivery_price`
  rămăsese cu prețul și cantitatea în unități diferite. Pe ramura cu comandă de
  vânzare prețul venea per unitatea liniei de comandă, iar cantitatea din
  `move.product_qty`, în unitatea de referință; pe ramura fără comandă, prețul din
  lista de prețuri venea deja per unitatea documentului, dar `product.list_price`
  (folosit ca rezervă) e per unitatea de referință, iar cantitatea tot de acolo.
  O livrare de 3 cutii a 13 kg la 260 lei cutia ieșea cu 10.140 lei în loc de 780.
  Acum toate coloanele avizului se exprimă în unitatea de pe document, iar celula
  de cantitate tipărește cantitatea mișcată, nu pe cea convertită.

## 19.0.1.3.5 (2026-09-22)

- **Crash: recepția într-o locație cu listă de prețuri.** `_get_product_price` era
  apelat cu al treilea argument pozițional din API-ul vechi (partenerul), pe care
  Odoo 19 nu îl mai acceptă. Orice recepție a cărei locație de destinație avea
  `store_pricelist_id` completat cădea cu `TypeError: _compute_price_rule() takes 3
  positional arguments but 4 were given` — atât la **validarea transferului**
  (`_action_done`, unde se îngheață prețul de vânzare), cât și la randarea NIR-ului
  și a notei de transfer. Locațiile fără listă de prețuri nu erau afectate, de aceea
  problema nu s-a văzut până la prima configurare de gestiune la preț de vânzare.

## 19.0.1.3.4 (2026-09-22)

- **NIR: cantitatea și prețul de vânzare rămâneau în unitatea de referință.**
  Continuarea fixului din 19.0.1.3.3, care adusese doar prețul de achiziție pe
  unitatea documentului. Mai rămâneau trei locuri în aceeași familie de erori:
  coloana „Cantitate" tipărea `move.product_qty` (cantitatea convertită în unitatea
  de referință) etichetată cu unitatea documentului — recepția de 10 cutii a 13 kg
  se citea „130 Cutie × 37,70 = 377,00", cu valoarea corectă lângă o cantitate care
  nu se potrivea cu ea; coloana „Preț vânzare" rămânea per kg lângă un preț de
  achiziție per cutie; iar recepțiile **fără comandă de achiziție** (inclusiv nota
  de transfer) înmulțeau un preț per unitate de document cu `move.product_qty`.
  Acum toate coloanele se exprimă în unitatea de pe document. Ca și înainte, cazul
  apare doar cu `stock.propagate_uom = 1`.
  Rapoartele de livrare (`report_delivery_price`) au aceeași problemă la calculul
  din comanda de vânzare — se tratează separat.

## 19.0.1.3.3 (2026-09-22)

- **NIR: sumă greșită când unitatea de pe document diferă de cea de referință.**
  Prețul de pe mișcarea de stoc (`move.price_unit`) este exprimat în unitatea de
  referință a produsului, iar cantitatea în unitatea de pe document. Raportul le
  înmulțea ca atare, deci coloana „Valoare" ieșea mai mică cu exact factorul
  unității, în timp ce coloana „Preț unitar" — convertită separat, la final —
  arăta corect. O recepție de 1.344 de cutii a 13 kg, la 2,90 lei/kg, afișa
  3.897,60 lei în loc de 50.668,80. Conversia se face acum înaintea calculului
  taxelor, iar cantitatea de rezervă folosește unitatea documentului.
  Cazul apare doar cu `stock.propagate_uom = 1`; în configurația implicită Odoo
  convertește mișcarea în unitatea de referință, deci preț și cantitate ajung
  amândouă în aceeași unitate și eroarea nu se vede.

## 19.0.1.3.2 (2026-08-15)

- Imp: `stock.picking.delegate_id` is now indexed. The same field is declared in `deltatech_cmr_document`, so the attribute is set in both modules — the last one loaded decides.
  Context: `res_partner` is referenced by ~158 foreign-key columns; on a production database 77 of them had no index, so a single partner deletion triggered sequential scans over 3.180 MB of tables. Deleting 5.350 merged partner records took over 8 minutes without indexes and 190 seconds with them, foreign keys left ENABLED.

## 19.0.1.3.1

- **Fix:** internal transfer report no longer crashes with
  `ZeroDivisionError` when a move has only the done quantity filled in
  (`quantity`) and no demand (`product_uom_qty`), which leaves
  `product_qty` at 0. The unit price now falls back to `quantity` and the
  division is skipped entirely when both quantities are 0. The previous
  `or 1` fallback applied to the division result, not the denominator, so
  it never protected against this case.

## 19.0.1.2.10

- **Fix:** reception report no longer crashes on Odoo 19. `stock.picking` lost
  the `group_id` field (the procurement group mechanism was replaced by
  `stock.reference` / `reference_ids`), which raised
  `AttributeError: 'stock.picking' object has no attribute 'group_id'` when
  printing reception NIRs. The shared `report_reception_text` template now
  branches on field existence so it renders correctly for both `stock.picking`
  (`reference_ids`) and the `stock.picking.cumulative` report model (`group_id`).
