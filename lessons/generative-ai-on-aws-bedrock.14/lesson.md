# Ingestion choices: parsing, chunking and metadata

The Ridgeway Gear knowledge base is live, but some answers are odd. A question about boot returns comes back with the tent warranty. A question about the sizing table gets an answer that ignores the table. The model isn't the problem. The problem happened earlier, when the documents were parsed, cut into chunks and stored. These ingestion choices decide what retrieval can find, so they deserve as much care as the prompt.

## Garbage in, garbage out

Before any setting, fix the documents themselves:

- **Clean**: remove navigation menus, repeated footers and boilerplate.
- **Current**: delete or archive old policies. If two versions of the returns policy exist, the model may quote the old one.
- **De-duplicated**: one topic, one document.
- **Clearly titled**: a heading like "Returns policy for footwear" helps both retrieval and citations.

Good documents with default settings beat messy documents with clever settings.

## Parsing: turning files into text

Parsing extracts text (and structure) from your files.

| Knowledge base type | Parsing options |
|---|---|
| Customer-managed | The default text parser; a foundation-model parser; or Amazon Bedrock Data Automation for tables, charts and scanned pages |
| Managed | A built-in smart parser for PDFs, Office files, images, audio and video |

If your documents are plain text or simple Markdown, the default parser is enough. If they contain tables, charts or scans, such as a sizing chart in a PDF, choose a parser that understands layout.

## Chunking: cutting text into pieces

A knowledge base doesn't embed a whole document. It splits it into **chunks**, embeds each chunk, and retrieves the best-matching chunks for a question. Customer-managed knowledge bases offer several strategies:

- **Default**: a sensible fixed size chosen by Bedrock.
- **Fixed-size**: chunks of a set number of tokens, with an overlap so a sentence cut at a boundary appears in both chunks.
- **Hierarchical**: small child chunks for precise matching, and larger parent chunks returned for context. You match on a sentence, but the model sees the whole paragraph around it.
- **Semantic**: splits where the meaning changes, so each chunk covers one idea.
- **None**: one document is one chunk. This suits short documents, such as a single FAQ answer per file.
- **Custom**: your own AWS Lambda function does the splitting.

Managed knowledge bases offer default chunking, fixed-size chunking or no chunking.

### The chunk-size trade-off

- **Small chunks** match precisely, but may lose context, for example a rule without the exception in the next paragraph.
- **Large chunks** keep context, but add tokens to every prompt and can bring in unrelated text, which adds noise and cost.

Hierarchical chunking is a common answer for long policy documents, because it gets the precision of small chunks and the context of large ones.

## Metadata: filters for retrieval

For an Amazon S3 data source, you can place a metadata file next to each document. It has the same name with `.metadata.json` added:

```json
{
  "metadataAttributes": {
    "category": {"value": {"type": "STRING", "stringValue": "returns"}},
    "product": {"value": {"type": "STRING", "stringValue": "footwear"}},
    "updated_year": {"value": {"type": "NUMBER", "numberValue": 2026}}
  }
}
```

This typed form, where each attribute names its data type, is the one the documentation shows for managed knowledge bases, and customer-managed knowledge bases accept it too. Customer-managed knowledge bases also accept a short form such as `"category": "returns"`.

Saved as `returns-footwear.md.metadata.json` next to `returns-footwear.md`, this lets a query say "only search documents where category equals returns". That stops a boot-returns question from pulling in the tent warranty, and lets you exclude old documents by year.

## Sync after every change

A knowledge base does not watch your bucket. After you add, change or delete documents, run a **sync**, which starts an ingestion job. The job adds new chunks, updates changed ones and removes chunks for deleted files, so the index matches the source.

In the console, choose the data source and select **Sync**. From AWS CloudShell:

```bash
aws bedrock-agent start-ingestion-job --knowledge-base-id KB12345678 --data-source-id DS12345678
```

Replace the IDs with your own; the output shows the job with a status such as `STARTING`. Forgetting to sync is one of the most common reasons a knowledge base gives an old answer.

## Worked example: the Ridgeway Gear documents

The shop has five short Markdown files: returns, shipping, warranty, sizing and store hours. Each is under a page and covers one topic. For these:

- Parsing: the default parser is enough, because the files are plain text. If the sizing chart were a scanned PDF, a layout-aware parser would be better.
- Chunking: the default or fixed-size works, because each file is short and focused.
- Metadata: a `category` attribute on each file, so queries can filter by topic.

## Try it

1. In the Amazon S3 console, open the bucket you will use for the knowledge base lab, or create one in `us-east-1`.
2. Upload a short text file `returns.md` and a matching `returns.md.metadata.json` with a `category` of `returns`.
3. Open the metadata file and check its JSON matches the example.

If you created a bucket only for this, empty and delete it; otherwise keep it for the knowledge base lab.

## Common mistakes

- Indexing old and new versions of the same policy.
- Using very large chunks for short FAQ answers, adding noise and tokens.
- Choosing the default parser for scanned PDFs and tables.
- Naming the metadata file wrongly, so its attributes are ignored.
- Changing documents in S3 and forgetting to sync.

## Key terms

- **Parsing**: extracting text and structure from files.
- **Chunk**: a piece of a document that is embedded and retrieved on its own.
- **Overlap**: text shared between neighbouring chunks.
- **Hierarchical chunking**: small child chunks for matching and larger parent chunks for context.
- **Metadata filter**: a condition on document attributes applied at query time.
- **Sync (ingestion job)**: the process that updates the index to match the data source.
