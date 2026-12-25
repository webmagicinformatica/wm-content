# Chunking strategies that keep meaning: structure, overlap and parent-child

A customer asks, "How long do refunds take?" TrailMart's returns page says it clearly: "We refund to the original payment method after inspection. Refunds reach your account within 5 to 7 working days after the inspection." But the index was built with fixed 200-character chunks, and the split fell between those two sentences. Retrieval returned the first half. The assistant answered, "after inspection", and stopped there.

Chunking decides what the model can ever see together. It's worth getting right.

## What a chunk is, and why size matters

A **chunk** is the unit you index and retrieve. Size is a trade-off:

- **Too small**: the chunk lacks context. "Within 30 days, if unused" doesn't say what can be returned.
- **Too large**: one chunk covers several topics, so its embedding is a blur of all of them and matches nothing strongly. It also wastes tokens in the prompt.

## Fixed-size chunks with overlap: the baseline

The simplest method cuts every N tokens or characters, with an **overlap** (for example 10 to 20 percent) so a sentence cut at the end of one chunk also appears at the start of the next. It's quick and works for uniform text, but it ignores structure: it cuts through sentences, lists and tables.

## Structure-aware chunking

Split along the document's own structure: **headings first, then paragraphs**, and only then by size when a section is too long. Each chunk is then about one thing: "Refunds", "Damaged or wrong items", "Return windows by category". Markdown headings, HTML headings and the numbered headings of a PDF all work as split points.

## Add context to each chunk

A chunk read alone often lacks its context. Prefix it with where it comes from:

```text
Returns > Refunds
We refund to the original payment method after inspection.
Refunds reach your account within 5 to 7 working days after the inspection.
```

The document title and section path improve both retrieval (the words "Returns" and "Refunds" are now in the chunk) and the answer (the model knows what it is reading). A stronger version, often called **contextual chunking**, asks a model to write a one-line summary of where the chunk sits in the document and adds it to the chunk before embedding.

## Parent-child retrieval (small-to-big)

Small chunks match precisely; large chunks give the model enough context. **Parent-child retrieval** gets both:

1. Index **small child chunks** (a paragraph or a few sentences) for matching.
2. Store each child's **parent**: the whole section it came from.
3. Search over the children, then send the **parents** of the best matches to the model (removing duplicates).

The question matches the exact sentence about "5 to 7 working days", and the model receives the whole Refunds section around it.

## Special content stays whole

- **Tables**: keep a table in one chunk (or one row per chunk, with headers), never split mid-table.
- **Code blocks**: keep them whole; half a command is worse than none.
- **FAQ pairs**: keep each question with its answer.

## There is no universal best size

The right size depends on your documents and your questions. Pick two or three settings (for example 300, 600 and 1,000 characters, or structure-aware with and without parent-child), run your evaluation set against each, and compare **retrieval hit rate** (is the right chunk in the top results?) and answer quality. Choose the setting your data prefers, not the one a blog post recommends.

## Worked example: one policy, three splits

The first two sentences of the Refunds section on TrailMart's returns page, about 160 characters:

| Strategy | What the index holds | "How long do refunds take?" |
|---|---|---|
| Fixed, 200 characters, no overlap | Chunk A: "...after inspection." Chunk B: "...within 5 to 7 working days..." with no title | Chunk A retrieved; answer incomplete |
| By heading | One chunk "Returns > Refunds" with both sentences | Answer complete: 5 to 7 working days after inspection |
| Parent-child | Two child sentences; parent is the whole section | Child B matches exactly; the parent is sent; answer complete |

## Try it

1. Take one document with headings and print it.
2. Split it three ways: fixed size (choose a number), by heading, and by heading with the title and section prefixed to each chunk.
3. Write three questions whose answers sit near a section boundary.
4. For each split, find which chunk a reader would need, and whether it stands on its own. Nothing to clean up.

## Common mistakes

- Using fixed-size chunks with no overlap on structured documents.
- Chunks with no title or section, which don't make sense alone.
- Splitting tables, code blocks or FAQ answers in half.
- Choosing a chunk size once and never testing it.
- Re-chunking without re-running the evaluation set.

## Key terms

- **Chunk overlap**: text repeated at the end of one chunk and the start of the next.
- **Structure-aware chunking**: splitting along headings, sections and paragraphs.
- **Contextual chunking**: adding a short description of where a chunk sits in its document.
- **Parent-child retrieval**: matching on small chunks and sending their larger parent sections to the model.
