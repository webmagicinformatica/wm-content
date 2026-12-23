# Troubleshooting content handling: context overflow, truncation and chunking

A legal team uploads an 80-page supplier contract and asks for every penalty clause. The answer lists four clauses, all from the first half. Clause 31, the expensive one, is missing. Nothing failed with an error, so nobody noticed. Content handling problems are like this: some fail loudly, and some quietly drop the part of the input that mattered. The fix starts with knowing which kind you have.

## Three symptoms, three different causes

| Symptom | What it means | Where you see it |
|---|---|---|
| `ValidationException` saying the input is too long or has too many tokens | The request is bigger than the model's **context window** | The exception message in your application logs |
| The answer stops mid-sentence and `stopReason` is `max_tokens` | The **output** hit the `maxTokens` limit you set (or the model's maximum) | The Converse response; `max_tokens` in invocation logs |
| The answer ignores the end of a long document, with no error | Content was **dropped before the model saw it**, or the model gave too little weight to it | Compare what you meant to send with what was actually sent |

The second symptom is a common exam trap. `maxTokens` limits the **output**, not the input. Raising it fixes a cut-off answer; it does nothing for an input that is too long.

## Diagnose: count tokens per part

A request is made of parts: the system prompt, conversation history, retrieved chunks, tool definitions, the document and the question. When a request overflows, find out which part grew.

- Send a test call and read `usage.inputTokens` in the Converse response. Remove one part at a time to see how much each adds.
- Where the model supports it, a token-counting API returns the count without running the model; check the current Amazon Bedrock documentation for which models support it.
- Watch the CloudWatch metric `InputTokenCount` by model ID for growth over time. A slow rise usually means conversation history or retrieved chunks that are never trimmed.

The silent symptom needs a different check. Look for your own code cutting the input: a character limit in a Lambda function, a field truncated by an upstream service, or a document parser that stopped at a page it could not read. Log the length of what you send, not only what you received.

## Fixes

- **Trim what you send.** Shorter history (a sliding window or a summary), fewer or smaller retrieved chunks, and only the tool definitions this request needs.
- **Dynamic chunking.** Split long input by a token budget rather than a fixed number of characters, and split on natural boundaries such as headings or clauses, so no section is cut in half.
- **Summarise or split.** Condense long inputs first, or process them in parts.
- **Map-reduce.** Run the same prompt on each section (map), then combine the partial results in one final call (reduce). Every call stays small, and every section gets the model's full attention.
- **Retrieve instead of stuffing.** For question answering over large documents, retrieval augmented generation sends only the relevant chunks.
- **A larger-context model.** Sometimes right, but it costs more per call and long contexts can still bury details. Treat it as one option, not the default.

For output cut-offs, raise `maxTokens` within the model's limit, ask for a shorter format, or split the task into several smaller answers.

## Put key instructions where the model weighs them

Models tend to pay most attention to the start and the end of a long prompt, and less to the middle. For long inputs:

- put the long document **first**, inside tags such as `<contract>`;
- put the instructions and the question **after** the document;
- repeat a critical rule ("list every clause, including those near the end") right before the question.

## Find truncation in the logs

With model invocation logging sending logs to Amazon CloudWatch Logs, a CloudWatch Logs Insights query finds requests that ended because of the output limit:

```text
fields @timestamp, modelId, requestId
| filter @message like /max_tokens/
| sort @timestamp desc
| limit 20
```

Run it on the invocation log group. Each row is a request whose answer was cut off, with the request ID to trace it back to your application logs. For overflows, search your application logs for the `ValidationException` message, grouped by the feature that sent the request.

## Worked example: the supplier contract

The team checks the facts first. There is no exception, and `stopReason` is `end_turn`, so neither the input limit nor the output limit is the problem. The application log shows that a Lambda function trimmed each document to a fixed number of characters before calling the model. That is a silent truncation. They replace the single call with map-reduce over the contract's sections:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "<inference-profile-id>"


def ask(prompt, max_tokens=800):
    response = client.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": max_tokens, "temperature": 0},
    )
    if response["stopReason"] == "max_tokens":
        print("warning: answer was cut off")
    return response["output"]["message"]["content"][0]["text"]


contract = open("contract.txt", encoding="utf-8").read()
sections = contract.split("\n## ")
notes = [ask(f"<section>{s}</section>\nList every penalty clause in this section with its number. Reply 'none' if there are none.")
         for s in sections]
result = ask("<notes>\n" + "\n".join(notes) + "\n</notes>\nCombine these notes into one list of penalty clauses. Remove duplicates.",
             max_tokens=2000)
print(result)
```

Each section call is small and focused, so clause 31 is found, and the final call only combines short notes. The code also warns whenever any answer stops at `max_tokens`.

## Exam tips

- "Input is too long" or "too many tokens" is an **input** problem: trim, chunk, summarise, map-reduce or retrieve.
- `stopReason` `max_tokens` means the **output** was cut off: raise `maxTokens` or ask for less.
- "Ignores the end of long documents" with no error points to **silent truncation** or prompt placement, not to `maxTokens`.
- "Very long document, every section matters" points to **map-reduce**.

## Key terms

- **Context window**: the maximum number of tokens a model accepts in one request.
- **Truncation**: content cut off, either before the model sees it or in the output.
- **Map-reduce**: processing each part separately, then combining the partial results.
- **Dynamic chunking**: splitting content by a token budget and natural boundaries.
