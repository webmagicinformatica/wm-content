# Caching beyond the model: semantic caches, request hashing and edge caching

An HR help bot gets the same twenty questions all day: "How many leave days do I get?", "how many days of leave do I have", "What's my annual leave allowance?". Each one triggers retrieval and a model call, and each one produces nearly the same answer. Prompt caching makes those calls cheaper. An **application cache** goes further: for a question you have already answered, it skips the model call entirely.

## Exact caching with request hashing

Exact caching is simple and safe: a hit only happens when the request really is the same. It works best when users pick from suggested questions or buttons. An exact cache stores answers under a key built from **everything that affects the answer**:

- the model ID and the prompt version;
- inference parameters such as temperature and maxTokens;
- the user input, **normalised** (lowercase, extra spaces removed) so trivial differences still match;
- any scope that changes the answer, such as tenant or language.

Hash that tuple with SHA-256 to get a short, deterministic key, and store the answer in **Amazon ElastiCache** (fast, in memory) or **Amazon DynamoDB** (durable, serverless), with a **TTL** so old answers expire.

```python
import hashlib, json, time
import boto3

table = boto3.resource("dynamodb", region_name="us-east-1").Table("genai-answer-cache")

def cache_key(model_id, prompt_version, params, tenant, text):
    normalised = " ".join(text.lower().split())
    raw = json.dumps([model_id, prompt_version, params, tenant, normalised], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()

def get_cached(key):
    item = table.get_item(Key={"pk": key}).get("Item")
    if item and item["expires_at"] > time.time():
        return item["answer"]
    return None

def put_cached(key, answer, ttl_seconds=3600):
    table.put_item(Item={"pk": key, "answer": answer,
                         "expires_at": int(time.time()) + ttl_seconds})
```

Turn on DynamoDB TTL on the `expires_at` attribute. TTL deletes items in the background, so the read also checks the time. Because the prompt version is part of the key, a new prompt version automatically misses the old entries.

## Semantic caching

Exact caching misses "How many leave days do I get?" versus "What's my annual leave allowance?". A **semantic cache** matches by meaning:

1. Embed the incoming question, for example with Amazon Titan Text Embeddings V2.
2. Search a vector index of earlier questions: **Amazon ElastiCache** or **Amazon MemoryDB** with vector search for very low latency, or **Amazon OpenSearch Service**.
3. If the closest earlier question has a similarity at or above your **threshold**, return its stored answer. Otherwise call the model and add the new question and answer to the cache.

Always filter the search by scope (tenant, language, prompt version), just as you would with an exact key.

## Choosing the similarity threshold

| Threshold | Effect |
|---|---|
| Too low | More hits, but some users get the answer to a *different* question ("leave for new staff" vs "leave for contractors") |
| Too high | Safe, but few hits, so little saving |

Tune it on a labelled set of question pairs marked "same answer" or "different answer", and pick the value that keeps wrong hits close to zero. Review a sample of cache hits regularly. There is no universal value: it depends on your embedding model, your domain and how costly a wrong answer is.

## When not to cache

- **Personal answers**: anything that depends on the user's own data, such as "my remaining leave", unless the key includes the user and access rules.
- **Time-sensitive answers**: stock levels, prices, today's schedule.
- **Permission-dependent answers**: two users with different access may need different answers to the same question.
- **High-stakes answers** where every response must be freshly checked.

When a source document changes, **invalidate** the entries built from it, or keep TTLs short.

## Edge caching and pre-computation

- **Amazon CloudFront** can cache responses for popular, non-personal answers at edge locations, for example a public FAQ endpoint served with `GET` and a `Cache-Control` header. Repeat requests never reach your API.
- **Pre-compute** answers to predictable questions: generate the top FAQ answers in a nightly batch job, review them, and serve them from the cache.

## Measure it

Track the **hit rate** (exact and semantic separately), **wrong-hit reports** from user feedback, and **savings**: model calls avoided times the average cost per call. Publish these as CloudWatch metrics next to your token metrics.

## Exam tips

- "Identical requests repeat often" points to an **exact cache** keyed by a hash of the normalised request in ElastiCache or DynamoDB.
- "Same question, different wording" points to a **semantic cache** with embeddings and a similarity threshold.
- A threshold that is too low returns **wrong answers**; too high gives few hits.
- Don't cache **personal, time-sensitive or permission-dependent** answers without scoping them.
- Prompt caching reduces the cost of a model call; an application cache **avoids** the call.

## Key terms

- **Request hashing**: turning a normalised request into a fixed key with a hash function.
- **Semantic cache**: a cache that matches questions by embedding similarity.
- **Similarity threshold**: the minimum similarity for a cache hit.
- **Hit rate**: the share of requests answered from the cache.
