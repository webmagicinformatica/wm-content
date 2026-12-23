# A lightweight chat client: a conversation loop with history

You ask your script "Who was Ada Lovelace?" and get a good answer. Then you ask "What did she write about Babbage's engine?" and the model replies "Who do you mean?" Each call to a model is independent: unless you send the earlier turns, the model has no idea what "she" refers to. A chat client is a small loop that remembers the conversation for you.

## The shape of a chat client

Every chat app, from a terminal script to a mobile app, does the same four things in a loop:

1. **Read** the user's message, and stop if it is `quit`.
2. **Send** it to the model, with the instructions and the conversation so far.
3. **Print** the answer.
4. **Remember** what is needed for the next turn.

## Two ways to keep history

| Approach | How it works | Good for |
|---|---|---|
| `previous_response_id` | Pass the last `response.id`. The service keeps the earlier turns and adds them for you | Short, simple code |
| Send the history yourself | Keep a list of messages and send the whole list as `input` every turn | Full control, for example trimming old turns |

With **`previous_response_id`**, your code stores only one string. With your **own list**, you append `{"role": "user", "content": ...}` and `{"role": "assistant", "content": ...}` items and send them all each time.

Either way, the earlier turns are sent to the model again as **input tokens** on every call. Instructions are not carried over from the previous response, so send them on every turn.

## The code

This builds on a project client made with `AIProjectClient` and `DefaultAzureCredential`, as in a single-call script.

```python
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from openai import APIStatusError

INSTRUCTIONS = ("You are a friendly expert on the history of computing. "
                "Answer in at most four sentences. Say so if you are not sure.")

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
client = project.get_openai_client()

previous_id = None
while True:
    question = input("You: ").strip()
    if question.lower() == "quit":
        break
    extra = {"previous_response_id": previous_id} if previous_id else {}
    try:
        response = client.responses.create(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions=INSTRUCTIONS,
            input=question,
            max_output_tokens=1000,
            **extra,
        )
    except APIStatusError as err:
        print(f"Error {err.status_code}: {err.message}")
        continue
    print("Assistant:", response.output_text)
    print("Tokens in/out:", response.usage.input_tokens, response.usage.output_tokens)
    previous_id = response.id
```

What to notice:

- `INSTRUCTIONS` set the assistant's role and limits once, and are sent on every turn.
- On the first turn there is no previous id, so nothing extra is sent. After each answer, `previous_id = response.id` links the next turn to this one.
- The token line shows the cost of each turn. Watch the input count grow as the conversation gets longer.
- `max_output_tokens` caps each answer. On a reasoning model it also covers the hidden reasoning, so leave enough room.

## Handling errors

| Status | Likely cause | What to do |
|---|---|---|
| 401 or 403 | Not signed in, or the identity lacks a role | Run `az login`; ask for the Foundry User role on the Foundry resource |
| 404 | Wrong deployment name or endpoint | Check `MODEL_DEPLOYMENT` against **Build** > **Models** in the Foundry portal |
| 429 | Too many requests: the deployment's tokens-per-minute limit was reached | Wait a few seconds and retry, send fewer tokens, or raise the quota |

The `except` block prints the error and keeps the loop running, so one failure doesn't end the chat.

## Cost and limits

- Every turn **resends the context**, so long conversations cost more per turn and eventually reach the model's context window.
- Keep conversations short, start a new one (reset `previous_id = None`) for a new topic, and set `max_output_tokens`.
- Keep the endpoint and deployment name in environment variables, never in the code.

## Worked example

```text
You: Who was Ada Lovelace?
Assistant: Ada Lovelace was a 19th-century English mathematician ...
Tokens in/out: 52 210
You: What did she write about Babbage's engine?
Assistant: She wrote detailed notes on the Analytical Engine ...
Tokens in/out: 297 380
You: quit
```

The second question says "she", and the answer still knows who is meant, because the second call carried the first turn. The token counts are illustrative; yours will differ, but the input count always grows.

The same loop powers web and mobile chat apps: the `input()` call becomes a text box, and `previous_id` is stored per user session.

## Try it

1. In Azure Cloud Shell, activate a virtual environment with `azure-ai-projects`, `azure-identity` and `openai` installed.
2. Export `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT`, save the code as `chat.py`, and run `python3 chat.py`.
3. Ask a question, then a follow-up that uses "she" or "it", and watch the input tokens grow.
4. Remove `**extra` from the call, run it again and see the follow-up fail to understand "she".
5. Type `quit`. Clean up: nothing new was created in Azure.

## Exam tips

- To keep context, pass **`previous_response_id`** (the last `response.id`) or send the earlier messages yourself in `input`.
- **429** means throttling: the tokens-per-minute limit was reached; retry after a pause.
- 401 or 403 means a sign-in or role problem; 404 usually means a wrong deployment name.
- Every turn resends context tokens, so long chats cost more.

## Key terms

- **Conversation loop**: code that reads, sends, prints and remembers, turn after turn.
- **previous_response_id**: a Responses API argument that links a call to an earlier response so the service includes its history.
- **Context tokens**: earlier turns sent again as input on each call.
- **Throttling**: refusing requests with status 429 when a rate limit is reached.
