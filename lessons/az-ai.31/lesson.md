# Enrichment with skillsets: built-in skills, custom skills, OCR and layout

An engineering firm indexes its equipment manuals. Some are digital PDFs, some are scans of paper manuals, and many contain wiring diagrams and tables. If the indexer only extracts plain text, the scans come out empty, the tables become a jumble of numbers, and the diagrams disappear. A **skillset** fixes this: it enriches each document while it is being indexed.

## What a skillset is

A skillset is an ordered set of **skills** that an indexer runs on every document after it **cracks** the file (opens it and extracts its text and images). Each skill reads inputs from an **enrichment tree**, an in-memory version of the document with paths such as `/document/content` or `/document/pages/*`, and adds its outputs to the tree. **Output field mappings** and **index projections** then copy the results into index fields, for example one search document per chunk.

## Built-in skills

| Skill | What it does |
|---|---|
| **Text Split** | Splits text into chunks by pages or sentences, with an overlap |
| **OCR** | Reads printed and handwritten text from images and scanned pages |
| **Document Layout** | Uses Document Intelligence layout to find headings, paragraphs and tables, for structure-aware chunking |
| **Language detection** | Identifies the language of the text |
| **Entity recognition** | Finds people, organisations, locations and other entities |
| **Key phrase extraction** | Pulls out the main phrases |
| **PII detection** | Finds and can mask personal data |
| **Azure OpenAI Embedding** | Calls your embedding deployment to create vectors |
| **Image analysis** | Tags and describes images (check the current status of the underlying service) |

Built-in skills that use Foundry Tools are billed through an attached Foundry resource beyond a small free allowance; check the current pricing page.

## Integrated vectorization

**Integrated vectorization** means the search service chunks and embeds content during indexing, and embeds the query at search time. You combine the **Text Split** skill and the **Azure OpenAI Embedding** skill in the skillset, and add a **vectorizer** to the index that points at the same embedding deployment. Your application then sends plain text queries; no separate embedding pipeline is needed.

```json
{
  "name": "manuals-skillset",
  "skills": [
    { "@odata.type": "#Microsoft.Skills.Text.SplitSkill",
      "context": "/document", "textSplitMode": "pages",
      "maximumPageLength": 2000, "pageOverlapLength": 200,
      "inputs": [ { "name": "text", "source": "/document/content" } ],
      "outputs": [ { "name": "textItems", "targetName": "pages" } ] },
    { "@odata.type": "#Microsoft.Skills.Text.AzureOpenAIEmbeddingSkill",
      "context": "/document/pages/*",
      "resourceUri": "https://my-foundry.openai.azure.com",
      "deploymentId": "text-embedding-3-small", "modelName": "text-embedding-3-small",
      "inputs": [ { "name": "text", "source": "/document/pages/*" } ],
      "outputs": [ { "name": "embedding", "targetName": "vector" } ] }
  ]
}
```

The split skill writes chunks to `/document/pages`; the embedding skill runs once per chunk (its context is `/document/pages/*`) and adds a vector to each. An index projection then stores each chunk and its vector as its own search document. The search service's managed identity needs access to the embedding deployment.

## Layout and OCR

For scans, turn on image extraction in the indexer so pages and embedded images become normalized images, then run **OCR** on them and merge the text back into the content. For digital documents with structure, the **Document Layout** skill returns Markdown-like sections, so you can chunk by heading and keep each table whole instead of cutting it at a fixed length.

## Multimodal content

Diagrams and photos carry meaning that text extraction misses. You can:

- **extract** images from documents during cracking;
- **describe** them with a GenAI prompt skill, which calls a chat model to write a text description (verbalization), or embed them with a multimodal embedding model;
- **index** both the descriptions and references to the images, so a question about "the wiring for the pump relay" can find the right diagram.

Check the current documentation for which of these skills are generally available.

## Custom skills

When no built-in skill does what you need, write a **custom skill**. The **Web API skill** calls an HTTPS endpoint, usually an Azure Function. The service sends a batch of records as JSON (`{"values": [{"recordId": "...", "data": {...}}]}`), and your function returns the same record IDs with its outputs in `data`, plus any errors or warnings. Typical uses: look up a part number in an internal database, apply company-specific classification, or call Azure Content Understanding for fields a built-in skill can't extract.

## Inspecting and reusing enrichment

- **Debug sessions** in the Azure portal let you run a skillset on one document, inspect the enrichment tree, fix a mapping and try again.
- A **knowledge store** saves enriched output to Azure Storage as tables or files, for analysis outside search.
- The **enrichment cache** stores skill outputs, so when you change one skill, unchanged steps aren't rerun. This is incremental enrichment.

## Worked example

The engineering firm's skillset: the indexer extracts images; **OCR** reads scanned pages; **Document Layout** splits digital manuals by section and keeps tables whole; a **GenAI prompt** skill describes each diagram; **Text Split** catches any long section; the **embedding** skill vectorizes each chunk; and a **Web API** custom skill looks up each part number in the firm's parts database and adds the current part name. Each chunk lands in the index with its section heading, page and vector.

## Try it

1. In the Azure portal, open a search service with some PDFs in a connected blob container.
2. Use the **Import data (new)** wizard with vectorization to generate a data source, a skillset with split and embedding skills, an index and an indexer.
3. Open the generated skillset JSON and find the split and embedding skills and their contexts.
4. Start a **debug session** on one document and look at the enrichment tree.
5. Clean up: delete the indexer, skillset, index and data source if you don't need them.

## Exam tips

- "Scanned pages or images contain text" points to the **OCR** skill.
- "Chunk by headings and keep tables whole" points to the **Document Layout** skill.
- "Chunk and embed during indexing, embed queries automatically" means **integrated vectorization**: Text Split plus Azure OpenAI Embedding skill, plus a vectorizer.
- "Logic no built-in skill provides" points to a **custom Web API skill**, often an Azure Function.
- "Avoid re-running every skill after a small change" points to the **enrichment cache**.

## Key terms

- **Skillset**: the skills an indexer runs on each document.
- **Enrichment tree**: the in-memory document that skills read and add to.
- **Index projection**: a mapping that stores each chunk as its own search document.
- **Web API skill**: a custom skill that calls your own endpoint.
- **Debug session**: a portal tool to inspect and fix enrichment on one document.
