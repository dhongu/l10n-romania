1. Open *Invoicing > Accounting > SPV > Messages SPV* (with the Accounting app installed, the first
   level is called *Accounting*). The menu opens filtered on the received invoices (*In Invoices*);
   remove the filter to see the issued invoices and the other messages too. The received invoices
   appear as a column of cards: supplier, total,
   number, date, status and the days left to the due date. A message whose archive is not downloaded
   yet is a draft: its card shows the id, the type and the date of the message.

   ![The SPV messages as a column of cards](static/description/en/01_meniu_vedere_impartita.png)

2. Click a card: the message opens in the panel on the right and the card is highlighted. The panel
   shows the partner, the VAT number read from the XML and the total, with the state of the message as a status bar next to the buttons, and the document:
   the invoice as written in the XML, on a sheet of paper with three boxes (the other party, the
   invoice data and our own company), the lines (code, description, unit, quantity, unit price, VAT rate and amount) and
   the totals. Use the
   arrows of the panel to move to the previous or the next message.

   ![The side panel with the document](static/description/en/02_panou_document.png)

   Scroll the document to the totals: *Total without VAT*, *VAT* and *Total* match the amounts
   of the panel.

   ![The totals of the document](static/description/en/04_document_totaluri.png)

3. Use the buttons of the panel: *Create Invoice*, *Accept* and *Reject* (when the review of the
   received invoices is on), or download the XML, the PDF or the ZIP. *Refresh* reads the message
   again after an action, the arrow-out button opens the full form and the cross closes the panel.

   ![The action buttons of the panel](static/description/en/05_actiuni_panou.png)

   *Invoice* opens the invoice linked to the message. *Order* opens its purchase order, when
   *l10n_ro_message_spv_purchase* is installed. Each button is shown only when the document exists.

   ![The buttons of the invoice and of the order](static/description/en/08_factura_si_comanda.png)

4. The *List* view keeps all the columns, the grouping and the sorting; the panel works there too.

   ![The list with the side panel](static/description/en/06_lista_cu_panou.png)

5. The arrow-out button of the panel opens the full form: it has the VAT ID read from the XML and
   the same document, with the lines. The fields are in three groups on a row (*Supplier*, *Invoice* and
   *Amounts*), the document is under them and the technical data of the message are at the bottom.

   ![The full form with the document](static/description/en/07_formular_complet.png)

On screens narrower than 1200 px (the extra-large breakpoint) the panel is off and a click opens the form of
the message.
