Split view for the SPV messages: the invoices received through SPV on the left, as cards, and the
details of the selected one on the right, without leaving the list.

- **Cards and list** — the menu *Messages SPV* opens, filtered on the received invoices, a kanban of cards (supplier, amount, number,
  date, status, days to the due date; a message whose archive is not downloaded yet shows its id,
  type and date) and the usual list. A click selects the
  message and shows it in the panel.
- **The panel** — the supplier, the VAT number read from the XML, the dates, the amounts, the review
  state and the buttons *Create Invoice*, *Accept*, *Reject*, *Invoice*, *XML*, *PDF* and *ZIP*. With
  *l10n_ro_message_spv_purchase* installed, the button *Order* opens the purchase order.
- **The document** — the invoice as written in the XML, shown as a sheet of paper under the data of
  the message: three boxes on a row (the other party, the invoice data and our own company), the lines (code,
  description, unit, quantity, price, VAT rate and amount) and the totals. The panel and the full
  form of the message show the same document, with no tabs. Nothing is stored: the XML is read from
  the ZIP when the message is opened.
- **Installed on request** — it is a bridge between *l10n_ro_message_spv* and *deltatech_web_side_panel*.
  The menu of the SPV messages opens the split view; uninstalling the module puts it back.
