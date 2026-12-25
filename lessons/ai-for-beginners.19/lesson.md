# Chunking documents for AI search

You ask a policy assistant, "Can I carry over unused leave?" It answers with a paragraph about sick notes. The policy does contain the answer, but the search pulled the wrong piece of text, because the document was cut into pieces in the wrong places. How you cut documents into pieces, called **chunking**, decides what an AI search can find.

## Why chunk at all

When an assistant answers from your documents (retrieval-augmented generation, or RAG), it first searches for the passages that match the question, then sends only those to the model. Two things work best on focused passages:

- **Embeddings**: the lists of numbers that capture meaning. One embedding for a whole 40-page policy blurs every topic together. One embedding per short passage captures that passage's meaning.
- **The model's context**: you only want to send the relevant parts. Sending whole documents wastes tokens, costs more and buries the answer.

So before embedding, you split each document into **chunks**: passages that each make sense on their own.

## Chunk size: the trade-off

| Chunks that are... | What goes wrong |
|---|---|
| Too small (a sentence or two) | Meaning is lost. "It must be approved first" means nothing without the heading it belongs to. |
| Too big (several pages) | Topics mix, so search matches loosely, and each answer sends many tokens the model doesn't need. |
| About right | Each chunk covers one idea, with enough context to stand on its own. |

A few hundred words per chunk is a common starting point. Then test and adjust for your documents.

## Split on structure first, then by length

Documents already have natural boundaries. Use them before you count words:

1. **Headings**: one chunk per section is often ideal for policies and manuals.
2. **Paragraphs and list items**: if a section is too long, split it between paragraphs, never in the middle of a sentence.
3. **Length**: only when there is no structure, split by a target size.

Add a small **overlap** when you split by length: the end of one chunk is repeated at the start of the next. Then a sentence that falls on a boundary is not lost, because it appears whole in at least one chunk.

## Keep metadata with every chunk

**Metadata** is information about the chunk, stored next to its text:

- **Source file**: `leave-policy.pdf`
- **Page or section heading**: page 4, "Carrying over leave"
- **Date or version**: so you can prefer the current policy

Metadata powers **citations** ("Source: leave-policy.pdf, Carrying over leave") and **filters** ("search only the 2026 policies"). Without it, an answer cannot say where it came from.

## Clean the text first

- Remove repeated **headers and footers**, page numbers and website **navigation** menus. They add noise to every chunk.
- **Tables** need special handling. A split through the middle of a table separates the numbers from their column names. Keep a table in one chunk, or turn each row into a sentence that repeats the column names.
- **Scanned PDFs** are pictures of text. They need text recognition (OCR) first, and the result should be checked.

## Worked example: splitting a policy by heading

This Python function splits a Markdown page at each `##` heading. It keeps the file name and heading with every chunk, and starts each chunk's text with the page title and heading, so the chunk still makes sense on its own:

```python
def chunk_by_heading(file_name, text):
    """Split a Markdown page into one chunk per '## ' heading, with metadata."""
    chunks, title, heading, lines = [], "", None, []
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if heading:
                chunks.append({"file": file_name, "heading": heading,
                               "text": f"{title} - {heading}\n" + "\n".join(lines).strip()})
            heading, lines = line[3:].strip(), []
        elif line.strip():
            lines.append(line)
    if heading:
        chunks.append({"file": file_name, "heading": heading,
                       "text": f"{title} - {heading}\n" + "\n".join(lines).strip()})
    return chunks

policy = """# Leave policy
## Annual leave
Staff get annual leave as set out in their contract.
## Carrying over leave
Unused days can be carried over with manager approval."""

for c in chunk_by_heading("leave-policy.md", policy):
    print(c["file"], "|", c["heading"])
```

It prints two lines: `leave-policy.md | Annual leave` and `leave-policy.md | Carrying over leave`. Each chunk's text starts with "Leave policy - Annual leave" or "Leave policy - Carrying over leave". Each chunk is now ready to embed, and each one knows where it came from.

## Test your chunks

Before you build anything on top, read a few chunks yourself. For each one, ask: **could this chunk answer a question on its own?** If a chunk starts mid-sentence, holds half a table, or mixes two topics, change the splitting and look again.

## Try it

1. Open a Google Colab notebook and paste the worked example into a cell.
2. Run it and check the two printed lines.
3. Add a third section, "Sick leave", with two sentences, and run it again.
4. Read each chunk's text and ask whether it could answer a question on its own.
5. Clean up: nothing to clean up. Keep the notebook if you want it later.

## Common mistakes

- Embedding whole documents instead of chunks.
- Splitting by a fixed number of characters, cutting sentences and tables in half.
- Dropping the source and heading, so answers can't cite anything.
- Leaving headers, footers and menus in every chunk.

## Key terms

- **Chunk**: a passage of a document that makes sense on its own.
- **Chunk size**: how long each chunk is.
- **Overlap**: text repeated at the end of one chunk and the start of the next.
- **Metadata**: information stored with a chunk, such as its source, page and heading.
- **OCR**: turning a picture of text into real text.
