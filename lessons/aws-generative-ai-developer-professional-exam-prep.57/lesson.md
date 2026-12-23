# Domain review: FM integration, data and implementation (domains 1 and 2)

Domain 1 (Foundation Model Integration, Data Management, and Compliance, 31 percent) and Domain 2 (Implementation and Integration, 26 percent) together make up more than half of the scored content. This review is a checklist: for each area, the decision the exam expects you to make and the trap that catches people. If an item feels unfamiliar, go back to that topic before your next mock test.

## Domain 1 checklist

**Designing solutions and selecting models**

- Start from requirements: quality, latency, cost, context length, modality, Region and data residency.
- Compare candidates with **Amazon Bedrock evaluations** on your own data, not on reputation.
- Use the **Converse API** so switching models is a change of model ID, not a rewrite.
- Keep model IDs and prompt versions in **configuration** (for example AWS AppConfig), so you can switch or roll back without a deployment.

**Resilience and model switching**

- **Cross-Region inference profiles** spread load across Regions: geographic profiles (such as `us.` or `eu.`) keep data in that geography; global profiles route to any commercial Region.
- Handle throttling with **retries and exponential backoff**, and plan a **fallback model** for outages.
- Track the **model lifecycle**: Active, Legacy, End-of-Life. Test the replacement with evaluations before the deadline.

**Data validation and multimodal processing**

- Validate data before it reaches a model or an index: **AWS Glue Data Quality** rules, Lambda checks for empty files, duplicates and missing metadata.
- Visually rich documents, images, audio and video: **Amazon Bedrock Data Automation**; scanned forms and tables: **Amazon Textract**; speech: **Amazon Transcribe**.

**Vector stores and embeddings**

- Managed RAG: **Amazon Bedrock Knowledge Bases** with stores such as OpenSearch Serverless, Aurora PostgreSQL (pgvector), Neptune Analytics (GraphRAG) or **Amazon S3 Vectors** (lowest cost at very large scale, semantic search only).
- Embeddings: Amazon Titan Text Embeddings V2 (1,024, 512 or 256 dimensions), Amazon Nova Multimodal Embeddings for mixed media, or Cohere Embed.
- Metadata in `.metadata.json` files enables **filtering** at query time, for example by department or date.

**Chunking, search and query handling**

- Chunking strategies: default, fixed-size (size and overlap), **hierarchical** (search small child chunks, return the larger parent), **semantic** (split by meaning, costs model calls), none (you pre-chunk), or a custom Lambda transformation.
- **Hybrid search** combines keyword and semantic search for supported stores such as OpenSearch: good for product codes and exact terms.
- **Reranking** (Amazon Rerank or Cohere Rerank) reorders retrieved chunks by relevance before generation.
- **Query decomposition** splits complex questions into sub-queries.

## Domain 2 checklist

**Prompts and Flows**

- **Amazon Bedrock Prompt Management**: templates with `{{variables}}`, model and inference settings, immutable **versions**.
- **Amazon Bedrock Flows**: low-code chains of prompts, knowledge bases, conditions, Lambda functions and iterators, with versions and aliases.

**Agents, tools and MCP**

- Tool use in Converse: you define tools in `toolConfig`; the model returns `stopReason: "tool_use"` with a `toolUse` block; **your code runs the tool** and replies with a `toolResult`.
- **Amazon Bedrock AgentCore**: Runtime, Memory, Gateway (APIs and Lambda functions as MCP tools), Identity, Observability, Policy and Evaluations. **Strands Agents** is the open-source SDK. Agents Classic is closed to new customers.
- **MCP** (Model Context Protocol) standardises how agents discover and call tools.

**Deployment options**

- Bedrock on-demand, batch (about half the price for supported models, asynchronous), service tiers, Provisioned Throughput; SageMaker AI endpoints for models and containers you control; Custom Model Import for customised open-weight models.

**Enterprise integration and APIs**

- Front models with **Amazon API Gateway** and **AWS Lambda**; stream with `ConverseStream`; use **Step Functions** for long workflows and **Amazon EventBridge** or Amazon SQS for event-driven and asynchronous work.
- Private access with **AWS PrivateLink** endpoints; authentication with IAM or, for the OpenAI-compatible endpoints, Bedrock API keys (short-term keys preferred).

**Developer tools**

- **Kiro** (IDE and CLI, spec-driven development) is AWS's current path for AI-assisted development; Amazon Q Developer IDE plugins and paid subscriptions reach end of support on 30 April 2027.

## The traps

| Trap | Remember |
|---|---|
| "The model forgot the last message" | **Converse is stateless**: send the full conversation history every call, or use a memory service |
| Different embedding model for queries | Queries and documents must use the **same embedding model** |
| Changing the embedding model | You must **re-embed everything** (a new index or knowledge base) |
| Agent calls the same tool forever | Set a **maximum iterations** limit and tool timeouts |
| Structured output breaks | Use **structured outputs** with a JSON schema (`additionalProperties: false`) |

## Worked example

```python
messages = []
for user_text in ["My order 1234 is late.", "Can you check it again?"]:
    messages.append({"role": "user", "content": [{"text": user_text}]})
    reply = client.converse(modelId=MODEL_ID, messages=messages)
    messages.append(reply["output"]["message"])   # keep the assistant turn
```

Without the two `append` calls, the second request would arrive with no idea which order "it" means.

## Exam tips

- Look for the **deciding phrase**: least overhead, full control, data must stay in the EU, lowest cost at scale.
- **Geographic** cross-Region profiles for residency; **global** for the widest capacity.
- Wrong retrieval for exact codes: **hybrid search**; right documents in the wrong order: **reranking**.
- The application, not the model, **executes tools**.
- Compensatory scoring means Domains 1 and 2 decide most of your result: review them first.

## Key terms

- **Inference profile**: a resource that routes requests for a model across Regions.
- **Hierarchical chunking**: small chunks for search, parent chunks for context.
- **Stateless API**: each request carries everything the model needs.
