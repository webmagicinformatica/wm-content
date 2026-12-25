# Lab: Extract clean JSON from invoices with a schema

## Goal

You will turn three messy invoice texts into clean, structured data. You describe the shape you want with a Pydantic model, ask Gemini to answer in exactly that shape, check the numbers with your own code, and save the results to a CSV file you can open in a spreadsheet.

## Where and cost

- **Where:** your `ai-beginners` notebook in Google Colab.
- **Time:** about 15 minutes.
- **Cost:** nothing. Three requests on the Gemini API free tier, which has rate limits. If you see `429` or `RESOURCE_EXHAUSTED`, wait a minute and run the cell again.
- **Privacy:** the invoices below are made up. Never send real invoices on the free tier: Google may use free-tier prompts to improve its products.

## Before you start

Continue in your `ai-beginners` notebook from the previous lab. If Colab has restarted, run the install cell and the setup cell (the one that creates `client` and `MODEL`) again first.

## 1. Describe an invoice with a Pydantic model

**Pydantic** is a Python package (already installed in Colab) that lets you describe data as a class: each field has a name and a type. Gemini can use the same class as a **response schema**, the exact JSON shape its answer must follow.

Add a code cell and run it:

```python
from pydantic import BaseModel, Field

class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    amount: float = Field(description="The line amount exactly as written on the invoice")

class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    invoice_date: str = Field(description="Date in YYYY-MM-DD format")
    currency: str = Field(description="Three-letter currency code, for example INR, EUR or USD")
    total: float = Field(description="The total exactly as written on the invoice")
    line_items: list[LineItem]

print(list(Invoice.model_fields))
```

You should see `['vendor', 'invoice_number', 'invoice_date', 'currency', 'total', 'line_items']`.

## 2. Add the sample invoices

These are three made-up invoices sent to Northwind Leaf. They are written in different styles on purpose, like real invoices. Add a cell and run it:

```python
INVOICES = [
"""GREEN VALLEY PACKAGING
Invoice no: INV-2041        Date: 3 December 2026
Bill to: Northwind Leaf, accounts@example.com

Item                      Qty    Rate (INR)    Amount (INR)
Tea pouches, 100 g        500       12.00        6,000.00
Gift boxes                200       45.00        9,000.00
Delivery                    1      750.00          750.00

TOTAL (INR)                                     15,750.00
""",
"""Hillside Tea Estates - invoice HT-0098, issued 8 Dec 2026.
To Northwind Leaf. We supplied 40 kg of black tea leaves at EUR 18.50 per kg
(EUR 740.00) and 25 kg of green tea leaves at EUR 22.00 per kg (EUR 550.00).
Amount payable: EUR 1,290.00. Thank you for your business.
""",
"""Bright Print Studio | billing@example.com
INVOICE # BPS/77   |   Date: 12/15/2026
Client: Northwind Leaf
- Label printing: 1,000 labels x USD 0.30 = USD 300.00
- Logo redesign: 1 x USD 450.00 = USD 450.00
Total due: USD 850.00
""",
]
print(len(INVOICES), "invoices loaded")
```

You should see `3 invoices loaded`. Look at the third invoice: its lines add up to 750.00, but the total says 850.00. Your check will catch that.

## 3. Extract each invoice into an Invoice object

The system instruction tells the model to copy numbers as written. If it quietly "fixed" a wrong total, your check could never find the mistake.

```python
EXTRACT_RULES = (
    "Extract the invoice into the given schema. "
    "Copy every number exactly as written on the invoice; never correct or recalculate a total. "
    "Write the date as YYYY-MM-DD and the currency as a three-letter code."
)

invoices = []
for text in INVOICES:
    response = client.models.generate_content(
        model=MODEL,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=EXTRACT_RULES,
            temperature=0,
            response_mime_type="application/json",
            response_schema=Invoice,
        ),
    )
    invoice = response.parsed or Invoice.model_validate_json(response.text)
    invoices.append(invoice)
    print(invoice.model_dump_json(indent=2))
```

What happens:

- `response_mime_type="application/json"` asks for JSON instead of prose.
- `response_schema=Invoice` makes the JSON follow your class.
- `response.parsed` is already an `Invoice` object, so you can write `invoice.total` instead of digging through text. The `or` part is a fallback that builds the object from the raw JSON text if `parsed` is empty.

You should see three blocks of JSON. Check that `INV-2041` has the date `2026-12-03` and currency `INR`, and that `BPS/77` has the date `2026-12-15`, even though the invoices wrote their dates in different styles.

## 4. Check that the line items add up

Never trust extracted numbers blindly. This cell adds up the line items and compares them with the total:

```python
def check_invoice(inv: Invoice) -> str:
    items_total = round(sum(item.amount for item in inv.line_items), 2)
    if abs(items_total - inv.total) > 0.01:
        return f"FLAG: line items add up to {items_total:,.2f}, but the total says {inv.total:,.2f}"
    return "OK"

for inv in invoices:
    print(f"{inv.invoice_number:10} {inv.currency} {inv.total:>10,.2f}  {check_invoice(inv)}")
```

You should see:

```text
INV-2041   INR  15,750.00  OK
HT-0098    EUR   1,290.00  OK
BPS/77     USD     850.00  FLAG: line items add up to 750.00, but the total says 850.00
```

If `BPS/77` shows `OK` with a total of 750.00, the model corrected the total despite the rule. Run the extraction cell again; that is also a good reminder of why you check model output with your own code.

## 5. Save the results to a CSV file and open it

```python
import csv

with open("invoices.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["vendor", "invoice_number", "invoice_date", "currency",
                     "total", "line_items_total", "line_item_count", "check"])
    for inv in invoices:
        writer.writerow([
            inv.vendor, inv.invoice_number, inv.invoice_date, inv.currency,
            inv.total, round(sum(i.amount for i in inv.line_items), 2),
            len(inv.line_items), check_invoice(inv),
        ])

import pandas as pd
display(pd.read_csv("invoices.csv"))
```

You should see a table with three rows, one per invoice, and the flag in the `check` column of the `BPS/77` row.

To open the file itself:

1. Click the **folder icon** (Files) in Colab's left sidebar.
2. Double-click `invoices.csv` to view it, or click the three dots next to it and select **Download** to open it in a spreadsheet app.

Files in this panel are deleted when the Colab session ends. Download the CSV if you want to keep it.

## Check your work

- All three invoices print as `Invoice` objects with vendor, number, date, currency, total and line items.
- The `BPS/77` invoice is flagged because its line items (750.00) don't match its total (850.00).
- `invoices.csv` holds exactly one row per invoice.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. The CSV file disappears by itself when the Colab session ends.
