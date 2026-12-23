# Lab: Build a knowledge base on Amazon S3 Vectors and query it

**Goal:** build a small Amazon Bedrock knowledge base from three documents, see what retrieval returns on its own, get a generated answer with citations, and narrow the search with a metadata filter, in the console and from the CLI.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. Embedding three small files with Amazon Titan Text Embeddings V2, storing the vectors in Amazon S3 Vectors and a few test questions cost cents; check the current Amazon Bedrock and Amazon S3 pricing pages. You delete everything at the end.

**Before you start:**

- Sign in as your admin user (not root) and set the console Region to **US East (N. Virginia)**.
- Choose a **generation model that Knowledge Bases supports**. Amazon Nova 2 Lite is not supported for Knowledge Bases, so pick a low-cost supported model such as an **Amazon Nova Lite** or **Nova Micro** (first generation) model or a **Claude Haiku** model. Check the Knowledge Bases supported-models page in the current Amazon Bedrock documentation. Anthropic models ask for use-case details once, the first time you use them.

## 1. Create the bucket and the documents

1. Open **Amazon S3 > General purpose buckets > Create bucket**.
   - **Bucket name:** `genai-lab-kb-` followed by a few digits of your own, for example `genai-lab-kb-4821`
   - Keep the other defaults and choose **Create bucket**.
2. Open **AWS CloudShell** from the console toolbar and create the three documents and their metadata files (replace the digits in the bucket name with yours):

```bash
export BUCKET="genai-lab-kb-4821"
mkdir kb-docs && cd kb-docs

echo "Holiday policy. Employees get 24 days of paid holiday per year. Up to 5 unused days can be carried into the next year. For questions, contact the HR team." > holiday-policy.txt
echo "Expense policy. Submit expense claims within 30 days with a receipt. Meals while travelling are paid up to the daily limit. For questions, contact the Finance team." > expense-policy.txt
echo "IT help. To reset your password, open the self-service portal and choose Forgot password. For a new laptop, raise a ticket. For questions, contact the IT service desk." > it-help.txt

echo '{"metadataAttributes": {"department": "HR"}}' > holiday-policy.txt.metadata.json
echo '{"metadataAttributes": {"department": "Finance"}}' > expense-policy.txt.metadata.json
echo '{"metadataAttributes": {"department": "IT"}}' > it-help.txt.metadata.json

aws s3 cp . "s3://$BUCKET/" --recursive
cd ..
```

Expect six `upload:` lines. Each metadata file has the document's full name plus `.metadata.json`, which is how the knowledge base links them.

## 2. Create the knowledge base

1. Open **Amazon Bedrock > Knowledge Bases** (under **Build** in the left menu).
2. Choose **Create** > **Knowledge Base with vector store**.
3. On **Provide Knowledge Base details**:
   - **Knowledge Base name:** `genai-lab-kb`
   - **IAM permissions:** **Create and use a new service role**
   - **Data source:** **Amazon S3**. Choose **Next**.
4. On **Configure data source**:
   - **Data source name:** `company-docs`
   - **S3 URI:** choose **Browse S3** and select your bucket.
   - Keep the default parsing and **Default chunking**. Choose **Next**.
5. On **Configure data storage and processing**:
   - **Embeddings model:** **Titan Text Embeddings V2**
   - **Vector store:** **Quick create a new vector store**, then **Amazon S3 Vectors**. Choose **Next**.
6. Review and choose **Create Knowledge Base**. Creation takes a minute or two.

Console labels change from time to time; if yours differ, check the current Knowledge Bases documentation.

## 3. Sync the data source

1. On the knowledge base page, in **Data source**, select `company-docs` and choose **Sync**.
2. Wait until the sync status shows completed (refresh after a minute). Open the data source and check the sync history: **3** source files added, **0** failed. Metadata files are not counted as documents.

## 4. Test retrieval, then generation

1. Choose **Test Knowledge Base** to open the test pane.
2. Turn **off** **Generate responses**. Type `Who do I contact for questions?` and run it.
   - Expect chunks from all three files, each with a score and its source file. Every document has a contact line, so all three match.
3. Ask `How do I reset my password?`. The top chunk should come from `it-help.txt`.
4. Turn **on** **Generate responses**, choose **Select model** and pick the supported low-cost model from **Before you start**. Ask `How many unused holiday days can I carry over?`
   - Expect an answer of 5 days with a citation marker. Open the citation (**Show source details**) and confirm it points to `holiday-policy.txt`.

## 5. Filter by metadata, then retrieve from the CLI

1. Turn **off** **Generate responses** again and open the test pane **Configurations**.
2. Under **Filters**, add a metadata filter: **Key** `department`, **Operator** `=`, **Value** `IT`.
3. Ask `Who do I contact for questions?` again. Now only chunks from `it-help.txt` come back.
4. Copy the **Knowledge Base ID** from the knowledge base overview. In CloudShell, run the same filtered retrieval:

```bash
export KB_ID="<knowledge-base-id>"
aws bedrock-agent-runtime retrieve \
  --knowledge-base-id "$KB_ID" \
  --retrieval-query '{"text": "Who do I contact for questions?"}' \
  --retrieval-configuration '{"vectorSearchConfiguration": {"numberOfResults": 3, "filter": {"equals": {"key": "department", "value": "IT"}}}}'
```

Expect JSON with a `retrievalResults` list. Each result has `content.text`, a `score`, a `location` with the S3 URI of `it-help.txt`, and `metadata` that includes `"department": "IT"`. Run it once more without the `filter` part to see all three files return.

## Check your work

- Retrieval for the password question returns chunks from `it-help.txt`.
- The generated holiday answer cites `holiday-policy.txt`.
- The filtered query, in the console and the CLI, returns only IT chunks.

## Clean up

Nothing from this lab is needed later.

1. In **Amazon Bedrock > Knowledge Bases**, select `genai-lab-kb` and choose **Delete**. When asked, choose to delete the vector store data as well, type `delete` and confirm.
2. Open **Amazon S3 > Vector buckets**. If a vector bucket created for the knowledge base is still there, open it, delete its index, then delete the bucket.
3. Open **Amazon S3 > General purpose buckets**, select your `genai-lab-kb-` bucket, choose **Empty** and confirm, then **Delete** it. CLI fallback: `aws s3 rb "s3://$BUCKET" --force`.
4. Optionally, in **IAM > Roles**, delete the service role whose name starts with `AmazonBedrockExecutionRoleForKnowledgeBase`, and in CloudShell run `rm -r kb-docs`.
