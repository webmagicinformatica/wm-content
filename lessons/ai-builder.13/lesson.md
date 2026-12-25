# Parsing real documents for RAG: PDFs, tables, scans and messy formatting

TrailMart's returns policy is a two-page PDF with a table: category, return window, condition. A customer asks whether worn hiking boots can be returned, and the assistant says yes. The retrieved text explains why. The parser turned the table into lines like `Footwear 30 days unworn Clothing 30 days with tags`, and nothing in that text says which word belongs to which column.

Most RAG quality problems start here. **Garbage in, garbage out**: no chunking, embedding or model can recover structure the parser threw away.

## Digital PDFs: two kinds of tools

A digital PDF (one created by software, with real text inside) can be read in two ways:

| Approach | Examples | Strengths | Weaknesses |
|---|---|---|---|
| **Text extraction** | pypdf, PyMuPDF | Fast, simple, no model needed | Loses layout: columns merge, tables flatten, headings look like body text |
| **Layout-aware parsing** | Docling, Unstructured, Marker | Keeps headings, lists and tables, often as Markdown | Slower, heavier, sometimes needs a model |

Some text-extraction libraries also have a layout mode that keeps the horizontal spacing of each line, which is often enough to rebuild a simple table. For documents with complex layouts, multi-column pages or many tables, a layout-aware tool saves a lot of effort.

## Tables need special care

A table's meaning lives in its structure: a number only makes sense with its row and column headers. Two good options:

1. **Keep the table as a Markdown or HTML table**, whole, in one chunk:

```markdown
| Category | Window | Condition |
|---|---|---|
| Footwear | 30 days | unworn |
| Gas canisters and fuel | not returnable | - |
```

2. **Turn each row into a sentence with its headers**: "Category: Footwear. Window: 30 days. Condition: unworn." This works well for large tables, because each row can be retrieved alone and still makes sense.

Either way, the number "30 days" stays attached to "Footwear".

## Scans and images

A scanned page is a picture of text: text extraction returns nothing, or nonsense. You need:

- **OCR** (optical character recognition), which reads text from images; or
- a **vision-capable model**, which can also describe tables, forms and diagrams, at a higher cost per page.

For large volumes, cloud document services such as **Amazon Textract**, **Azure Document Intelligence** and **Google Document AI** combine OCR with layout, table and form extraction. Check each service's current pricing and limits before you send thousands of pages.

Web pages have their own noise: menus, footers, cookie banners and ads. Extract the main content only, and keep the page's headings.

## Clean up

After parsing, clean the text before you chunk it:

- **Remove repeated headers and footers** ("TrailMart Returns Policy, page 1") that appear on every page and add noise to every chunk.
- **Fix hyphenation** across line breaks ("manufac- turing" becomes "manufacturing").
- **Join broken lines** inside paragraphs.
- **Keep page numbers and section titles as metadata**, not as text in the middle of a sentence. You need them later for citations ("see page 2, Refund timing").

## Check a sample by eye

Before you build anything on top, **open ten parsed documents and read them**. Look for flattened tables, merged columns, missing sections, repeated footers, and text in the wrong order. Ten minutes of reading here saves days of debugging retrieval later.

## Worked example: the returns policy, three ways

The same PDF page:

1. **Plain text extraction**: `Category Window Condition / Tents 30 days unused / Footwear 30 days unworn / Gas canisters and fuel not returnable -`. Which words are the category, and which the window? The reader can't tell.
2. **Layout-aware parsing**: the table comes back as a Markdown table, the numbered headings ("2. Return windows by category") become section titles, and the page footer is dropped.
3. **Metadata kept**: each section is stored with `title: TrailMart Returns Policy`, `section: Return windows by category`, `page: 1`.

Now the boots question retrieves a chunk where `| Footwear | 30 days | unworn |` is unambiguous, and the answer can cite the section and page.

## Try it

1. Take a PDF you have, ideally one with a table.
2. Extract its text with a simple library such as pypdf and print the page with the table.
3. Try a layout mode or a layout-aware tool on the same page and compare.
4. Write down what you would keep as metadata (title, section, page). Nothing to clean up.

## Common mistakes

- Trusting the parser without ever reading its output.
- Splitting a table across chunks, or flattening it into a stream of words.
- Running text extraction on scanned pages and indexing empty or garbled text.
- Leaving page headers and footers in every chunk.
- Throwing away page numbers and section titles that citations need.

## Key terms

- **Parsing**: turning a file into clean text with its structure.
- **Layout-aware parsing**: parsing that keeps headings, lists and tables.
- **OCR**: optical character recognition, reading text from images.
- **Metadata**: data about a chunk, such as its title, section and page.
