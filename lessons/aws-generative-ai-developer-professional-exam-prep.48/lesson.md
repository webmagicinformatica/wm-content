# Monitoring agents, tools and vector stores

An order-support agent normally answers in about eight seconds. This afternoon some requests take ninety seconds and cost five times the usual tokens. The model metrics look fine. The trace tells the real story: the agent called the `check_order` tool, got a timeout, called it again with the same arguments, and repeated that six times before giving up. Agents and retrieval add moving parts that a model dashboard cannot see, so you monitor them directly.

## Tool call patterns

For each agent, measure how it uses its tools:

- **Calls per task**: how many tool calls one request needs. A sudden rise means confusion or a loop.
- **Failures per tool**: error and timeout rate for each tool, so the owning team sees its own problem.
- **Latency per tool**: which tool makes the agent slow.
- **Loops**: the same tool called with the same arguments several times in one request.

Each tool call becomes a **span** in the agent's trace. Agents on **Amazon Bedrock AgentCore** send OpenTelemetry traces through **AgentCore Observability**, and frameworks such as Strands Agents emit the same kind of spans; you see them in **CloudWatch generative AI observability** as a timeline per request. Turn the important counts into **custom CloudWatch metrics**, for example `ToolCallsPerTask` and `ToolErrors` with a `Tool` dimension.

Detection is not enough for loops: also **prevent** them with a maximum number of iterations or tool calls per request, timeouts on every tool, and a clear error message the model can act on instead of retrying blindly.

## Multi-agent coordination

When a supervisor agent hands work to specialist agents, one user request becomes a tree of calls. Propagate the **trace context** between agents so the whole tree is one trace. Then you can see which agent was chosen, how many hand-offs happened, and where time and tokens went. Watch for agents passing a task back and forth, which is a loop at the agent level.

## Baselines and anomaly detection

Normal depends on the agent and the time of day, so record a **baseline** first: typical calls per task, tool mix and error rate over a few weeks. Then use **CloudWatch anomaly detection** on these metrics to alarm on unusual tool use, such as a tool that is suddenly called ten times more often, or a sensitive tool used by an agent that rarely needs it. Unusual tool use can be a bug, a prompt injection or abuse, so security teams should see these alarms too.

## Vector store health

A RAG answer is only as good as what retrieval returns. Monitor the store and the pipeline that fills it:

| Signal | Why it matters | How |
|---|---|---|
| Query latency and errors | slow retrieval slows every answer | the vector store's CloudWatch metrics, for example Amazon OpenSearch Serverless |
| Recall | the right document must be in the top results | a scheduled probe set of known questions and expected sources |
| Index size | growth drives cost and latency | store metrics, document counts |
| Failed ingestions | missing documents cause wrong answers | ingestion job statistics |
| Document freshness | stale content causes outdated answers | age of documents, time since last successful sync |

A **recall check** is simple. Keep 30 to 50 questions where you know which document holds the answer, run them through the **Retrieve** API, and count how often the expected source is in the top five:

```python
import boto3

kb = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

def recall_at_5(probes, kb_id):
    hits = 0
    for question, expected_uri in probes:
        res = kb.retrieve(knowledgeBaseId=kb_id,
                          retrievalQuery={"text": question},
                          retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 5}})
        uris = [r["location"].get("s3Location", {}).get("uri") for r in res["retrievalResults"]]
        hits += expected_uri in uris
    return hits / len(probes)
```

Publish the result as a metric and alarm when it falls. For failed ingestions, the Amazon Bedrock `GetIngestionJob` API returns statistics for each sync, including how many documents were indexed and how many failed.

## Automated maintenance and data quality

- **Validate before ingesting**: a Lambda function or AWS Glue Data Quality rules reject empty files, duplicates, missing metadata and documents past their review date.
- **Keep the index current**: schedule syncs after source changes, remove deleted and expired documents, and re-check recall after each large change.
- **Optimise**: when latency or recall drifts, revisit chunk size, search settings and reranking, and test the change against the probe set first.

## Alarms that reach the right team

An alarm nobody owns is noise. Route by cause: tool failures to the team that owns the tool's API, vector store and ingestion alarms to the data platform team, quality and loop alarms to the application team. Send each group's alarms to its own **Amazon SNS** topic, or use **Amazon EventBridge** rules on alarm state changes to open tickets. Include the dashboard link and the trace ID in the message.

## Exam tips

- "Agent slow and expensive, model metrics normal": look at **traces of tool calls**; the fix for loops is a **maximum iteration limit** and tool timeouts.
- AgentCore agents send **OpenTelemetry** traces through **AgentCore Observability** to CloudWatch.
- Unusual tool use: **baseline** plus **CloudWatch anomaly detection**.
- Answers wrong after content updates: check **failed ingestions** and **document freshness**, and run a **recall probe**.

## Key terms

- **Tool loop**: repeated calls to the same tool with the same input in one request.
- **Recall at k**: the share of probe questions whose expected source is in the top k results.
- **Document freshness**: how current the indexed content is compared with its source.
- **Trace context propagation**: passing trace IDs between services or agents so one request stays one trace.
