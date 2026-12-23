# Extracting from documents and forms: Read, Layout and prebuilt analyzers

You have a scanned receipt from a hardware shop. One person needs all the text from it for an archive search. Another needs the table of items, row by row. A third only wants three values for the expense system: the shop's name, the date and the total. Same scan, three different needs. In Azure Content Understanding, each need maps to a different analyzer, and you can try all three in the Foundry portal without writing code.

## Where to find the analyzers

In the Microsoft Foundry portal (`ai.azure.com`), open your project and select **Build** > **Services** > **Document Intelligence and Content Understanding**. You'll see a list of analyzers, grouped by category. Select one, then either use its **sample** file or upload your own and select **Run analysis**. Portal labels change from time to time; if one has moved, look for the same words nearby.

The results appear on tabs. Which tabs you see depends on the analyzer:

| Tab | What it shows |
|---|---|
| **Fields** | The named fields and their values, in a friendly view (domain analyzers) |
| **Markdown** | The document's content as Markdown text |
| **Paragraphs** | The paragraphs the analyzer found |
| **Tables** | Each table found, as rows and columns (Layout) |
| **Result** | The raw JSON, exactly what your code receives |

A **Code** tab shows a Python sample with the endpoint, the analyzer ID and the API version, ready to copy.

## Read: just the text

The **Read** analyzer (shown as **OCR (Read)** in the portal; ID `prebuilt-read`) performs **optical character recognition**. It returns the raw text, as **lines** and **words**, from printed and handwritten documents and from photos. It doesn't try to understand structure, and it needs no language model, which makes it fast and inexpensive.

Use it when you need the words and nothing else: searching scanned letters, reading a serial number from a photo, or archiving old forms.

## Layout: text plus structure

The **Layout** analyzer (`prebuilt-layout`) reads the text and also finds the **structure**: paragraphs, headings, sections, **tables** and selection marks. It outputs the document as **Markdown**, so a heading becomes a Markdown heading and a table becomes a Markdown table. The **Tables** tab shows each table's rows and columns.

Use it when the shape of the document matters: a price list with a table, a report with sections, or content you want to split into chunks for a search index.

## Domain analyzers: named fields

**Domain analyzers** are prebuilt for common business documents and already know which fields to return. In the portal you find them by category; for example, **Procurement** includes **Receipt** (`prebuilt-receipt`) and **Invoice** (`prebuilt-invoice`). Others cover ID documents, contracts, bank statements and tax forms; check the current list in the documentation.

The **Receipt** analyzer returns fields such as `MerchantName`, `TransactionDate`, `Total` and the list of line items. The **Fields** tab shows them in a friendly view, each with its **confidence score**; the **Result** tab shows the same values in the raw JSON.

## Custom analyzers: your own fields

When no prebuilt analyzer fits, such as your company's job application form or a supplier contract, you create a **custom analyzer**. You start from the base document analyzer, then define your own **field schema**: for example `ApplicantName` (extract), `Position` (extract), `HasDrivingLicence` (classify: yes or no) and `ExperienceSummary` (generate). Custom analyzers need model deployments for their fields.

## How to choose

| You need | Choose |
|---|---|
| The text only, fast and cheap | **Read** |
| Text with structure: headings, tables, sections | **Layout** |
| Standard fields from a common document type | A **prebuilt domain analyzer** (Receipt, Invoice) |
| Your own fields from your own forms | A **custom analyzer** |

Start with the simplest analyzer that meets the need. A prebuilt domain analyzer beats a custom one when it already returns the fields you want.

## A worked example: one receipt, three analyzers

The same scanned receipt goes through three analyzers:

- **Read** returns lines of text: "Fabrikam Hardware", "14/11/2026", "Hammer 12.50", "Screws 3.40", "TOTAL 15.90". All the words are there, but nothing says which is the total.
- **Layout** returns Markdown with the items as a **table**: one row per item, with description and amount columns.
- **Receipt** returns **fields**: `MerchantName` is Fabrikam Hardware, `TransactionDate` is 14 November 2026, `Total` is 15.90, and the items are a list. Each value comes with a confidence score.

The archive team uses Read, the analyst who wants item rows uses Layout, and the expense system uses Receipt.

## Try it

1. In the Foundry portal, open **Build** > **Services** > **Document Intelligence and Content Understanding**.
2. Select **OCR (Read)**, run it on the sample and compare the **Markdown** and **Result** tabs.
3. Run **Layout** on a document with a table and open the **Tables** tab.
4. Under the **Procurement** category, run **Receipt** on its sample and read the **Fields** tab, noting each confidence score.
5. Nothing to clean up: analyses create no resources, though each one is billed per page.

## Exam tips

- "Get all the text from scanned pages" points to **Read** (`prebuilt-read`).
- "Keep the tables and headings" points to **Layout** (`prebuilt-layout`), which outputs Markdown.
- "Merchant, date and total from receipts" points to the **prebuilt receipt** analyzer; invoices to **prebuilt invoice**.
- Your own form with your own fields needs a **custom analyzer** with a field schema.
- The **Fields** tab is a friendly view of the raw JSON on the **Result** tab.

## Key terms

- **Read analyzer**: extracts raw text as lines and words, with no structure.
- **Layout analyzer**: extracts text with paragraphs, headings and tables, as Markdown.
- **Domain analyzer**: a prebuilt analyzer for a document type, with its fields already defined.
- **Custom analyzer**: an analyzer with a field schema you define.
- **Selection mark**: a tick box or option button on a form.
