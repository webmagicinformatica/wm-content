# Extracting data from emails, PDFs and documents

A supplier emails an invoice as a PDF. Someone opens it, finds the invoice number, the amount and the due date, and types them into a spreadsheet. The details are always there, but in a different place on every layout. In a workflow, one node reads the text out of the file, and an AI node picks out the fields.

## Files in n8n: binary data

So far, your items have held JSON: named fields such as `name` and `message`. A file sits next to the JSON as **binary data**, under a binary field name such as `data`. The output panel shows it on a separate binary view.

Files usually arrive from:

- **a form upload**: the n8n Form Trigger has a **File** element type, so a person can attach a document when they submit;
- **an email attachment**: the Gmail nodes can download attachments as binary data (check the Gmail node documentation for the exact option);
- **a web address**: the HTTP Request node can download a file.

A language model cannot read binary data from these nodes directly. You first turn the file into text.

## Extract from File

The **Extract from File** node reads a binary file and turns its content into JSON. You choose an operation for the file type:

| Operation | What you get |
|---|---|
| Extract From PDF | The document's text, in a field called `text` |
| Extract From CSV, XLSX, XLS, ODS | One item per row, with the columns as fields |
| Extract From HTML | Fields taken from a web page |
| Extract From Text File, RTF, JSON, ICS | The file's content as fields |

Set **Input Binary Field** to the name of the binary field that holds the file. The default is `data`. If your file arrived under another name, copy that name from the previous node's binary output.

## Chaining it with the Information Extractor

Extract from File gives you raw text, with headings and small print mixed in. The **Information Extractor** turns it into clean fields. Set its **Text** to `{{ $json.text }}`, connect a chat model, and describe the attributes you want:

| Attribute | Type | Description | Required |
|---|---|---|---|
| supplier | string | The company that sent the invoice | yes |
| invoice_number | string | The invoice number exactly as printed | yes |
| amount | number | The total amount due, without the currency symbol | yes |
| due_date | string | The payment due date, as YYYY-MM-DD | yes |

Be exact in descriptions: "the total amount due", not "the amount", because an invoice has many amounts.

## Scanned documents are pictures

Some PDFs are scans or phone photos: inside, they are images. Extract from File then returns little or no text, and the Information Extractor has nothing to work with. It may even guess.

A scanned document needs another step first:

- **OCR** (optical character recognition), a service that turns a picture of text into real text; or
- **a model that can read images**: several AI app nodes have an operation to analyse an image or a document. Check the node documentation for your model provider.

A simple guard helps: after Extract from File, check with an If node that `text` is not empty. If it is, send the file to a person.

## Validate before you act

The Information Extractor returns fields that look clean. That does not make them right. Before the workflow pays, saves or replies, check:

- **Required fields are present**: invoice_number and amount are not empty.
- **Formats are right**: the amount is a number greater than zero, and the due date is a real date in the format you asked for.
- **Values are plausible**: a due date years away, or an amount ten times larger than usual, needs a look.
- **Values come from the document**: an invoice number that does not appear in the raw text was invented.

Put these checks in an If node. Items that pass continue; items that fail are saved with status `needs_human` and a person checks them.

## Privacy: send only what you need

Whatever you send to a hosted model leaves your n8n, and a document may hold names and bank details you do not need. Send only the text you need, and on a free tier, test with made-up documents.

## A worked example

A form brings in a PDF invoice from Asha Office Supplies. **Extract from File** returns its text, including "Invoice INV-2041", "Total due: 18,450.00" and "Due by 15 January 2027". The **Information Extractor** returns supplier Asha Office Supplies, invoice_number INV-2041, amount 18450 and due_date 2027-01-15. An **If** node confirms the amount is above zero, the date is valid and the invoice number appears in the text, so the row is saved. A second invoice is a phone photo: Extract from File returns almost no text, the guard catches it, and it goes to a person.

## Try it

You need your chat model credential. Make a short test invoice in any word processor with a supplier name, an invoice number, a total and a due date, and save or print it as a PDF.

1. Open **AI sandbox** and add an **n8n Form Trigger** with one field: label `Invoice`, element type **File**.
2. Add **Extract from File** with the operation **Extract From PDF**. Open the form's test URL, upload your PDF, then check the binary field name in the trigger's output and enter it in **Input Binary Field**.
3. Run the node and read the `text` field.
4. Add an **Information Extractor** with **Text** set to `{{ $json.text }}` and the four attributes from the table above. Connect your chat model.
5. Run it and compare each field with your PDF.
6. Clean up: delete the three nodes from AI sandbox, or keep them for practice.

## Common mistakes

- **Sending a scanned PDF straight to the extractor.** Check that there is text first.
- **Vague attribute descriptions.** "Amount" could be a line item, the tax or the total.
- **Acting on extracted fields without checks.** A clean-looking value can still be wrong or invented.
- **Sending a whole document when you need one page.** It costs more and shares more data.

## Key terms

- **Binary data**: a file attached to an item, next to its JSON fields.
- **Extract from File**: turns a binary file into JSON, such as the text of a PDF.
- **Information Extractor**: an AI node that pulls described attributes out of text.
- **OCR**: optical character recognition, turning a picture of text into real text.
- **Validation**: checking that extracted values are present, well formed and plausible before using them.
