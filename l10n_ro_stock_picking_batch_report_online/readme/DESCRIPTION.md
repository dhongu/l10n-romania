Avizul de însoțire a mărfii pentru un **lot de transferuri**, și pe **Odoo Online**: modulul nu are
cod Python și se importă ca arhivă zip (*Aplicații → Importați Modulul*), peste documentele din
`l10n_ro_picking_report_online`.

- **Un singur aviz pentru tot lotul**: rotița ⚙ a lotului de transferuri → *Tipăriți* → *Aviz*.
- **Produsele cumulate**: un produs care apare în mai multe livrări ale lotului apare o dată, cu
  cantitatea totală; valoarea se calculează în unitatea de măsură a liniei de comandă.
- **Antetul românesc**: firma și depozitul cu adresa, CIF și NRC, destinatarul primei livrări, apoi
  semnăturile, delegatul și mijlocul de transport ale avizului din `l10n_ro_picking_report_online`.
- **Nu se folosește împreună** cu varianta clasică `l10n_ro_stock_picking_batch_report`:
  dezinstalați-o înainte de import.
