# RAG ingestion flows: chunking, OCR, layout and Content Understanding

The bike shop's assistant answers well from its eight short policy documents. Now the shop wants it to answer from supplier invoices, which arrive as scans, and from a 200-page service manual full of headings, torque tables and exploded diagrams. If those files go into the index as raw extracted text, the scans are empty, tables are scrambled and a chunk may start halfway through one procedure and end in another. Retrieval-augmented generation (RAG) is only as good as its ingestion flow.

## The flow

Every RAG ingestion flow has the same stages, whether a wizard builds it or you write it:

1. **Source files**: blobs, SharePoint, a database or an upload folder.
2. **Crack and OCR**: open each file and extract its text; run optical character recognition (OCR) on scans and images.
3. **Layout to Markdown**: recover headings, paragraphs, lists and tables, so the structure survives.
4. **Chunk**: split into passages a model can use.
5. **Embed**: create a vector for each chunk.
6. **Index with metadata**: store each chunk with its title, page, section, source URL and permissions.

Metadata is what makes answers checkable. The page and section let the model cite "Service manual, Rear brake, page 37", the URL lets a user open the source, and a permissions field lets you filter results by who is asking.

## Chunking choices

| Strategy | How it works | Good for |
|---|---|---|
| **Fixed size with overlap** | Cut every N characters or tokens, repeating a little of the previous chunk | Uniform text with little structure |
| **By headings and sections** | Use the layout to split at headings (the Document Layout skill or Markdown headings) | Manuals, policies, reports |
| **Semantic chunking** | Split where the topic changes | Long prose without clear headings |

Whatever you choose, keep **tables whole**: a table split across two chunks loses its column headings in the second half. Add the section heading to each chunk's text or metadata, so a chunk about "rear brake" still says which bike model it belongs to. Measure retrieval with a labelled question set when you change chunk size or strategy.

## Scans, images and figures

- **Scanned PDFs and photos** contain no text layer, so they need **OCR**. Without it the indexer stores nothing searchable.
- **Figures and diagrams** need a **text description** so their content can be found. A question about "how the chain tensioner fits" can only match an exploded diagram if the diagram has been described in words.

## Content Understanding as the front end

Azure Content Understanding can do stages 2 and 3 in one call. Its prebuilt analyzers return clean **Markdown**:

- **prebuilt-layout** gives text, headings and tables;
- **prebuilt-document** adds richer document understanding and is the base for custom analyzers;
- **prebuilt-documentSearch** is built for RAG: Markdown with figure descriptions and a short summary of the document.

The result also tells you which page each part came from, so you can record a page reference for every chunk. You then chunk the Markdown by headings, embed and push the chunks into your index.

```python
import re

def chunk_markdown(markdown, source_url, title):
    """Split Content Understanding Markdown at level 1-3 headings; keep each section (and its tables) whole."""
    chunks = []
    for i, section in enumerate(re.split(r"(?m)^(?=#{1,3} )", markdown)):
        if section.strip():
            heading = section.splitlines()[0].lstrip("# ").strip()
            chunks.append({"id": f"{title}-{i}", "title": title, "section": heading,
                           "content": section.strip(), "url": source_url})
    return chunks
```

Embed each chunk's `content`, add the vector and push the list with `SearchClient.upload_documents`. Sections that are still too long can be split again with an overlap.

## No-code start or full control

- **Import data (new) wizard** in the Azure portal: point it at a data source, tick vectorization, choose your embedding deployment, and it generates the data source, skillset (text split and embedding skills, optionally OCR and layout), index, vectorizer and indexer. This is **integrated vectorization** and it gets you a working index fast.
- **Your own pipeline**: call Content Understanding, chunk your way, embed and push. More code, but full control over chunking, metadata and error handling.

Many teams start with the wizard, then move to their own pipeline once they know which choices matter.

## Keeping the index in step with the source

- **Change detection**: indexers process only new and changed files, based on a change marker such as the blob's last-modified time.
- **Deletion tracking**: when a file is removed from the source, its chunks must leave the index too. Indexers support deletion detection policies (for example soft delete in Azure Blob Storage); in a push pipeline, delete the chunks by their source ID yourself.

Without deletion tracking, the assistant keeps quoting a withdrawn policy.

## Worked example

A scanned supplier invoice goes through Content Understanding: OCR reads it, the line items come back as a table inside the Markdown, and the chunk is stored with `title: "Invoice 1043"`, `page: 1` and the blob URL. A service manual page becomes three chunks, one per heading, each with its section name and page, and the torque table stays whole in the "Rear brake" chunk. Both land in the same index with vectors and a `permissions` field.

## Try it

1. Upload one scanned page and one structured PDF to a blob container.
2. Run the **Import data (new)** wizard with vectorization on the container, and look at the generated skillset.
3. Search for a phrase that appears only in the scan, and one from a table, and check both chunks come back.
4. Clean up: delete the generated indexer, skillset, index and data source, and the test blobs.

## Exam tips

- "Scanned documents return no results" points to adding **OCR** to the ingestion flow.
- "Chunks split tables or mix sections" points to **layout-based chunking** by headings.
- "Clean Markdown with figure descriptions for RAG" points to **Content Understanding**, such as **prebuilt-documentSearch**.
- "Quick start that chunks and embeds for you" points to the **Import data (new)** wizard with integrated vectorization.
- "Deleted source files still appear in answers" points to **deletion tracking**.

## Key terms

- **Ingestion flow**: the steps that turn source files into indexed chunks.
- **Chunk**: a passage stored as one search document.
- **Overlap**: text repeated between neighbouring chunks to keep context.
- **Layout analysis**: recovering headings, paragraphs and tables from a document.
- **Deletion tracking**: removing chunks whose source has been deleted.
