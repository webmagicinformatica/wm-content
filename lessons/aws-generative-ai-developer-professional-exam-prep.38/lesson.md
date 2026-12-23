# Fine-grained data access for RAG: Lake Formation, metadata filters and multi-tenant isolation

An HR assistant and a sales assistant share one knowledge base to save money. A salesperson asks "What is the salary band for my role?" and gets a chunk from a confidential HR spreadsheet, with names. The model did exactly what RAG asks: it answered from the most relevant text it was given. The mistake was in retrieval. A vector index has no idea who is asking, so **access control must be added to every retrieval**.

## The risk

Semantic search returns whatever is closest in meaning. If documents for every team, customer or clearance level live in one index and nothing narrows the search, any user can receive any chunk. In a SaaS product this is a **cross-tenant data leak**, one of the most serious failures a multi-tenant application can have. Prompt instructions such as "only use documents for this user" do not fix it: the model can't un-see text it was given.

## Metadata filters from the caller's identity

Tag every document with access attributes when you ingest it, for example in an Amazon Bedrock knowledge base `.metadata.json` file:

```json
{"metadataAttributes": {"tenant_id": "acme", "department": "sales", "clearance": 2}}
```

Then add a filter to **every** Retrieve or RetrieveAndGenerate call. Build it on the server from the **authenticated identity** (for example the claims in an Amazon Cognito token), never from anything the user types.

```python
import boto3

agent_rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

def retrieve_for_user(question, claims):
    user_filter = {"andAll": [
        {"equals": {"key": "tenant_id", "value": claims["custom:tenant_id"]}},
        {"equals": {"key": "department", "value": claims["custom:department"]}},
        {"lessThanOrEquals": {"key": "clearance", "value": int(claims["custom:clearance"])}},
    ]}
    return agent_rt.retrieve(
        knowledgeBaseId="<knowledge-base-id>",
        retrievalQuery={"text": question},
        retrievalConfiguration={"vectorSearchConfiguration": {
            "numberOfResults": 5, "filter": user_filter}},
    )
```

The filter is applied inside the vector search, so chunks the user may not see are never returned. Put this function behind your own API so no client can call the knowledge base without it. Make missing metadata **fail closed**: a document without a tenant attribute should match nobody, and ingestion should alert on such files.

## Separate stores or one shared index

| Design | Isolation | Cost and effort | Fits |
|---|---|---|---|
| **One knowledge base or index per tenant** (silo) | Strongest: separate resources, separate IAM permissions | Higher: more resources to create, sync and monitor | Few large or regulated tenants |
| **One shared index with tenant filters** (pool) | Logical: depends on every query applying the filter | Lower: one pipeline | Many small tenants |

Many teams mix them: a shared index for small customers and dedicated knowledge bases for regulated ones. With silos, IAM can grant each tenant's role `bedrock:Retrieve` on its own knowledge base ARN only, so a bug in filter code cannot reach another tenant's data.

## Structured data: AWS Lake Formation

GenAI applications also read **tables**: an agent that writes SQL, or a knowledge base that answers from Amazon Redshift. **AWS Lake Formation** governs data lake tables registered in the AWS Glue Data Catalog:

- **Column-level** permissions hide columns such as salary or national ID.
- **Row-level** permissions with data filters return only matching rows, for example `region = 'south'`.
- The role the application or agent uses gets only these grants, so the query engine enforces them, whatever SQL the model writes.

## Isolate the environment and watch access

- **IAM policies** scope each application role to the knowledge bases, buckets and tables it needs.
- **VPC endpoints** for `bedrock-agent-runtime` keep retrieval traffic private, and an endpoint policy can limit which roles may call Retrieve.
- **Amazon CloudWatch** dashboards and alarms, fed by application logs that record user, tenant and filter for each retrieval, show unusual access; AWS CloudTrail data events can record knowledge base retrieval calls.

## Test the rules

Access rules need tests like any other code. Create test users for each role and tenant, ask the same questions as each, and assert on the **source documents** returned, not only the answer text. Include negative tests ("a sales user asks for salary data") and run them in your pipeline whenever filters, metadata or ingestion change.

## Exam tips

- "Users must only see documents for their department or tenant" points to **metadata filters built from the authenticated identity** on every retrieval.
- "Strongest isolation between customers" points to **a separate knowledge base or index per tenant**.
- "Hide columns or rows in data lake tables" points to **AWS Lake Formation**.
- A prompt instruction is **not** an access control.

## Key terms

- **Multi-tenant**: one application serving several customers (tenants) whose data must stay separate.
- **Metadata filter**: a condition on document attributes applied during vector search.
- **Silo and pool**: a dedicated resource per tenant versus a shared resource with logical separation.
- **Data filter**: a Lake Formation rule that limits rows and columns.
