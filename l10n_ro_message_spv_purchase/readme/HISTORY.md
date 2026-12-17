## 20.0.0.1.0 (2026-12-17)

**Added**

- Button *Order* on the form of the SPV message and on each row of the list, plus the column
  *Purchase Orders* (hidden by default). It opens the order linked to the message or, when there is
  none, the order of the invoice lines.

**Changed**

- *Find Order* and *Create Order* on a message already linked to an order open that order, without
  importing the XML again, instead of showing an error (#9055).

**Fixed**

- The list shown when several orders match the reference failed to open in Odoo 20.

## 20.0.0.0.14 (2026-12-03)

**Changed**

- *Find Order* on an SPV message matches a purchase order number written by the supplier with digits
  only (BT-13, e.g. `1857`) with the order of the same supplier whose name ends with the same number
  (`P01857`), not only an identical reference. An order whose number only ends with the same digits
  (`P11857`) is not taken.

## 20.0.0.0.13 (2026-11-22)

**Changed**

- *Find Order* on an SPV message now says when the reference belongs to a
  purchase order that is already fully invoiced, naming the order and its
  bills, instead of reporting that no order was found. Such an order is
  still not linked again (#9290).
- Consultant sheet added (`readme/FISA_CONSULTANT.md`, with screenshots),
  and the module description rewritten from the code: the real button
  names, the fully invoiced orders left out of *Find Order*, the guard
  against a second click and the duplicate warnings.

## 20.0.0.0.12 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 20.0.0.0.11 (2026-10-22)

- Listed on Odoo Apps as *SPV Messages to Purchase Orders* (was *Purchase Message SPV*). The technical name `l10n_ro_message_spv_purchase` does not change.

## 20.0.0.0.10 (2026-10-20)

- Changed: "Find Purchase Order" and "Create Purchase Order" no longer run the
  UBL import unattended when they attach the SPV XML to the order. When
  *Purchase UBL* (`deltatech_purchase_ubl`) is installed, they open its import
  wizard in preview instead, so the user decides for each invoice line: use a
  product, create a new product or ignore the line. Before, the lines that
  could not be matched were silently left out of the order. When every line
  is matched by vendor code or barcode and the order total matches the invoice,
  the invoice is imported without the wizard and only a notification is shown.
  The vendor bill option is off when the SPV bill already exists. Requires
  `deltatech_purchase_ubl` >= 20.0.1.4.14.
- Port of 19.0.0.0.10 (dhongu/l10n-romania#651). Adapted to 20.0: the XML is
  passed to the import wizard from `ir.attachment.raw` (`datas` no longer
  exists).

## 20.0.0.0.9 (2026-10-09)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`, with the Odoo 20 badge.

## 20.0.0.0.8 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.0.0.7 (2026-08-24)

- Fix (regression from the fix in 19.0.0.0.4/0.0.5): once
  `_post_spv_xml_on_purchase` started reliably attaching the SPV XML on a
  purchase order created before the vendor bill exists, the headless UBL
  import in `deltatech_purchase_ubl` started running for that scenario too —
  and its product matching silently creates a new product when the invoice
  line has no supplier code and the name doesn't match an existing product
  exactly. `_post_spv_xml_on_purchase` now attaches the XML with
  `purchase_ubl_no_new_products` in context, so the automated import leaves
  an unmatched line (visible in the wizard's log) instead of creating a
  duplicate product. Requires `deltatech_purchase_ubl` >= 19.0.1.2.5.

## 19.0.0.0.6 (2026-08-20)

- Fix: `_purchase_search_domain_from_ref` matched purchase orders by reference
  alone, so a generic/reused vendor reference (6 SPV
  bills over 6 months all reusing the reference "ZILNIC") kept linking new
  bills to the same, already fully-invoiced order. The domain now excludes
  orders with `invoice_status == 'invoiced'`, so a reused reference on an
  order that still has open invoicing keeps matching (partial invoicing is
  unaffected), but once an order is fully invoiced a new bill with the same
  reference falls through to creating a new order instead of piling onto a
  closed one.

## 19.0.0.0.5 (2026-08-19)

- Add an integration test using a real (anonymized) SPV
  invoice XML, wrapped in a ZIP as downloaded from ANAF: verifies the
  purchase order created before the bill ends up with its lines imported by
  `deltatech_purchase_ubl`, and cross-checks the imported total against the
  order total using the same `_get_order_total_check` control key that
  `deltatech_purchase_ubl` already runs (confirmed manually on a customer
  production order: order total 2749.37 RON
  matched the XML `PayableAmount` exactly).

## 19.0.0.0.4 (2026-08-19)

- Fix: purchase orders created from an SPV message before the vendor bill
  existed (`action_create_purchase`/`action_find_purchase`) ended up with no
  order lines, because the XML attachment used to trigger the automatic UBL
  import (`deltatech_purchase_ubl`) is derived from the bill's attachments
  (`attachment_xml_id`, which needs `invoice_id`) and was always empty in this
  case. `_clone_xml_attachment_for_purchase` now falls back to extracting the
  XML directly from the raw ANAF ZIP (`_get_xml_bytes`) when no bill exists
  yet, so the purchase order lines get imported as expected.

## 19.0.0.0.3 (2026-07-24)

- Hide/block the "Find Purchase Order" and "Create Purchase Order" buttons for
  SPV messages that are not purchase invoices/receipts (`message_type` in
  `in_invoice`/`in_receipt`), so they no longer show up on sales invoice/receipt
  SPV messages.

## 19.0.0.0.2 (2026-07-23)

- Block reprocessing of an SPV message already linked to a purchase order:
  a second click on "Find Purchase Order"/"Create Purchase Order" used to
  re-attach the XML and trigger the automatic import from
  `deltatech_purchase_ubl`, which could create duplicate products, lines,
  receipts and vendor bills. Now raises a `UserError` instead
  of reprocessing the document.

## 19.0.0.0.1

- Initial version: link SPV messages to purchase orders by order reference,
  find/create purchase orders from SPV messages, attach the SPV XML copy on
  the purchase order chatter.
