# Embedding models on Bedrock: Titan Text Embeddings V2, Nova multimodal embeddings and Cohere

A team embeds five million support articles at 1,024 dimensions and loads a vector store. Six months later the index costs more than the rest of the system, and a new product line in Spanish and Japanese gets poor results. Both problems trace back to one early decision: which embedding model, with which settings. The exam tests that decision: dimensions, languages, modality and the cost of changing your mind.

## The embedding models on Amazon Bedrock

You call embedding models through the same `bedrock-runtime` endpoint as text models, with `InvokeModel` and a provider-specific JSON body. The answer is a vector, not text.

| Model family | Inputs | What to remember |
|---|---|---|
| **Amazon Titan Text Embeddings V2** | Text (up to 8,192 tokens) | Choose 1,024, 512 or 256 dimensions; `normalize` option |
| **Amazon Nova Multimodal Embeddings** | Text, images, documents, video and audio | One vector space for all of them, so a text query can find an image or a video clip |
| **Cohere Embed** | Text (and images in newer versions) | Strong multilingual support; check the current model card |

Which versions are available in which Region changes, so copy model IDs from the Amazon Bedrock model catalog and check the current documentation.

## Dimensions: size against accuracy

A **dimension** is one number in the vector. Titan Text Embeddings V2 lets you choose how many:

- **1,024**: the most detail, the largest vectors.
- **512** or **256**: smaller vectors. Each vector takes a quarter of the space at 256, so the index needs less memory and storage, and searches move less data.

AWS reports that the smaller sizes keep most of the retrieval accuracy of 1,024, but "most" is not "all". For millions of short, similar documents, the loss may matter; for a few thousand varied ones, it often does not. Test it on your own data.

## Normalised vectors, cosine and dot product

Vector stores measure closeness with a **distance metric**:

- **Cosine similarity** compares the angle between two vectors and ignores their length.
- **Dot product** multiplies the vectors element by element and adds the results, so length counts.
- **Euclidean distance** is the straight-line distance between the two points.

When `normalize` is true, every vector has a length of exactly 1. For unit-length vectors, the dot product **equals** the cosine similarity, and Euclidean distance ranks results in the same order. So you can use the cheaper dot product with no change in results. Whatever you choose, set the same metric on the vector index that you assumed when you embedded.

## The rule that never changes

**Use the same model, with the same settings, for documents and for queries.** Each model, and each dimension setting, builds its own vector space. A query embedded at 256 dimensions cannot be compared with documents embedded at 1,024, and a Cohere vector means nothing next to a Titan vector.

The consequence: **changing the embedding model, or its dimensions, means re-embedding every document** and rebuilding the index. Plan for that cost before you start, and store the model ID and settings with the index so nobody mixes them up.

## Choosing a model: measure fit

Benchmarks are a start. The deciding test is your own:

1. Collect 50 to 100 real questions and, for each, the document or chunk that should answer it.
2. Embed your documents with each candidate model and setting.
3. Run the questions and measure how often the right chunk appears in the top results (recall at k).
4. Compare accuracy with index size and embedding cost.

Pick by data type first: text only, use a text model; images, scanned pages, audio or video in the same search, use Nova Multimodal Embeddings; many languages, compare Cohere Embed with Titan on your own questions.

## Generating embeddings at scale

- **AWS Lambda**: an S3 upload triggers a function that chunks the file, calls `InvokeModel` per chunk and writes vectors to the store. Good for a steady trickle of changes.
- **Amazon Bedrock batch inference**: put the inputs as JSONL in Amazon S3 and run one asynchronous job, for supported embedding models, at a lower price than on-demand. Good for the first big load or a full re-embed.
- **Cache by content**: store a hash of each chunk's text with its vector. If the text has not changed, skip the call.

## Worked example

```python
import json
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")


def embed(text, dims=256):
    body = {"inputText": text, "dimensions": dims, "normalize": True}
    response = client.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=json.dumps(body))
    return json.loads(response["body"].read())["embedding"]


a = embed("Where is my parcel?")
b = embed("Track the delivery of my order")
print(len(a), round(sum(x * y for x, y in zip(a, b)), 3))
```

The script prints `256` and a score between 0 and 1. Because both vectors are normalised, the plain dot product is the cosine similarity. Run it again with `dims=1024` and compare: the score changes a little, the vector is four times larger.

## Try it

1. Open AWS CloudShell in us-east-1 and save the worked example as `embed.py`.
2. Run `python3 embed.py`. Expect `256` and a similarity score.
3. Change the second sentence to something unrelated, such as "Our office opens at nine", and run it again. The score drops.
4. Change `dims` to `1024` for both calls and compare. Then try embedding one sentence at 256 and the other at 1024: the zip silently compares only the first 256 numbers, which is exactly the mistake the same-settings rule prevents.
5. Clean up: delete `embed.py`. Nothing else was created; the calls cost a fraction of a cent.

## Exam tips

- "Reduce vector storage and memory with a small accuracy loss" points to fewer dimensions (512 or 256) in Titan Text Embeddings V2.
- "Search images, documents and video with text queries" points to Amazon Nova Multimodal Embeddings.
- Queries and documents must use the same model and settings. Switching models means re-embedding everything.
- Normalised vectors make dot product and cosine similarity give the same result.
- A large one-off embedding load fits Bedrock batch inference; ongoing changes fit an event-driven Lambda function.

## Key terms

- **Embedding model**: a model that turns input into a vector of numbers that captures meaning.
- **Dimensions**: how many numbers each vector has.
- **Normalisation**: scaling a vector to a length of 1.
- **Cosine similarity / dot product**: two ways to measure how close two vectors are.
- **Re-embedding**: generating new vectors for every document after a model or setting change.
