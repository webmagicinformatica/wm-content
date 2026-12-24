# Lab: A pooled multi-tenant knowledge base on Amazon S3 Vectors with tenant filters

## Goal

Build one Amazon Bedrock knowledge base for two tenants (the **pool** model), store its vectors in **Amazon S3 Vectors**, and keep each tenant's answers to its own documents with a **metadata filter** on every `Retrieve` and `RetrieveAndGenerate` call. Then see what happens when the filter is missing, which is the risk of the pool model.

## Where and cost

- Your own AWS account: the Amazon Bedrock console and AWS CloudShell in us-east-1.
- About 35 minutes.
- Cost: a few cents. Embedding four tiny documents with Titan Text Embeddings V2, a handful of S3 Vectors queries and storage, and a few short Amazon Nova Lite answers. Delete the knowledge base and both buckets at the end.

## Before you start

- Watch the lessons "Architecting generative AI on AWS: multi-account Amazon Bedrock, RAG and agents", "Amazon Bedrock Knowledge Bases and vector stores on AWS" and "Multi-tenant SaaS architectures: silo, pool and bridge isolation".
- Sign in as your admin identity (not the root user: knowledge bases cannot be created as root) in **us-east-1**.

## Step 1: Upload two tenants' documents with metadata

In CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
B=sap-kb-docs-$ACCOUNT
aws s3 mb s3://$B
mkdir -p kb && cd kb
echo "Acme Corp support policy. Acme customers get a refund within 14 days. Acme support hours are 8:00 to 18:00 GMT." > acme-policy.txt
echo "Acme Corp shipping. Acme orders ship from the Leeds warehouse within 2 working days." > acme-shipping.txt
echo "Globex support policy. Globex customers get a refund within 30 days. Globex support is open 24 hours a day." > globex-policy.txt
echo "Globex shipping. Globex orders ship from the Austin warehouse the same day." > globex-shipping.txt
for F in acme-policy acme-shipping; do echo '{"metadataAttributes":{"tenant":"acme"}}' > $F.txt.metadata.json; done
for F in globex-policy globex-shipping; do echo '{"metadataAttributes":{"tenant":"globex"}}' > $F.txt.metadata.json; done
aws s3 cp . s3://$B/ --recursive
cd ..
```

Eight `upload:` lines print. Each `<file>.metadata.json` file attaches a `tenant` attribute to its document's chunks.

## Step 2: Create the knowledge base on S3 Vectors

1. Open **Amazon Bedrock > Knowledge Bases** and choose **Create > Knowledge Base with vector store**.
2. Name: `sap-tenants-kb`. IAM permissions: **Create and use a new service role**. Data source: **Amazon S3**. Choose **Next**.
3. Data source name: `tenant-docs`. S3 URI: **Browse S3** and choose `sap-kb-docs-...`. Keep the default parsing and chunking. Choose **Next**.
4. Embeddings model: **Titan Text Embeddings V2**. Vector store: **Quick create a new vector store**, then **Amazon S3 Vectors**. Choose **Next**.
5. Choose **Create Knowledge Base** and wait until it is ready.
6. In **Data source**, select `tenant-docs` and choose **Sync**. Wait until the sync completes: 4 files added, 0 failed.
7. Copy the **Knowledge Base ID** from the overview.

S3 Vectors stores and queries vectors in a vector bucket at a low cost per GB and per query, with no cluster to run. That suits large, rarely queried or cost-sensitive RAG data; for very low latency and high query rates, OpenSearch Serverless or Aurora PostgreSQL with pgvector are the usual choices.

Console labels change from time to time; if yours differ, follow the current Knowledge Bases documentation.

## Step 3: Retrieve with and without the tenant filter

```bash
KB=<knowledge-base-id>
Q='{"text":"What is the refund period?"}'
echo "--- acme only"
aws bedrock-agent-runtime retrieve --knowledge-base-id $KB --retrieval-query "$Q" \
  --retrieval-configuration '{"vectorSearchConfiguration":{"numberOfResults":3,"filter":{"equals":{"key":"tenant","value":"acme"}}}}' \
  --query 'retrievalResults[].[metadata.tenant,content.text]' --output text
echo "--- no filter"
aws bedrock-agent-runtime retrieve --knowledge-base-id $KB --retrieval-query "$Q" \
  --retrieval-configuration '{"vectorSearchConfiguration":{"numberOfResults":3}}' \
  --query 'retrievalResults[].[metadata.tenant,content.text]' --output text
```

- With the filter, every chunk is tagged `acme`.
- Without it, Globex chunks come back too. In a pooled design, a missing filter is a data leak between tenants.

## Step 4: Generate an answer for each tenant

```bash
MODEL=arn:aws:bedrock:us-east-1:$ACCOUNT:inference-profile/us.amazon.nova-lite-v1:0
for T in acme globex; do
  CFG="{\"type\":\"KNOWLEDGE_BASE\",\"knowledgeBaseConfiguration\":{\"knowledgeBaseId\":\"$KB\",\"modelArn\":\"$MODEL\",
   \"retrievalConfiguration\":{\"vectorSearchConfiguration\":{\"filter\":{\"equals\":{\"key\":\"tenant\",\"value\":\"$T\"}}}}}}"
  echo "$T: $(aws bedrock-agent-runtime retrieve-and-generate --input '{"text":"How many days do I have to ask for a refund, and when is support open?"}' \
    --retrieve-and-generate-configuration "$CFG" --query output.text --output text)"
done
```

- `acme` answers 14 days and 8:00 to 18:00 GMT.
- `globex` answers 30 days and 24 hours a day.

The same question gets each tenant's own facts because the filter is applied at retrieval, before the model sees anything.

## Step 5: Decide where the filter must live

Read your two runs and decide, as an architect, how to make the filter impossible to forget:

- **Pool (this lab):** one knowledge base; the application adds the tenant filter from the caller's verified identity (for example a claim in the user's token), never from the request body. Cheapest and simplest to run; isolation depends on code.
- **Bridge:** one knowledge base per tenant tier, or one data source per tenant, with IAM policies that allow `bedrock:Retrieve` only on that tenant's knowledge base ARN.
- **Silo:** one knowledge base (and vector index) per tenant, or one account per tenant. Strongest isolation and per-tenant cost reporting, highest operational overhead.

## Check your work

- Filtered retrieval returns only the chosen tenant's chunks; unfiltered retrieval mixes tenants.
- The generated answers give 14 days for Acme and 30 days for Globex.
- You can say which isolation model you would choose for a regulated customer and why.

## Clean up

1. **Amazon Bedrock > Knowledge Bases**: select `sap-tenants-kb`, choose **Delete**, choose to delete the vector store data as well, type `delete` and confirm.
2. **Amazon S3 > Vector buckets**: if the vector bucket created for the knowledge base is still there, delete its index, then the bucket.
3. In CloudShell: `aws s3 rb s3://$B --force` and `rm -r kb`.
4. Optionally, in **IAM > Roles**, delete the role whose name starts with `AmazonBedrockExecutionRoleForKnowledgeBase`.

## Troubleshooting

- **Retrieval returns nothing:** the sync has not finished, or it failed; open the data source's sync history.
- **The filter returns nothing:** the metadata file names must be the document name plus `.metadata.json`, and you must sync after uploading them.
- **`ValidationException` on the model ARN:** Amazon Nova models in us-east-1 are called through the `us.` inference profile; check the ID in **Bedrock > Inference profiles** and use another low-cost text model there if Nova Lite is not listed.
- **`AccessDeniedException` on `retrieve-and-generate`:** you are using the root user, or your identity lacks `bedrock:RetrieveAndGenerate` and `bedrock:InvokeModel`.
