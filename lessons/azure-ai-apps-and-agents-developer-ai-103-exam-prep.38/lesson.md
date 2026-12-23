# Connecting retrieval to workflows and agent tools

The bike shop now has a well-built `bikes-kb` index. Two teams want to use it. The support team wants an **agent** that answers customers and decides for itself when to look something up. The operations team has a **workflow**: every night it reads new warranty claims and needs the matching policy text for each one. Same knowledge, two very different callers. Foundry IQ (Azure AI Search) gives you three ways to connect them.

## Option 1: a Foundry IQ knowledge base

A **knowledge base** groups one or more **knowledge sources**:

- an existing **search index**, such as `bikes-kb`;
- content the service indexes for you, such as **Azure Blob Storage** or **OneLake**;
- remote sources queried at question time, such as **SharePoint** or the **web**.

Querying a knowledge base uses **agentic retrieval**. Given a question (and optionally the chat history), the service:

1. **plans** smaller subqueries, for example "e-bike battery warranty" and "service turnaround" from one long question;
2. runs them **in parallel** across the right sources, as keyword, vector or hybrid queries;
3. **reranks** each result set with the semantic ranker;
4. returns merged grounding content with **references** for citations, and an activity log of what it did. It can also synthesise an answer.

**Retrieval reasoning effort** controls how much planning happens. **Minimal** skips model-based planning and searches the sources directly, which is fastest and cheapest. **Low** and **medium** use a model to plan subqueries and choose sources, which helps with complex, multi-part questions at the cost of latency and tokens. Set the effort explicitly rather than assuming a default, and check the current documentation for what each level includes.

### Connecting a knowledge base to an agent

In the Foundry portal, add the knowledge base to a prompt agent as a **knowledge tool** (Foundry IQ). The knowledge base is exposed to the agent through an **MCP** endpoint, so the agent calls it like any other tool and receives passages with references. The project's **managed identity** must be able to read the index: give it **Search Index Data Reader** on the search service. A 403 from a knowledge tool is almost always this role.

## Option 2: the Azure AI Search tool

For one existing index and full control of the query, add the **Azure AI Search tool** to the agent. You choose:

- the **index** and the project connection to the search service;
- the **query type**: simple (keyword), vector, hybrid, semantic, or vector and hybrid combined with semantic;
- how many results to return and an optional filter.

For keyless access, the tool uses the system-assigned managed identity of the **Foundry account**, which needs **Search Index Data Contributor** and **Search Service Contributor** on the search service.

There is no query planning: the agent's question goes to the index as one query. It is simpler and more predictable, and suits a single, well-designed index.

## Option 3: retrieval in your own code

A workflow step doesn't need an agent. It can call the knowledge base's **retrieve** action through the REST API or SDK, or query the index directly with `SearchClient`, then pass the results into the next step:

```python
# search, openai and VectorizedQuery are set up as in compare.py
def policy_for(claim_text):
    vector = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=claim_text).data[0].embedding
    results = search.search(
        search_text=claim_text,
        vector_queries=[VectorizedQuery(vector=vector, k_nearest_neighbors=3, fields="content_vector")],
        query_type="semantic", semantic_configuration_name="default",
        select=["title", "content"], top=3)
    return "\n".join(f"[{r['title']}] {r['content']}" for r in results)

for claim in new_claims:
    decision = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"],
        instructions="Decide if the claim is covered. Use only the policy text. Cite titles.",
        input=f"Policy:\n{policy_for(claim)}\n\nClaim:\n{claim}")
```

This is the most control: you decide the query, the filters, the number of chunks and exactly how they reach the model. In Microsoft Agent Framework, the same function can be an executor in a workflow or a function tool on an agent.

## Choosing

| Need | Use |
|---|---|
| Agent, several sources, complex questions, citations | **Knowledge base** as a knowledge tool |
| Agent, one index, a fixed query type | **Azure AI Search tool** |
| A workflow step, batch job or custom app logic | **Retrieve API** or **SearchClient** in code |
| Fastest, cheapest knowledge base calls | **Minimal** reasoning effort |

## Permissions flow through

Retrieval must only return what the **user** may see, not everything the agent's identity can read.

- Store access information on each chunk (for example a filterable field of group IDs) and **filter** every query by the caller's groups.
- Use document-level access features where the source supports them; remote SharePoint sources can query with the user's own identity.
- Give identities that only query, such as the project identity behind a knowledge base or your own code, **Search Index Data Reader**, not a contributor role.

Check the current documentation for the document-level security options each source type supports.

## Worked example

The support agent gets a knowledge base with two sources: `bikes-kb` and a SharePoint library of supplier bulletins. A customer asks: "My e-bike battery died after 18 months, is it covered, and how long would a repair take?" With low reasoning effort, the knowledge base plans two subqueries, searches both sources, reranks and returns passages from **E-bike batteries** and **Servicing** with references; the agent answers and cites both. The nightly workflow calls `policy_for` for each claim and writes the decision and citations to the claims system. Both identities hold only Search Index Data Reader.

## Try it

1. Using your `bikes-kb` index and `SEARCH_ENDPOINT`, wrap the hybrid semantic query from `compare.py` in a `policy_for` function like the one above.
2. Pass its output to a Responses API call with instructions to cite titles, and try a two-part question.
3. In the Foundry portal, open an agent and look at the knowledge options to see where a Foundry IQ knowledge base or the Azure AI Search tool is added.
4. Nothing new was created in Azure; delete the script if you don't need it.

## Exam tips

- "Agent answers complex questions across several sources, with citations" points to a **Foundry IQ knowledge base** with **agentic retrieval**.
- "Knowledge tool returns 403" points to the project managed identity missing **Search Index Data Reader**.
- "Lowest latency and cost from a knowledge base" points to **minimal** retrieval reasoning effort.
- "Agent should query one index as hybrid with semantic ranking" points to the **Azure AI Search tool**.
- "Users must see only documents they're allowed to" points to **security filters** or document-level access control.

## Key terms

- **Knowledge base**: a Foundry IQ object that groups knowledge sources for agentic retrieval.
- **Knowledge source**: an index or content location a knowledge base searches.
- **Agentic retrieval**: query planning, parallel subqueries, reranking and merged results with references.
- **Retrieval reasoning effort**: how much model-based planning a retrieval uses.
- **Security filter**: a query filter that limits results to what the caller may see.
