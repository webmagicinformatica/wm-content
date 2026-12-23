# Lab: Embed sentences and search them with Amazon S3 Vectors

**Goal:** turn sentences into vectors with Amazon Titan Text Embeddings V2, see cosine similarity rank them by meaning, then store the same vectors in Amazon S3 Vectors and search them, with and without a metadata filter.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. Embedding nine short sentences and storing and querying eight vectors costs a fraction of a cent; check the current Amazon Bedrock and Amazon S3 pricing pages. You delete everything at the end.

**Before you start:**

- Sign in as your admin user (not root) and set the console Region to **US East (N. Virginia)**.
- Your identity needs `bedrock:InvokeModel` on Amazon Titan Text Embeddings V2 and permission to use `s3vectors` actions. An administrator identity has both.
- Open **Amazon Bedrock > Model catalog**, search for **Titan Text Embeddings V2** and check that its model ID is `amazon.titan-embed-text-v2:0`. If the catalog shows a different ID, use that one below.

## 1. Write the embedding helper

1. Open **AWS CloudShell** from the console toolbar and update boto3, because S3 Vectors needs a recent version:

```bash
pip3 install --user --upgrade --quiet boto3
```

2. Create a shared helper file with `nano common.py`, paste the code below, then save with **Ctrl+O**, **Enter** and exit with **Ctrl+X**:

```python
import json
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "amazon.titan-embed-text-v2:0"

SENTENCES = [
    ("b1", "billing", "Your invoice is sent on the first day of each month."),
    ("b2", "billing", "You can pay by card or bank transfer."),
    ("b3", "billing", "A late payment adds a small fee to your next bill."),
    ("b4", "billing", "Refunds go back to the card you paid with."),
    ("s1", "shipping", "Orders leave our warehouse within two working days."),
    ("s2", "shipping", "Standard delivery takes three to five days."),
    ("s3", "shipping", "You get a tracking link by email when the parcel ships."),
    ("s4", "shipping", "Express delivery arrives the next working day."),
]
QUESTION = "When will my parcel arrive?"


def embed(text):
    body = {"inputText": text, "dimensions": 256, "normalize": True}
    response = bedrock.invoke_model(modelId=MODEL_ID, body=json.dumps(body))
    return json.loads(response["body"].read())["embedding"]
```

## 2. Embed the sentences and rank them by cosine similarity

1. Create `nano similarity.py` with this code and save it:

```python
from common import SENTENCES, QUESTION, embed

q = embed(QUESTION)
scores = []
for key, topic, text in SENTENCES:
    v = embed(text)
    score = sum(a * b for a, b in zip(q, v))  # normalised vectors: dot product = cosine
    scores.append((score, key, topic, text))

for score, key, topic, text in sorted(scores, reverse=True):
    print(f"{score:.3f}  {key}  {topic:8}  {text}")
```

2. Run it:

```bash
python3 similarity.py
```

Expect eight lines sorted from highest to lowest score. The shipping sentences, especially the delivery-time ones (`s2`, `s4` or `s3`), should be at the top, and the billing sentences at the bottom. Write down the top two keys.

If you get `AccessDeniedException`, check your IAM permissions for `bedrock:InvokeModel` on the model.

## 3. Create a vector bucket and an index

1. Open the **Amazon S3** console. In the left menu, choose **Vector buckets**.
2. Choose **Create vector bucket**.
   - **Vector bucket name:** `genai-lab-vectors-` followed by a few digits of your own, for example `genai-lab-vectors-4821`
   - Keep the default encryption. Choose **Create vector bucket**.
3. Open the new vector bucket and choose **Create vector index**.
   - **Vector index name:** `sentences`
   - **Dimension:** `256`
   - **Distance metric:** **Cosine**
   - Leave the non-filterable metadata settings empty, so `topic` stays filterable. Choose **Create vector index**.

CLI fallback (same result):

```bash
export VBUCKET="genai-lab-vectors-4821"
aws s3vectors create-vector-bucket --vector-bucket-name "$VBUCKET"
aws s3vectors create-index --vector-bucket-name "$VBUCKET" --index-name sentences \
  --data-type float32 --dimension 256 --distance-metric cosine
```

Labels in the console can change; if yours differ, check the current Amazon S3 Vectors documentation.

## 4. Put the vectors and query them

1. In CloudShell, set your bucket name (replace the digits with yours):

```bash
export VBUCKET="genai-lab-vectors-4821"
```

2. Create `nano search.py`, paste and save:

```python
import os
import boto3
from common import SENTENCES, QUESTION, embed

s3v = boto3.client("s3vectors", region_name="us-east-1")
BUCKET, INDEX = os.environ["VBUCKET"], "sentences"

s3v.put_vectors(
    vectorBucketName=BUCKET,
    indexName=INDEX,
    vectors=[
        {"key": key, "data": {"float32": embed(text)}, "metadata": {"topic": topic, "text": text}}
        for key, topic, text in SENTENCES
    ],
)

q = embed(QUESTION)


def show(title, **extra):
    print(f"--- {title} ---")
    result = s3v.query_vectors(vectorBucketName=BUCKET, indexName=INDEX, queryVector={"float32": q},
                               topK=3, returnDistance=True, returnMetadata=True, **extra)
    for v in result["vectors"]:
        print(f"{v['distance']:.3f}  {v['key']}  {v['metadata']['topic']:8}  {v['metadata']['text']}")


show("top 3")
show("top 3, topic = billing", filter={"topic": "billing"})
```

3. Run it with `python3 search.py`.

Expect two blocks of three lines. S3 Vectors returns a **distance**, where smaller means closer (for cosine, distance is 1 minus the similarity). The first block should list the same shipping sentences as your top results from step 2. The second block lists only billing sentences: the filter is applied during the search, so you get the three closest billing sentences, even though none of them answers the question well.

## Check your work

- `similarity.py` ranks the shipping sentences highest for the parcel question.
- The unfiltered S3 Vectors query returns the same top results.
- The filtered query returns only sentences with `topic` = `billing`.

## Clean up

Nothing from this lab is needed later, so delete it all:

1. In the Amazon S3 console, open **Vector buckets** > your bucket, select the `sentences` index and choose **Delete**; confirm.
2. Back in **Vector buckets**, select the bucket and choose **Delete**; confirm.

CLI fallback:

```bash
aws s3vectors delete-index --vector-bucket-name "$VBUCKET" --index-name sentences
aws s3vectors delete-vector-bucket --vector-bucket-name "$VBUCKET"
```

3. Optionally remove the scripts: `rm common.py similarity.py search.py`.
