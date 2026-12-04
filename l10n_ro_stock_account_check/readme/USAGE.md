### Run the check

Go to **Inventory → Reporting → Stock accounting check**.

* **Filters**: **Account** (371000 by default; leave it empty for every class 3 account),
  **Product**, **Limit** and **All Products**.
* **Date**: with **Interval** ticked, only the moves and journal items of the period are compared.
* **Options**: **Line Details** keeps the moves and journal items behind each line; **Journal** and
  **Picking Type** are used by the correction buttons.
* **Checks**: **Check Purchase**, **Check Sale** and **Check Stock Move** (see below).

Click **Show**.

![The Stock accounting check dialog: Filters, Date, Options and Checks groups, with Account 371000, Check Purchase ticked and the Show button highlighted](static/description/en/01_parametri_raport.png)

### Read the differences

Each line is a product on a stock account where the two figures differ by more than 0.10:
**Valuation Amount** comes from the done stock moves, **Amount AML** from the posted journal items
of the account. **Amount** is the quantity on hand at the current cost, for reference.

![The Stock Sheet Report list with two products whose Amount AML and Valuation Amount differ](static/description/en/02_diferente.png)

Tick **All Products** to see the matching products as well. The period filter is not applied then.

![The Stock Sheet Report list with all products, the matching ones shown in green](static/description/en/03_toate_produsele.png)

### Drill down

Click the info button at the end of a line: the report is computed again for that product, with two
new buttons that open the journal items and the stock moves behind each figure.

![The detailed line of one product, with the buttons next to Amount AML and Valuation Amount highlighted](static/description/en/04_detalii_produs.png)

![The journal items of the product on account 371000: the vendor bill and a manual entry with no stock move behind it](static/description/en/05_note_contabile.png)

### Receptions without a bill

With **Check Purchase** ticked, every purchase order of the listed products that is received but
not billed gets a **Missing bill** activity. On an order with a single bill, the date of the
receptions not on notice is moved to the bill date. **Check Sale** does the same for deliveries
without an invoice (**Missing invoice**), and **Check Stock Move** flags journal entries dated
differently from their stock move (**Wrong date**).

A reception without a bill is fixed by recording the bill, not by an adjustment entry.

![A purchase order received and not billed, with the Missing bill activity and the Upload Bill button highlighted](static/description/en/06_activitate_factura_lipsa.png)

### Correct a difference

Once the cause is known, select the lines and use a button of the list header:

* **Fix AML** posts an adjustment entry, dated at the end of the period, between the stock account
  and the expense account of the product;
* **Fix Valuation** books an inventory adjustment that brings the stock valuation to **Amount**;
* **Fix Cost Price** sets the cost to the last purchase price (not for FIFO products);
* **Move Valuation on Product Account** moves the valuation onto the account set on the product or
  its category.

Use **Fix AML** and **Fix Valuation** only for genuine inventory differences or posting errors of the
current year.

![The list with one line selected and the Fix AML button highlighted](static/description/en/07_fix_aml.png)

![The Stock Accounting Adjustment entry: 371000 debited and 607000 credited with the difference](static/description/en/08_nota_ajustare.png)

### Rebuild the entry of a transfer

In developer mode, open a transfer or a stock move and choose **Correction Valuation** from the
gear menu: its journal entry is deleted and generated again from the moves.

![A receipt in developer mode with the gear menu open and Correction Valuation highlighted](static/description/en/09_corectie_evaluare.png)
