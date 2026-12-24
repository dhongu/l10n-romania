## 20.0.1.0.1 (2026-12-24)

- Migrare la 20.0: loturile de transferuri fac parte din aplicația **Inventar** (`stock`), deci
  dependența de `stock_picking_batch` a dispărut.

## 19.0.1.0.1 (2026-12-23)

- Fișa consultant, cu capturile și GIF-ul demo generate din `tests/test_screenshots.py`; pașii din
  `USAGE.md` și `DESCRIPTION.md` aliniați cu meniurile reale (rotița ⚙ → *Tipăriți* → *Aviz*).

## 19.0.1.0.0 (2026-12-05)

- Prima versiune: varianta pentru Odoo Online a lui `l10n_ro_stock_picking_batch_report`, peste
  avizul din `l10n_ro_picking_report_online`, cu aceleași teste pentru cumularea pe produs și
  valoarea în unitatea liniei de comandă.
