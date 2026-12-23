# Better retrieval: hybrid search, reranking, query expansion and decomposition

A field engineer asks the support assistant: "Compare the warranty on the X200 and the X300, and tell me which one covers water damage." The answer is vague and mentions neither model by name. Retrieval returned five chunks about warranties in general, because a single vector search for that long question lands somewhere between the two products. The model can only be as good as the chunks it receives. Several tools raise retrieval quality, and the exam expects you to match each one to the symptom it fixes.

## Hybrid search: meaning plus exact terms

Vector search matches meaning. It is weak on **exact tokens**: product codes like `X200`, error numbers, part numbers and rare names, because an embedding model may place "X200" close to "X300" or to "model" in general.

**Hybrid search** runs a keyword search and a vector search together and combines their scores. Exact terms boost the chunks that contain them, while meaning still finds paraphrases. In Amazon Bedrock Knowledge Bases you can set the search type to `HYBRID` for supported vector stores, such as those based on Amazon OpenSearch; with other stores, retrieval is semantic only. Check the current documentation for which stores support it.

## Metadata filtering: explicit and implicit

- **Explicit filters**: your code adds a filter to the query, such as `department = "IT"` or `year >= 2025`, often from the user's identity or the screen they are on.
- **Implicit filters**: you describe the metadata attributes, and a foundation model reads the question and builds the filter itself. "Water damage cover for the X300" can become `product = "X300"`. This is convenient, but the model can build the wrong filter, so test it and keep explicit filters for anything security-related.

Filters run during retrieval, so only matching chunks compete for the top places.

## Reranking: retrieve wide, then order precisely

Vector similarity is a fast but rough measure. A **reranker** is a model that reads the question and each candidate chunk together and scores how well the chunk answers the question. The pattern:

1. Retrieve a wide set of candidates, for example 20 or 50.
2. A reranker, such as **Amazon Rerank** or **Cohere Rerank**, scores each one against the question.
3. Keep only the top few, for example 5, for the prompt.

You can call reranking inside a knowledge base retrieval request, or call the Rerank API on results from any source. Reranking adds a little latency and cost per query, and usually raises answer quality because the best chunks reach the top.

## Query expansion and rewriting

Users write short, vague or chatty questions. A small, fast Bedrock model can **rewrite** the question before retrieval: fix spelling, expand abbreviations, add synonyms, or turn a follow-up such as "and the X300?" into a full standalone question using the chat history.

## Query decomposition

Complex questions ask several things at once. **Query decomposition** splits them into sub-questions, retrieves for each and combines the results:

- "Warranty on the X200", "Warranty on the X300", "Water damage cover".

In Knowledge Bases, RetrieveAndGenerate can do this for you with the query decomposition setting. For custom flows, an AWS Lambda function asks a model for the sub-questions, and AWS Step Functions runs the retrievals in parallel with a Map state before one final generation step.

## Agentic retrieval

Some questions need several rounds: search, read, notice a gap, search again. **Agentic retrieval** lets a model plan sub-queries and search iteratively, across one or more knowledge bases, until it has enough evidence. Amazon Bedrock now offers this for managed knowledge bases; check the current documentation for the API and limits. You can also build it with an agent that has a search tool.

## Tuning how much context you pass

`numberOfResults` controls how many chunks come back.

- **Too few**: the answer misses facts that were in chunk six.
- **Too many**: more tokens, more cost and latency, and important facts get buried in the middle of a long prompt.

A good pattern is **retrieve many, rerank, pass few**. Measure answer quality, tokens and latency on a test set as you change it.

## Worked example

```python
import boto3

rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

result = rt.retrieve(
    knowledgeBaseId="<knowledge-base-id>",
    retrievalQuery={"text": "Does the X300 warranty cover water damage?"},
    retrievalConfiguration={
        "vectorSearchConfiguration": {
            "numberOfResults": 20,
            "overrideSearchType": "HYBRID",
            "filter": {"equals": {"key": "doc_type", "value": "warranty"}},
            "rerankingConfiguration": {
                "type": "BEDROCK_RERANKING_MODEL",
                "bedrockRerankingConfiguration": {
                    "numberOfRerankedResults": 5,
                    "modelConfiguration": {"modelArn": "<rerank-model-arn>"},
                },
            },
        }
    },
)
for r in result["retrievalResults"]:
    print(round(r["score"], 3), r["content"]["text"][:80])
```

This asks for 20 hybrid-search candidates from warranty documents only, reranks them and returns the best 5. Hybrid search needs a supported vector store, and the reranker model ARN comes from the Amazon Bedrock console; check the current documentation for supported Regions.

## Try it

1. In Amazon Bedrock > Knowledge Bases, open a knowledge base you have and choose **Test**.
2. Turn off generation and ask a question that contains an exact code or name from one document. Note the top chunks.
3. Open the configuration options in the test pane: change the search type (if your store offers hybrid), add a metadata filter, and turn on reranking if offered. Ask again and compare.
4. Turn on generation, set query decomposition if offered, and ask a two-part question.
5. Clean up: nothing new was created. Delete the knowledge base later if you only built it for testing.

## Exam tips

- "Misses exact product codes or names" points to hybrid search, on a supported store such as OpenSearch.
- "Relevant chunks are retrieved but not ranked first" points to a reranker: retrieve more, rerank, keep the top few.
- "Multi-part or comparison questions" point to query decomposition.
- "The question names the product, so restrict the search automatically" points to implicit metadata filtering.
- More chunks are not always better: they cost tokens and can bury the answer.

## Key terms

- **Hybrid search**: combining keyword and vector scores.
- **Reranker**: a model that orders candidate chunks by relevance to the question.
- **Implicit filtering**: a model builds a metadata filter from the question.
- **Query decomposition**: splitting a complex question into sub-questions.
- **numberOfResults**: how many chunks retrieval returns.
