1. Go to **Invoicing > Configuration > Journals** and open the Banca Transilvania bank journal.
   On the **Journal Entries** tab, set **Bank Account Number** to the company's BT IBAN; the
   **Bank** must have the BIC `BTRLRO22`, and **Bank Feeds** must be **Import (OCA)**, with
   `mt940_ro_bt` among the formats.

   ![BT bank journal: Bank Account Number, Bank with the BTRLRO22 BIC and Bank Feeds set to Import (OCA), all highlighted](static/description/en/01_jurnal_banca_bt.png)

2. Check the bank: its **Bank Identifier Code** must be exactly `BTRLRO22`. With any other BIC,
   the file is not read as a BT statement.

   ![Banca Transilvania bank form with the Bank Identifier Code BTRLRO22 highlighted](static/description/en/02_banca_bic_bt.png)

3. Go to **Invoicing > Dashboard** and click **Import (OCA)** on the BT journal card. Start the
   import from the journal card: from the generic import menu, without a journal, the BT file
   is rejected as an unsupported format.

   ![Invoicing dashboard with the Import (OCA) button highlighted on the Banca Transilvania RON card](static/description/en/03_tablou_bord_import.png)

4. Upload the MT940 file downloaded from BT and click **Import and View**.

   ![Import Bank Statement File dialog with the MT940 file uploaded and the Import and View button highlighted](static/description/en/04_asistent_incarcare_fisier.png)

5. The **Bank Statements** list opens on the new statement. Check that the **Starting Balance**
   and **Ending Balance** match the bank statement; a row shown in red means the lines do not
   add up to the ending balance.

   ![Bank Statements list with the imported BT statement, starting balance 38,634.33 lei and ending balance 70,800.97 lei highlighted](static/description/en/05_extras_importat.png)

6. Click **Transactions** on the journal card to see the lines (**Bank Matching**, Enterprise).
   Each line keeps the full tag 86 text as its label. When tag 86 carries a `C.I.F.` that
   belongs to a company partner in the database, the line is already linked to that partner.
   Reconcile the lines as usual.

   ![Bank Matching list of the BT journal; the incoming payment with C.I.F. 20744552 is linked to the partner MAROCO AMBIENT SRL](static/description/en/06_tranzactii_partener_cif.png)

Re-importing the same file is refused: every line keeps the bank's own reference from tag 61
as its unique import ID.
