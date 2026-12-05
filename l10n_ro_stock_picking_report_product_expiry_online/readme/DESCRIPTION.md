Data expirării loturilor pe avizul de însoțire românesc, și pe **Odoo Online**: modulul nu are cod
Python și se importă ca arhivă zip (*Aplicații > Importați Modulul*), peste avizul din
`l10n_ro_picking_report_online`.

- **Coloana „Data expirării”** apare pe aviz lângă lot sau număr de serie, doar când cel puțin un
  lot al livrării are dată de expirare.
- **Respectă setările standard** de afișare a loturilor și a datelor de expirare pe aviz (modulele
  `stock` și `product_expiry`): fără ele, coloana nu apare.
- **Nu se instalează împreună** cu varianta clasică `l10n_ro_stock_picking_report_product_expiry`.
