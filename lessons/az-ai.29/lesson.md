# Foundry IQ (Azure AI Search): indexes, indexers, data sources and ingestion

An insurance company keeps twenty thousand policy documents as PDFs in Azure Blob Storage, and new ones arrive every day. A support assistant should answer questions from them, with citations. Before any model can use those documents, they need to be in a search index: split into fields, searchable by words and by meaning, and kept up to date. This is the job of **Foundry IQ (Azure AI Search)**, the current name for the service that used to be called Azure AI Search.

## Two ways to use the service

- **Classic search**: you design an **index**, load content into it, and send queries to it. You control every field and every query.
- **Agentic retrieval**: you create a **knowledge base** made of one or more **knowledge sources** (an existing index, or content such as blob storage). The service plans subqueries, runs them and returns merged results with references, which suits agents.

Both rest on the same foundation: an index with well-designed fields. This lesson focuses on that foundation.

## The index

An index is a collection of **documents** (JSON objects) that share a **schema**. Each field has a name, a type and attributes:

| Attribute | What it allows |
|---|---|
| **searchable** | full-text search over the field's words |
| **filterable** | exact filters such as `category eq 'motor'` |
| **retrievable** | the field is returned in results |
| **sortable** | ordering results by the field |
| **facetable** | counts per value, for filter menus |

Every index needs exactly one **key field**, a string that identifies each document. Attributes cost storage, so set only what each field needs: a long text field is searchable and retrievable, but rarely sortable.

A **vector field** holds an embedding, a list of numbers that represents meaning. It is a collection of single-precision numbers with a fixed number of **dimensions** that must match your embedding model (for example 1,536 for text-embedding-3-small). It points to a **vector profile**, which names the search algorithm:

- **HNSW** (Hierarchical Navigable Small World): an approximate nearest-neighbour graph. Fast at scale, the usual choice.
- **Exhaustive KNN**: compares the query with every vector. Exact but slower; useful for small indexes or to measure how close HNSW gets.

```python
from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SimpleField, SearchableField, SearchField, SearchFieldDataType,
    VectorSearch, HnswAlgorithmConfiguration, VectorSearchProfile)

fields = [
    SimpleField(name="id", type=SearchFieldDataType.String, key=True),
    SearchableField(name="title", type=SearchFieldDataType.String),
    SearchableField(name="content", type=SearchFieldDataType.String),
    SimpleField(name="category", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SearchField(name="content_vector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True, vector_search_dimensions=1536, vector_search_profile_name="vprofile"),
]
vector_search = VectorSearch(
    algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
    profiles=[VectorSearchProfile(name="vprofile", algorithm_configuration_name="hnsw")])
SearchIndexClient("https://my-search.search.windows.net", DefaultAzureCredential()).create_or_update_index(
    SearchIndex(name="policies", fields=fields, vector_search=vector_search))
```

## Getting content in: push or pull

**Push model.** Your code sends JSON documents to the index with the SDK or REST API, for example `SearchClient.upload_documents(docs)`. You decide when and what to send, from any source, and you can embed text yourself first. Use it when content lives somewhere an indexer can't reach, or when you need full control.

**Pull model.** An **indexer** reads a **data source** and writes to the index for you. Data sources include Azure Blob Storage, Azure Cosmos DB, Azure SQL Database and SharePoint, among others (check the current list). An indexer can:

- run on a **schedule**, such as every hour;
- use **change tracking** to pick up only new and changed items, and detect deletions where the source supports it;
- **crack** files: open PDFs, Office files and others and extract their text;
- run a **skillset** to enrich content, such as OCR, chunking and embeddings, then map the outputs to index fields.

## Documents, images, audio and video

Text documents can be cracked and enriched during indexing. For scanned pages, images, audio and video, you have two options: let the indexer's skillset do OCR and description, or convert files to clean Markdown with **Azure Content Understanding** first and push the result. Content Understanding handles layout, tables and figures in documents, and transcripts and segments in audio and video.

## Tiers and pricing

Use **Free** for learning (one per subscription, small limits). Use **Basic** or **Standard** for production. Tiers differ in the number of indexes, storage, replicas, partitions and vector index size. Check the current pricing page and service limits before you size a service; don't plan from memory.

## Permissions

Use Microsoft Entra ID roles instead of API keys:

- **Search Service Contributor**: create and manage indexes, indexers and data sources.
- **Search Index Data Contributor**: upload, change and delete documents.
- **Search Index Data Reader**: run queries.

When different users may see different documents, add **document-level access control**: store who may see each document (for example group IDs in a filterable field, or permission metadata from the source) and filter every query by the caller's identity. Check the current documentation for the built-in options.

## Worked example

The insurance company creates a `policies` index with `id`, `title`, `content`, a filterable `category` and a 1,536-dimension `content_vector` on HNSW. An indexer reads the blob container every hour, cracks each PDF, and a skillset splits and embeds the text. A small claims team keeps its notes in an internal system, so a nightly job pushes those notes as JSON into the same index. The assistant's identity has only Search Index Data Reader.

## Try it

1. Create a search service on the Free tier and give yourself Search Service Contributor and Search Index Data Contributor.
2. Run the index code above with your service URL, then upload two documents with `SearchClient.upload_documents`.
3. In the Azure portal, open the index and check the document count and the field attributes.
4. Clean up: delete the index, or the whole search service if you created it only for this.

## Exam tips

- "Index content from Azure Blob Storage on a schedule and pick up changes" points to an **indexer** with a data source and change tracking.
- "Content comes from a system no indexer supports" points to the **push** model.
- "Allow filtering by category" means the field must be **filterable**; "show counts per value" means **facetable**.
- The vector field's **dimensions** must match the embedding model; HNSW is approximate, exhaustive KNN is exact.
- "The app should only query" points to **Search Index Data Reader**.

## Key terms

- **Index**: a set of documents with a schema of typed fields.
- **Indexer**: a crawler that pulls from a data source into an index.
- **Data source**: the connection an indexer reads from.
- **Vector profile**: the settings that tie a vector field to an algorithm such as HNSW.
- **Change tracking**: detecting new, changed and deleted items so only those are reindexed.
