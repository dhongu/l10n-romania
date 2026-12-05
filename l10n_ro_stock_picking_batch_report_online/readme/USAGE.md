1. Importați întâi `l10n_ro_picking_report_online` (și modulele de sub el), apoi arhiva acestui
   modul, din *Aplicații → Importați Modulul* (cu modul dezvoltator activ). Aplicația standard
   *Transferuri în lot* se instalează automat la import.
2. *Inventar → Configurare → Setări*: bifați *Unități de măsură*, ca avizul să tipărească U/M
   lângă cantitate.
3. Grupați livrările către același client într-un lot (*Inventar → Operații → Locuri de muncă →
   Transferuri în lot*). Completați *Delegat* și *Mijloc transport* pe livrări, în fila
   *Informații suplimentare*.

   ![Lotul în desfășurare, tab-ul Operații: Laptop 15 inch pe două rânduri, din livrările DC/OUT/00002 și DC/OUT/00001, plus Monitor 27 inch](static/description/01_lot_livrari.png)

4. Pe lot, rotița ⚙ de lângă nume → *Tipăriți* → *Aviz*. Butonul *Tipăriți* din antet scoate
   fișa de operații, nu avizul.

   ![Meniul rotiței lotului deschis pe Tipăriți, cu rapoartele Transfer în lot și Aviz](static/description/02_tiparire_aviz.png)

5. Avizul cumulează produsele livrărilor, cu prețul și valoarea din comenzi, totalul, delegatul
   și mijlocul de transport de pe prima livrare.

   ![Avizul lotului: destinatarul cu CIF, Laptop 15 inch 15 bucăți la 3.500,00 lei, Monitor 27 inch 4 bucăți la 1.200,00 lei, total 57.300,00 lei, delegatul și mijlocul de transport](static/description/03_aviz_lot.png)
