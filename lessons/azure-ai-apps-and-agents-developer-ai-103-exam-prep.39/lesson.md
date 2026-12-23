# Document pipelines: OCR, layout analysis and field extraction in one analyzer

Every week the bike shop's accounts team receives a single scanned PDF from a supplier: three invoices and a service contract, stapled and scanned together. Someone splits the file, types the vendor, total and due date of each invoice into the accounts system, and files the contract. With Azure Content Understanding, one analyzer call can read the pages, recover the layout, split the bundle, extract the fields and say how sure it is of each value.

## Three jobs in one analyzer

A document analyzer combines:

1. **Content extraction**: OCR for printed and handwritten text, **layout** (headings, paragraphs, reading order), **tables**, **selection marks** (checkboxes), **barcodes** and formulas. The result is Markdown plus detailed JSON.
2. **Field extraction**: the values you define in a **field schema**, produced by your model deployments.
3. **Confidence and grounding**: a score from 0 to 1 for each field and the place on the page it came from.

## Start with a prebuilt analyzer

| Analyzer | Use |
|---|---|
| `prebuilt-read` | Text only (OCR) |
| `prebuilt-layout` | Text, layout and tables as Markdown |
| `prebuilt-invoice`, `prebuilt-receipt` | Standard fields for invoices and receipts |
| ID document and tax form analyzers | Standard fields for identity documents and common tax forms |

Prebuilt domain analyzers need no schema: send a file and read fields such as vendor name and invoice total. Check the prebuilt analyzer list for the exact IDs and fields. They need the resource's **default model deployments** to be set once.

## Build a custom analyzer when you need your own fields

A custom analyzer is based on `prebuilt-document`, which gives you all the content extraction. You add a field schema:

```json
{
  "description": "Supplier invoices for the bike shop",
  "baseAnalyzerId": "prebuilt-document",
  "config": { "estimateFieldSourceAndConfidence": true },
  "fieldSchema": {
    "fields": {
      "vendor_name":   { "type": "string", "method": "extract",  "description": "Company that issued the invoice" },
      "invoice_total": { "type": "number", "method": "extract",  "description": "Total amount due" },
      "category":      { "type": "string", "method": "classify", "enum": ["parts", "service", "accessories"],
                         "description": "What the invoice is mainly for" },
      "summary":       { "type": "string", "method": "generate", "description": "One sentence on what was bought" },
      "line_items":    { "type": "array", "method": "extract", "items": { "type": "object", "properties": {
                           "description": { "type": "string" }, "amount": { "type": "number" } } } }
    }
  }
}
```

Field methods:

- **Extract**: copy a value as it is written in the document. Documents only.
- **Classify**: choose one value from a list you provide.
- **Generate**: write a value the document doesn't contain word for word, such as a summary.

Fields can be **objects** (a group of related values, such as a supplier address) and **arrays of objects**, which is how you extract a table such as line items. Good descriptions matter: the model reads them to decide what to extract. Check the current documentation for the exact schema keywords.

## Confidence and grounding

With **estimateFieldSourceAndConfidence** on, each field comes back with a **confidence** score and a **source** that points to its location on the page. Use them to build a review loop:

- confidence at or above your threshold: post the value automatically;
- below the threshold, or missing: send the field to a **human review** queue, showing the reviewer the highlighted source so the check takes seconds.

The threshold is a business decision. A wrong total on a payment costs more than a wrong category, so you might use a higher threshold for `invoice_total`.

## Classify and split a bundle

For mixed files, define **content categories** and turn on **segmentation**:

```json
"config": {
  "enableSegment": true,
  "contentCategories": {
    "invoice":  { "description": "A supplier invoice with a total due", "analyzerId": "bikeInvoice" },
    "contract": { "description": "A service or supply agreement",       "analyzerId": "prebuilt-document" },
    "other":    { "description": "Anything else" }
  }
}
```

The analyzer classifies each segment (by page in the GA API), and routes it to the linked analyzer, so every invoice gets its own fields. Include an `other` category so unmatched pages aren't forced into a wrong one. Clear category descriptions improve accuracy.

## Content Understanding or Document Intelligence?

**Document Intelligence** remains available and is still a fine choice for existing document-only solutions. For new work, especially anything that also handles images, audio or video, or needs generated or classified fields, use **Content Understanding**.

## Worked example

The supplier bundle goes to an analyzer with `invoice`, `contract` and `other` categories and segmentation on. It returns four segments: three invoices (pages 1, 2 and 3 to 4) routed to `bikeInvoice`, and a contract (pages 5 to 8). Two invoices have every field above 0.9. The third has `invoice_total` at 0.62 because of a coffee stain, so that one field goes to review with its highlight; everything else posts automatically.

## Try it

1. In the Foundry portal, open Content Understanding and run `prebuilt-invoice` on a sample invoice.
2. Create a custom analyzer on `prebuilt-document` with an extract, a classify and a generate field, and turn on confidence and grounding.
3. Run it, and note the confidence and source highlight for each field.
4. Combine two different documents into one PDF and try classification with segmentation.
5. Clean up: delete the test analyzers if you don't need them.

## Exam tips

- "Standard invoice or receipt fields with no setup" points to **prebuilt-invoice** or **prebuilt-receipt**.
- "Your own fields on top of OCR and layout" points to a custom analyzer based on **prebuilt-document**.
- "A value not written in the document, such as a summary" means the **generate** method; "pick from a list" means **classify**.
- "Send uncertain values to a person" points to **confidence and grounding** with a threshold.
- "One PDF holds several document types" points to **content categories** with **enableSegment**.

## Key terms

- **Field schema**: the fields an analyzer extracts, with types, methods and descriptions.
- **Extract, classify, generate**: the three field methods.
- **Grounding**: the location in the source that a field value came from.
- **Segmentation**: splitting one file into parts that are classified separately.
- **Content categories**: the classes an analyzer can assign, each optionally linked to another analyzer.
