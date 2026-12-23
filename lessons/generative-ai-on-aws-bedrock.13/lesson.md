# Managed or customer-managed knowledge base: choosing in 2026

Ridgeway Gear wants its assistant to answer from five help documents today, and from a SharePoint site and a product wiki next year. When you open Amazon Bedrock > Knowledge Bases to create one, the first question is which type you want. That choice decides who runs the vector store, which features you get and how you are billed. Since both types use the same query APIs, it is a choice about operations and features, not about how your application code looks.

## Two types

A serviced apartment comes furnished, cleaned and maintained; you just move in. A house is yours to furnish and maintain, and you can change anything. Knowledge bases work the same way.

- **Managed Knowledge Base**: Bedrock runs ingestion, the datastore, embeddings and reranking for you. You point it at your data sources and query it.
- **Customer-managed knowledge base**: you choose and run the vector store, such as Amazon S3 Vectors, Amazon OpenSearch Serverless, Amazon Aurora PostgreSQL or Amazon Neptune Analytics, and you choose the embedding model, such as Titan Text Embeddings V2.

Both are queried with the same **Retrieve** and **RetrieveAndGenerate** APIs, so the code that asks questions is almost the same. The one difference is the name of the search settings block: `managedSearchConfiguration` for a managed knowledge base and `vectorSearchConfiguration` for a customer-managed one.

The two types are also created in different places. A Managed Knowledge Base is created in the Amazon Bedrock AgentCore console, under **Built-in tools > Knowledge Base**. A customer-managed knowledge base is created in the Amazon Bedrock console, under **Knowledge Bases**.

## Features only the managed type has

| Feature | What it does |
|---|---|
| Agentic retrieval | Breaks a complex question into sub-queries and retrieves iteratively |
| Built-in embeddings and reranking | No embedding model or reranker to choose or pay for separately |
| Smart parsing | Reads PDFs, Office files, images, audio and video |
| Connectors | Amazon S3, SharePoint, Confluence, Google Drive, OneDrive, a web crawler, a custom connector and more, such as Salesforce and Zendesk |
| Document-level permissions | Filters results by access control lists, so users only see what they may see |
| AgentCore Gateway integration | Exposes the knowledge base as a tool for agents |

## When customer-managed fits

Choose a customer-managed knowledge base when you need something only it gives you:

- **A specific vector database**, for example because your company already runs OpenSearch or Aurora PostgreSQL and wants one place for all vectors.
- **Direct access to the store**, to run your own queries or share the index with other systems.
- **Your own search strategy**, with your choice of parsing, chunking and embedding model.
- **Structured data**: natural language questions turned into SQL over Amazon Redshift.
- **GraphRAG** with Amazon Neptune Analytics, which follows relationships between entities.

## Cost shape

Prices change, so check the current Amazon Bedrock pricing page. The shape of the bill differs:

- **Managed**: billed mainly by the amount of data stored and the number of retrieval calls. Embeddings and reranking are built in.
- **Customer-managed**: you pay for the embedding model's tokens when you sync, plus whatever your vector store costs. Some stores bill by the hour even when nobody queries them. Amazon OpenSearch Serverless is the classic example: it bills for capacity while the collection exists. Amazon S3 Vectors bills mainly for storage and queries.

For a small project, an idle hourly store can cost more than all your model calls together, so match the store to the workload and delete what you don't use.

## AWS's recommendation

AWS now recommends the managed type for most new projects. A simple decision flow:

1. Do you need a specific vector database, direct access to it, structured data in Redshift or GraphRAG? Choose **customer-managed**.
2. Otherwise, choose **managed**.

Because the APIs are the same, an application written against one type can move to the other with a new knowledge base ID and a renamed search settings block.

## Worked example: the Ridgeway Gear help desk

The shop has five short documents in an S3 bucket today and plans to add SharePoint later. It has no existing vector database and no team to run one. Permissions will matter when staff-only documents arrive. Every point favours a **Managed Knowledge Base**: S3 now, the SharePoint connector later, document-level permissions when needed, and nothing to operate. If managed knowledge bases are not offered in your account or Region, the customer-managed path with Amazon S3 Vectors and Titan Text Embeddings V2 keeps idle costs low.

## Try it

1. In `us-east-1`, open the Amazon Bedrock AgentCore console, choose **Built-in tools > Knowledge Base**, then **Create Managed Knowledge Base**, and read the settings it asks for.
2. Cancel, then open the Amazon Bedrock console, choose **Knowledge Bases > Create**, and read the options for a knowledge base with a vector store.
3. For each type, note which data sources, parsing and chunking settings it offers.
4. Cancel both wizards before creating anything.

Nothing is created, so there is nothing to clean up. You build a real knowledge base in the next lab.

## Common mistakes

- Choosing customer-managed with OpenSearch Serverless for a tiny test and leaving it running, so it bills every hour.
- Expecting agentic retrieval, smart parsing or ACL filtering on a customer-managed knowledge base.
- Choosing a type for its query code; both use Retrieve and RetrieveAndGenerate.
- Copying a price from a blog post instead of the current pricing page.

## Key terms

- **Managed Knowledge Base**: a knowledge base where Bedrock runs ingestion, storage, embeddings and reranking.
- **Customer-managed knowledge base**: a knowledge base where you choose and run the vector store and embedding model.
- **Vector store**: a database that stores embeddings and finds the nearest ones.
- **Agentic retrieval**: retrieval that splits a question into sub-queries and searches iteratively.
- **ACL filtering**: returning only documents the user is allowed to see.
