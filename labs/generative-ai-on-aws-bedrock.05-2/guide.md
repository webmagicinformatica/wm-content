# Lab: Query the knowledge base from Python with filters and citations

**Goal:** Call your knowledge base from code: get scored chunks with Retrieve, narrow them with a metadata filter, and get a cited answer and a follow-up with Retrieve plus Converse.

**Where and cost:** Your own AWS account, in AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes. A handful of queries cost cents.

## Before you start

Continue with the `ridgeway-help` knowledge base from the previous lab. Copy its **Knowledge base ID** from its page, or list it in CloudShell with `aws bedrock-agent list-knowledge-bases --query 'knowledgeBaseSummaries[].[name,knowledgeBaseId]' --output text`.

## Step 1: Retrieve scored chunks

1. Open **CloudShell** and set the ID for this session (replace the example):

   ```bash
   export KB_ID=AB12CD34EF
   ```

   If you took the customer-managed path in the previous lab, also run `export KB_SEARCH=vectorSearchConfiguration`. A Managed Knowledge Base takes its search settings in `managedSearchConfiguration`, and a customer-managed one in `vectorSearchConfiguration`; the script reads which one to use.

2. Create `kb_retrieve.py`:

   ```python
   import os
   import sys
   import boto3

   client = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
   question = "Can I return worn boots?"
   search = {"numberOfResults": 4}

   if len(sys.argv) > 1 and sys.argv[1] == "--returns-only":
       search["filter"] = {"equals": {"key": "category", "value": "returns"}}

   # managedSearchConfiguration for a Managed Knowledge Base, vectorSearchConfiguration for customer-managed
   config = {os.environ.get("KB_SEARCH", "managedSearchConfiguration"): search}

   response = client.retrieve(knowledgeBaseId=os.environ["KB_ID"],
                              retrievalQuery={"text": question},
                              retrievalConfiguration=config)
   for result in response["retrievalResults"]:
       uri = result["location"].get("s3Location", {}).get("uri", "unknown source")
       print(round(result.get("score", 0), 3), uri)
       print("   ", result["content"]["text"][:100])
   ```

3. Run `python3 kb_retrieve.py`. You get up to four chunks, each with a score and the S3 location of its document. Returns and warranty should score highest.

## Step 2: Add a metadata filter

1. Run `python3 kb_retrieve.py --returns-only`.
2. Now only chunks from `returns.txt` come back, because the filter keeps documents whose `category` metadata equals `returns`.
3. If the filtered run returns nothing, the metadata wasn't applied: check that each file is named like `returns.txt.metadata.json` and sits next to its document, then sync the data source again. On the customer-managed path you can also rewrite the files in the short form `{"metadataAttributes": {"category": "returns"}}` and sync again.

Filters also support `in`, `greaterThan` and combinations with `andAll` and `orAll`, for example to keep only documents updated after a given year.

## Step 3: Get a cited answer with Retrieve and Converse

1. Create `kb_answer.py`:

   ```python
   import os
   import boto3

   kb = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
   model = boto3.client("bedrock-runtime", region_name="us-east-1")
   # managedSearchConfiguration for a Managed Knowledge Base, vectorSearchConfiguration for customer-managed
   SEARCH = os.environ.get("KB_SEARCH", "managedSearchConfiguration")
   SYSTEM = [{"text": "You answer Ridgeway Gear help desk questions using only the numbered sources. "
                      "Cite each fact with its source number, like [1]. If the sources don't say, say so."}]
   history = []

   def ask(question):
       results = kb.retrieve(knowledgeBaseId=os.environ["KB_ID"], retrievalQuery={"text": question},
                             retrievalConfiguration={SEARCH: {"numberOfResults": 4}})["retrievalResults"]
       sources = "\n".join(f"[{n}] {r['content']['text']}" for n, r in enumerate(results, start=1))
       history.append({"role": "user", "content": [{"text": f"Sources:\n{sources}\n\nQuestion: {question}"}]})
       response = model.converse(modelId="amazon.nova-lite-v1:0", system=SYSTEM, messages=history,
                                 inferenceConfig={"temperature": 0, "maxTokens": 300})
       reply = response["output"]["message"]
       history.append(reply)
       print("Answer:", reply["content"][0]["text"])
       for n, r in enumerate(results, start=1):
           print(f"  [{n}]", r["location"].get("s3Location", {}).get("uri"))

   ask("My backpack buckle broke after 4 months. What should I do?")
   print("--- follow-up ---")
   ask("And how long would a replacement take to arrive by express?")
   ```

2. Run `python3 kb_answer.py`. The first answer explains the warranty claim and cites a numbered source; the list under the answer shows that source is `warranty.txt`. The follow-up sends the earlier turns with the new question, so "a replacement" is understood in context, and the answer cites `shipping.txt`.

Bedrock also has a RetrieveAndGenerate API that does retrieval, prompt and model call in one request and keeps a `sessionId` for follow-ups. It works only with customer-managed knowledge bases, not managed ones (those offer AgenticRetrieveStream). Retrieve plus your own Converse call works with both and gives you full control of the prompt.

## Step 4: Improve a weak answer

1. Try a question that mixes topics, for example `I'm between sizes. Which boot size should I order, and can I swap it if it's wrong?`
2. Look at what came back. If an answer is vague or misses a document, write down one change that would help, such as:
   - put the size-exchange rule in `sizing.txt` as well as `returns.txt`;
   - raise `numberOfResults` from 4 to 6;
   - add a `product` metadata field so questions about boots can be filtered.

## Check your work

- `kb_retrieve.py` prints scored chunks with S3 locations, and the `--returns-only` run returns only `returns.txt` chunks.
- `kb_answer.py` prints a cited answer and a follow-up that understood the context.
- You have one written improvement for a weak answer.

## Clean up

Nothing new to delete. Keep the knowledge base, the bucket and both scripts for the agents section. Remember to run `export KB_ID=...` again in each new CloudShell session.
