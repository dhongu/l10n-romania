1. Create one bank journal per Revolut currency wallet in **Invoicing > Configuration >
   Journals**, all with the **same** Revolut IBAN as **Bank Account Number**. The journal
   without a **Currency** receives the wallet in the company currency; **Bank Feeds** must be
   **Import (OCA)**, with `mt940_ro_revolut` among the formats.

   ![Revolut RON journal: Bank Account Number, BIC/SWIFT REVOLT21 and Bank Feeds set to Import (OCA), all highlighted](static/description/en/01_jurnal_revolut_ron.png)

2. For a foreign-currency wallet, set the **Currency** on its journal (here EUR), keeping the
   same IBAN.

   ![Revolut EUR journal with the same IBAN and the Currency EUR highlighted](static/description/en/02_jurnal_revolut_eur.png)

3. Check the bank account: its **BIC/SWIFT** must start with `REVO` (for example
   `REVOLT21`). Otherwise the file is not read as a Revolut export.

   ![Company bank account form with the account number and the BIC/SWIFT REVOLT21 highlighted](static/description/en/03_banca_bic_revolut.png)

4. Go to **Invoicing > Dashboard** and click **Import (OCA)** on the card of any Revolut journal.
   Start the import from a Revolut journal card, not from the generic import menu.

   ![Invoicing dashboard with the Revolut EUR and Revolut RON cards; Import (OCA) is highlighted on Revolut RON](static/description/en/04_tablou_bord_import.png)

5. Upload the MT940 export from Revolut Business, once, with all its wallets, and click
   **Import and View**.

   ![Import Bank Statement File dialog with the Revolut export uploaded and the Import and View button highlighted](static/description/en/05_asistent_incarcare_fisier.png)

6. The **Bank Statements** list shows one statement per wallet that has transactions and a
   matching journal (here Revolut EUR and Revolut RON). Wallets without a journal of their
   currency are skipped without a message, so make sure every wallet you use has its journal.

   ![Bank Statements list with one statement in Revolut EUR and one in Revolut RON, journal column highlighted](static/description/en/06_extrase_ron_eur.png)

7. Click **Transactions** on a Revolut journal card to see its lines (**Bank Matching**,
   Enterprise). The label comes from the `^20`/`^21` subfields of tag 86; the counterparty name
   and IBAN (`^32`, `^38`) are kept on the line for reconciliation.

   ![Bank Matching list of the Revolut RON journal; the transfer CATRE TEST BUYER SPOLKA JAWNA . FE/2026/6/000008 of -1,529.20 lei is highlighted](static/description/en/07_tranzactii_revolut_ron.png)

Known limitation: two identical transactions on the same day (same date, amount and
description, such as two equal card payments at the same merchant) stop the import with a
duplicate unique import ID error.
