1. Go to **Invoicing > Configuration > Journals** and open the CEC Bank bank journal. On the
   **Journal Entries** tab, set **Bank Account Number** to the company's CEC IBAN; its
   **BIC/SWIFT** must be `CECEROBU`, and **Bank Feeds** must be **Import (OCA)**, with
   `mt940_ro_cec` among the formats.

   ![CEC bank journal: Bank Account Number, BIC/SWIFT CECEROBU and Bank Feeds set to Import (OCA), all highlighted](static/description/en/01_jurnal_banca_cec.png)

2. Check the bank account: its **BIC/SWIFT** must be exactly `CECEROBU`. With any other BIC,
   the file is not read as a CEC statement.

   ![Company bank account form with the account number and the BIC/SWIFT CECEROBU highlighted](static/description/en/02_banca_bic_cec.png)

3. Go to **Invoicing > Dashboard** and click **Import (OCA)** on the CEC journal card. Start the
   import from the journal card: from the generic import menu, without a journal, the CEC file
   is rejected as an unsupported format.

   ![Invoicing dashboard with the Import (OCA) button highlighted on the CEC Bank RON card](static/description/en/03_tablou_bord_import.png)

4. Upload the MT940 file downloaded from CEC and click **Import and View**.

   ![Import Bank Statement File dialog with the MT940 file uploaded and the Import and View button highlighted](static/description/en/04_asistent_incarcare_fisier.png)

5. The **Bank Statements** list opens on the new statement. Check that the **Starting Balance**
   and **Ending Balance** match the bank statement. A row shown in red means the starting
   balance plus the lines does not give the ending balance, as in the sample file shipped with
   the module; compare with the bank's PDF statement before reconciling.

   ![Bank Statements list with the imported CEC statement shown in red, starting balance 1,000.00 lei and ending balance 0.00 lei highlighted](static/description/en/05_extras_importat.png)

6. Click **Transactions** on the journal card to see the lines (**Bank Matching**, Enterprise).
   Each line keeps the full tag 86 text as its label and the tag 61 reference. When tag 86 uses
   the structured wording *Platitor NAME,Iban Platitor IBAN,...,CUI/CNP Platitor CODE* (or
   *Beneficiar ...* on payments), the counterparty name and IBAN are filled in and the line is
   linked to the company partner whose VAT number is written exactly the same. Reconcile the
   lines as usual.

   ![Bank Matching list of the CEC journal with the four imported lines; the 1,000.00 lei incoming payment is highlighted](static/description/en/06_tranzactii_importate.png)

Re-importing the same file is refused: lines already imported are recognised and skipped.
