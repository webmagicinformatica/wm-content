# Conversational systems: memory, context windows, intent and clarification

A traveller tells a booking assistant, "I need a hotel in Pune for two nights." Two messages later she writes, "Make it three." The assistant asks, "Three of what?" It has forgotten the hotel, because the model remembers nothing between calls. Every chat experience that feels natural is built by your application: it stores the conversation, decides how much of it fits in each request, works out what the user wants, and asks a question when something is missing.

## Models are stateless

Each Amazon Bedrock Converse call is independent. To continue a conversation, you send the earlier turns again in `messages`, alternating `user` and `assistant` roles and starting with a `user` turn. Every earlier turn you send is billed again as input tokens, and the total must fit in the model's **context window**, the maximum number of tokens it can take in one request.

## Storing history in Amazon DynamoDB

Amazon DynamoDB is a common store for chat history because it is serverless, fast for key lookups, and scales with traffic.

- **Partition key**: the session ID, so one query returns one conversation.
- **Sort key**: a timestamp or turn number, so turns come back in order and you can read only the newest ones.
- **Attributes**: role, text, and optionally the token count of the turn.
- **TTL**: a time-to-live attribute holding an expiry time in epoch seconds. DynamoDB deletes expired items automatically in the background, at no extra cost. Deletion is not instant, so filter out expired items when you read.

Keep items small: DynamoDB limits an item to 400 KB, so store large attachments in Amazon S3 and keep only a reference.

## Fitting history into the context window

| Strategy | How it works | Trade-off |
|---|---|---|
| **Sliding window** | Send only the last N turns | Simple and cheap; early details are lost |
| **Summary of older turns** | A model call condenses older turns into a short summary stored with the session; send the summary plus recent turns | Keeps key facts; costs an extra call now and then; the summary can miss details |
| **Retrieve relevant turns** | Embed past turns and fetch the ones most similar to the new message | Good for long histories; needs embeddings and a vector search |

Many systems combine them: a summary, the last few turns, and any older turns that match the current question. Watch `usage.inputTokens` in the Converse response to see how close you are to the limit, and to the cost you want.

## Recognising intent

Before you answer, it often helps to know what the user wants: book, cancel, ask a question, complain.

- **A classifier prompt**: a small, low-cost model at temperature 0 that returns one label from a fixed list. Quick to change, no training.
- **Amazon Comprehend custom classification**: you train a classifier on labelled examples. Consistent and cheap per request at high volume; needs training data and, for real-time use, an endpoint.
- **Amazon Lex**: a conversational interface service built around **intents** and **slots** (the details an intent needs, such as city and dates). Lex asks for missing slots itself, which suits structured, task-style conversations and voice.

## Clarification workflows

When a required detail is missing or the request is ambiguous, ask instead of guessing. For multi-step processes, **AWS Step Functions** can run the clarification:

1. A step checks the request for the details it needs.
2. If something is missing, a step sends a clarifying question to the user and pauses with a **task token** (`.waitForTaskToken`).
3. When the user replies, your API (for example through Amazon API Gateway and AWS Lambda) calls `SendTaskSuccess` with the token and the answer.
4. The workflow continues with the complete request.

## Short-term and long-term memory

- **Short-term (session) memory**: the turns of the current conversation. It expires with the session.
- **Long-term (user) memory**: facts and preferences that should outlive a session, such as "prefers vegetarian meals" or "usually flies from Mumbai".

You can build both yourself, or use **Amazon Bedrock AgentCore Memory**. It stores short-term memory as **events** in a session, and **long-term memory strategies** extract semantic facts, user preferences and summaries from those events so a later session can retrieve them.

## Privacy: what to store, and for how long

- **Store less.** Keep what the experience needs, not every field.
- **Mask sensitive data** before storing it, for example with the sensitive information filter in Amazon Bedrock Guardrails or PII detection in Amazon Comprehend.
- **Set retention** with TTL, and tell users how long history is kept.
- **Support deletion**: key items by session and user so you can delete one person's data on request.
- **Encrypt** with AWS KMS keys, and restrict access with IAM.

## Worked example

```python
import time
import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb", region_name="us-east-1").Table("chat-history")
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
MAX_ITEMS = 10


def chat(session_id, user_text):
    items = table.query(
        KeyConditionExpression=Key("session_id").eq(session_id),
        ScanIndexForward=False,
        Limit=MAX_ITEMS,
    )["Items"]
    history = [{"role": i["role"], "content": [{"text": i["text"]}]} for i in reversed(items)]
    while history and history[0]["role"] != "user":
        history.pop(0)
    messages = history + [{"role": "user", "content": [{"text": user_text}]}]

    response = bedrock.converse(
        modelId="<inference-profile-id>",
        system=[{"text": "You are a hotel booking assistant. Ask one question when a detail is missing."}],
        messages=messages,
    )
    answer = response["output"]["message"]["content"][0]["text"]

    now_ms = int(time.time() * 1000)
    expires = int(time.time()) + 30 * 24 * 3600
    for offset, (role, text) in enumerate((("user", user_text), ("assistant", answer))):
        table.put_item(Item={"session_id": session_id, "ts": now_ms + offset,
                             "role": role, "text": text, "expires_at": expires})
    return answer
```

The table has partition key `session_id` (string) and sort key `ts` (number), with TTL turned on for `expires_at`. The query reads the newest ten items, the loop makes sure the history starts with a user turn, and each new pair of turns expires after 30 days.

## Exam tips

- "Keep conversation context across requests" points to **storing history** (often **DynamoDB** keyed by session) and resending it; the model keeps nothing.
- "Delete old conversations automatically" points to **DynamoDB TTL**.
- "History exceeds the context window" points to a **sliding window**, **summaries of older turns** or **retrieving relevant turns**, not simply a bigger model.
- "Ask the user for a missing detail before continuing" points to a **clarification workflow**, for example Step Functions with a task token, or Amazon Lex slots.

## Key terms

- **Context window**: the maximum tokens a model accepts in one request.
- **Sliding window**: sending only the most recent turns.
- **TTL (time to live)**: a DynamoDB attribute that marks when an item may be deleted automatically.
- **Intent**: what the user wants to do.
- **Slot**: a detail an intent needs, such as a date or a city.
- **Long-term memory**: facts and preferences kept across sessions.
