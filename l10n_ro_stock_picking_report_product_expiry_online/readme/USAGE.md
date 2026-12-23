1. Importă întâi `l10n_ro_picking_report_online` (și dependențele lui), apoi acest modul, din
   *Aplicații > Importați Modulul*.
2. *Inventar > Configurare > Setări*, grupul *Trasabilitate*: bifează *Loturi și numere de serie*,
   *Data expirării*, *Afișați loturile și numerele de serie pe avizele de livrare.* și *Afișează
   datele de expirare pe avizele de livrare*, apoi *Salvează*. Data apare lângă lot, deci ambele
   opțiuni de afișare pe aviz trebuie bifate.

   ![Grupul Trasabilitate din setările Inventarului, cu loturile, datele de expirare și afișarea lor pe aviz bifate](static/description/01_setari_trasabilitate.png)

3. Pe produs, în tab-ul *Informații generale*, bifează *Urmărește stocul* și alege *Prin loturi*;
   în tab-ul *Inventar*, bifează *Data expirării*.

   ![Produsul urmărit prin loturi](static/description/02_produs_loturi.png)

   ![Bifa Data expirării pe produs și termenul de 90 de zile după primire](static/description/03_produs_expirare.png)

4. Completează data în câmpul *Expirare* al fiecărui lot (Odoo o propune la recepție din termenul
   produsului).

   ![Lotul L2027-03, cu 14 unități în stoc și data de expirare 15 mar. 2027](static/description/04_lot_data_expirare.png)

5. Validează livrarea, apoi rotița ⚙ > *Tipăriți* > *Aviz* (nu butonul *Tipăriți* din antet, care
   scoate documentul standard).

   ![Meniul de tipărire al livrării, cu raportul Aviz](static/description/05_livrare_tiparire.png)

6. Pe aviz, coloana *Data expirării* arată, lângă fiecare lot, data lui de expirare. Coloana apare
   doar când cel puțin un lot al livrării are dată de expirare și doar pe raportul *Aviz*, nu și
   pe *Aviz cu preț*.

   ![Avizul cu două loturi de iaurt și datele lor de expirare, 15.03.2027 și 10.04.2027](static/description/06_aviz_data_expirare.png)
