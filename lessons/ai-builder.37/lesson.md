# AI document extraction pipelines: document to validated JSON to database

Reading one invoice with a model is a demo. Reading five hundred a month, every month, without duplicates, without wrong totals reaching the accounts system, and with a clear list of the ones a person must check, is a pipeline. The model is one step in it. Most of the reliability comes from the steps around it.

## The pipeline

```
ingest -> classify -> extract with a schema -> validate -> store -> review exceptions
```

1. **Ingest**: collect files from an upload folder, an email inbox or a storage bucket; record each file's hash.
2. **Classify**: which kind of document is this? Invoice, delivery note, return form, something else. Each type has its own schema and rules.
3. **Extract**: turn the document into JSON that matches the type's schema.
4. **Validate**: check the JSON with code: schema, cross-field rules, lookups.
5. **Store**: write valid records to the database.
6. **Review exceptions**: send everything that failed or looks uncertain to a person.

## Choose the extractor per document

No single extractor is best for everything:

- **Digital PDFs** (made by software): extract the text with a PDF library, then ask a text model to fill the schema. Cheap and accurate.
- **Clean scanned forms**: **OCR** (optical character recognition) or layout tools that keep table structure, then a model or rules to map fields.
- **Messy scans and photos**: a **vision model** that reads the image directly.
- **High volume** of standard documents: a **cloud document service** with pre-built invoice and receipt models can be cheaper and faster to run. Check the provider's current pricing and supported document types.

Route each document to the right extractor in the classify step.

## Extract with a schema

Define the target as a schema, for example with Pydantic:

```python
from datetime import date
from pydantic import BaseModel

class LineItem(BaseModel):
    description: str
    quantity: float  # 2.5 kg or 1.5 m is a real quantity
    unit_price: float
    amount: float

class Invoice(BaseModel):
    supplier: str
    invoice_number: str
    invoice_date: date
    currency: str
    line_items: list[LineItem]
    total: float
```

The lab's version adds a few more constraints, such as `due_date` and quantities greater than zero, but the shape is the same.

Ask the model for JSON that matches it, and parse the reply with the schema. A reply that doesn't parse is an exception, not something to patch by hand.

## Validate with rules

Schema validation catches types and missing fields. Business rules catch the rest:

- **Cross-field rules**: each line's `quantity × unit_price` equals its `amount`, and the amounts add up to the `total` (within a small rounding tolerance); the due date is after the invoice date.
- **Ranges**: dates in a sensible range, no negative quantities.
- **Lookups against your own data**: the supplier exists in your supplier list; the purchase order number is real.

A record that fails any rule doesn't go into the main table.

## Confidence and review

Send to a **human review queue**:

- every record that fails validation;
- records where the extractor marked fields unreadable or uncertain;
- new suppliers or document types you haven't seen before.

The reviewer sees the document and the extracted fields side by side, corrects them, and approves. **Every correction becomes a test case**: the document and the corrected JSON are added to your labelled sample, so the next prompt or model change is measured against it.

## Idempotency

Pipelines get re-run: a crash halfway, a retry, the same file uploaded twice. Re-processing must **not create duplicates**. Store a **hash** of each file's bytes (for example SHA-256) with its record, and skip or update when the hash already exists. For extra safety, also enforce a unique key such as supplier plus invoice number in the database.

## Measure field-level accuracy

Label a sample of documents by hand: the correct value of every field. Run the pipeline and compare **field by field**:

| Field | Correct |
|---|---|
| supplier | 48 of 50 |
| invoice_number | 50 of 50 |
| invoice_date | 47 of 50 |
| total | 49 of 50 |

(Illustrative numbers.) Field-level accuracy shows exactly where to improve, which a single "documents correct" number hides. Track it per extractor and per document type.

## Try it

1. Write a Pydantic schema for one document type you handle.
2. Extract three sample documents into it with a model.
3. Write two cross-field rules and run them on the results.
4. Hash each file, store the records in SQLite with the hash as a unique key, and run the pipeline twice to confirm nothing is duplicated.
5. Delete the test database when you're done.

## Common mistakes

- Trusting the model's output without cross-field checks.
- One extractor for every kind of document.
- No review queue, so failed records are silently dropped or silently stored.
- No file hash, so retries create duplicates.
- Measuring only whole-document accuracy.

## Key terms

- **Extraction pipeline**: the steps that turn documents into validated records.
- **Cross-field rule**: a check that compares fields, such as line items adding up to the total.
- **Review queue**: records waiting for a person to check.
- **Idempotent**: running it again gives the same result, with no duplicates.
- **Field-level accuracy**: the share of correct values for each field.
