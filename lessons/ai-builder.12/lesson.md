# Why beginner RAG fails in production: five common failures

The TrailMart team builds a help-centre assistant in an afternoon: split the help pages into chunks, embed them, retrieve the top three for each question, and paste them into the prompt. The demo is excellent. In the first week, customers report that it quoted the wrong return window for footwear, couldn't find anything about order TM-48213, and once described a warranty the shop doesn't offer. Someone suggests a bigger model. That would fix almost none of it.

**Retrieval-augmented generation (RAG)** means retrieving relevant passages from your own documents and giving them to the model with the question, so the answer comes from your sources. The beginner pipeline has five stages, and each one fails in its own way.

## The beginner pipeline

```text
Parse -> Chunk -> Embed -> Retrieve -> Generate
```

1. **Parse**: turn files (PDF, HTML, Markdown) into text.
2. **Chunk**: cut the text into pieces of a fixed size.
3. **Embed**: turn each chunk into a vector, a list of numbers that captures its meaning, and store it in an index.
4. **Retrieve**: embed the question and fetch the most similar chunks.
5. **Generate**: paste the chunks into the prompt and ask the model to answer.

## Failure 1: bad parsing

Tables, scanned pages, headers and footers turn into garbage text. The returns policy PDF has a table of categories and return windows; a plain text extractor flattens it into a stream of words, so "Footwear | 30 days | unworn" and "Sale items | exchange only" run together and lose their meaning. The model then quotes the wrong row.

## Failure 2: bad chunks

Fixed-size chunks cut wherever the character count runs out. An answer gets split across two chunks, and only one is retrieved. Or a chunk says "within 30 days, if unused" without saying *what* can be returned, because the heading was in the previous chunk.

## Failure 3: missed retrieval

The right passage exists, but similarity search doesn't find it. Embeddings capture meaning well ("send it back" matches "returns"), but they are weak on **exact tokens**: order numbers like TM-48213, product codes and error codes. Questions with such terms are common in support.

## Failure 4: ungrounded answers

When retrieval is weak, the model still answers, from its own memory. It mixes facts from two passages, or invents a detail that sounds right: a 1-year warranty instead of the shop's 2 years, or free delivery on every order. Nothing in the beginner pipeline checks the answer against the sources, and nothing lets it say "I don't know".

## Failure 5: a stale or leaking index

Documents change. A page is updated, but its old chunks are still in the index and still answer questions. A deleted page keeps answering. And if the index holds private documents (a customer's orders or tickets), a beginner pipeline retrieves across **all** customers, so one customer can retrieve another's data.

## Each failure has its own fix

| Failure | Stage | The fix, by topic |
|---|---|---|
| Bad parsing | Parse | Layout-aware parsing that keeps tables and headings |
| Bad chunks | Chunk | Structure-aware chunking, overlap and parent-child retrieval |
| Missed retrieval | Retrieve | Hybrid search, metadata filters and reranking |
| Ungrounded answers | Generate | Citations, "I don't know" and grounding checks |
| Stale or leaking index | Index | Incremental updates, deletes and per-user access control |

## The fix is engineering, not a bigger model

A larger model can't read a table that parsing destroyed, can't use a passage that retrieval never returned, and can't know that a page was deleted. **Measure each stage separately**:

- **Parsing**: open ten parsed documents and read them.
- **Chunking**: print the chunks of one document and check that each one makes sense alone.
- **Retrieval**: for a set of questions with known answers, is the right chunk in the top results?
- **Generation**: given the right chunks, is the answer correct and supported by them?

When the answer is wrong, find the first stage that went wrong. That tells you what to fix.

## Worked example: tracing one wrong answer

Question: "Can I return hiking boots I've worn on one trek?" The assistant answers "Yes, within 30 days."

1. **Retrieval**: the top three chunks are two from `care-boots` and the start of `returns`. The PDF table row for footwear is not there.
2. **Chunking**: the table row exists in a chunk, but that chunk has no title or section, just numbers and words.
3. **Parsing**: the table was flattened, so the row reads "Footwear 30 days unworn Clothing 30 days with tags".

The first broken stage is parsing. Fix it there (keep the table as a table), re-chunk with the section title on each chunk, and the right row is retrieved: footwear must be unworn, so the answer is no.

## Try it

1. Take any RAG demo you have built or used, or sketch one for your own documents.
2. Write the five stages and, for each one, one way it could fail with your documents.
3. Write five questions, including one with an exact code or number and one whose answer is in a table.
4. Decide how you would check each stage separately. Nothing to clean up.

## Common mistakes

- Switching to a larger model before finding the broken stage.
- Judging the system only by the final answer, never by what was retrieved.
- Testing only with questions phrased like the documents.
- Forgetting deletes, updates and access control until after launch.

## Key terms

- **RAG**: retrieval-augmented generation; answering from retrieved passages of your own documents.
- **Chunk**: a piece of a document that is indexed and retrieved as one unit.
- **Embedding**: a vector of numbers that represents the meaning of a text.
- **Grounded answer**: an answer supported by the supplied sources.
