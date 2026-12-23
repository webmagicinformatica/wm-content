# Sessions, state and memory: managed sessions and Memory Bank

A customer tells your support agent their name and order number. Ten minutes later, in the same chat, the agent asks for both again. A week later the same customer comes back, and you have to decide what the agent should still know about them.

The Agent Development Kit (ADK) splits this problem into three parts: **sessions**, **state** and **memory**. A simple picture helps. A session is today's notepad, and Memory Bank is the customer file you open next time.

## What a session is

A session is one conversation between one user and your agent. ADK identifies it by three values: the app name, the user id and the session id. A session holds:

- **Events**: the record of the conversation, in order. The user's message, each model response, each tool call and its result, and the final answer are all events.
- **State**: a small set of key and value pairs that the agent can read and write during the conversation. It is the agent's notepad for this chat.

When a message arrives, ADK loads the session that matches those three ids, so the agent sees the history and the notepad from earlier turns.

## State and its scopes

The prefix on a state key decides how widely it is shared.

| Key prefix | Shared across | Example |
|---|---|---|
| none | this session only | the ticket being discussed |
| `user:` | all sessions of this user in this app | the customer's preferred language |
| `app:` | every user and session of this app | the support phone number |
| `temp:` | the current turn only, never saved | an intermediate result |

`user:` and `app:` keys only outlive a session when the session service stores them somewhere durable. Keep values simple and serialisable: strings, numbers, booleans, lists and dictionaries.

## Writing state the right way

Change state through ADK, not by editing a session object yourself:

- In a **tool**, use the `tool_context.state` that ADK passes in.
- In a **callback**, use the callback context's `state`.
- On an agent, set `output_key` to save its final text reply under a state key.

ADK records each change as a state delta on an event, and the session service saves it when the event is appended. If you fetch a session and change its `state` directly, the change skips that record and may not be saved.

To read state, put the key in curly braces in the agent's instruction. A `?` after the key makes it optional, so the agent still runs before the value exists. Check the current ADK documentation for the full templating rules.

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext, load_memory


def remember_customer(name: str, tool_context: ToolContext) -> dict:
    """Saves the customer's name so later turns and sessions can use it."""
    tool_context.state["user:customer_name"] = name
    return {"status": "saved", "name": name}


root_agent = Agent(
    name="support_desk",
    model="gemini-3.8-flash",  # use a current Gemini model name
    instruction=(
        "You help customers with support tickets. "
        "The customer's name, if known, is {user:customer_name?}. "
        "Use load_memory to check what you know about this customer."
    ),
    tools=[remember_customer, load_memory],
)
```

## Session services

A session service stores sessions and their state. Your agent code does not change when you swap one for another.

| Service | Use it for | After a restart |
|---|---|---|
| `InMemorySessionService` | tests and local runs; `adk web` uses in-memory storage by default | everything is lost |
| `DatabaseSessionService` | your own SQL database | kept, but you run and back up the database |
| Managed sessions on Agent Platform | production | kept; sessions are tied to an Agent Runtime resource and survive restarts and scaling |

In current ADK releases the managed option is the `VertexAiSessionService` class. Names in this area change, so check the current documentation for the class name and for the options that point `adk web` or a deployment at managed sessions.

## Memory Bank: remembering across sessions

Session state is for one conversation. Long-term facts belong in a **memory service**. You add a finished session to memory, and later the agent searches memory for what is relevant.

- `InMemoryMemoryService` matches keywords and keeps nothing after a restart. Use it for tests.
- **Memory Bank** is the managed memory service on Agent Platform. When you add a session, it uses a model to **extract** the facts worth keeping. It **consolidates** them with what it already holds, so an updated fact replaces an old one instead of piling up. Memories are stored per scope, usually the user, and are found by **similarity search**: by meaning, not exact words.

The agent reads memory through tools. `load_memory` lets the model decide when to search. `PreloadMemoryTool` retrieves relevant memories at the start of each turn.

How is this different from `user:` state? A `user:` key holds an exact value that your code writes under a fixed name. Memory Bank holds facts taken from natural conversation and found by meaning. Many agents use both.

```python
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

runner = Runner(
    agent=root_agent,
    app_name="support_desk",
    session_service=InMemorySessionService(),
    memory_service=InMemoryMemoryService(),
)


async def end_conversation(user_id: str, session_id: str) -> None:
    session = await runner.session_service.get_session(
        app_name="support_desk", user_id=user_id, session_id=session_id
    )
    await runner.memory_service.add_session_to_memory(session)
```

For production you swap in managed sessions and Memory Bank; the agent stays the same.

## What to store, and what to leave out

Store facts that make the next conversation better and that the user would expect you to remember, such as a preferred contact channel.

Leave out:

- **Secrets**: passwords, API keys and access tokens. State is saved with the session, shows up in debugging tools such as `adk web`, and can reach logs. Keep secrets in Secret Manager.
- Personal data the task does not need. Store as little as you can.

When a user asks you to forget them, delete their sessions and their memories. Memory Bank lets you delete memories for a user; check the current documentation for the exact calls and for options that expire memories automatically.

## Worked example: two conversations a week apart

1. Monday: the customer gives their name and says they prefer email updates. `remember_customer` writes `user:customer_name`. Session state also holds the ticket id, with no prefix.
2. When the chat ends, your code adds the session to memory. Memory Bank extracts "prefers email updates" and stores it for that user.
3. Next week a new session starts. The ticket id is gone. The agent calls `load_memory`, finds the email preference by meaning, and replies by email without asking again.

## Try it

1. In Cloud Shell, open your ADK agent folder and activate its virtual environment.
2. Add the `remember_customer` tool from the example, but write the key as `customer_name` (no prefix) and use `{customer_name?}` in the instruction.
3. Run `adk web`, open the web preview on port 8000 and tell the agent your name. Find the key in the state view of the side panel.
4. Start a new session and ask the agent your name. The key is gone.
5. Change the key and placeholder to `user:customer_name`, restart `adk web` and repeat. A new session for the same user now shows the name, until the process restarts.
6. Clean up: stop `adk web` with Ctrl+C. Nothing was created in your project; the only cost is a few small model calls.

## Exam tips

- In-memory session services are for tests; production needs managed sessions on Agent Platform or a database you run.
- Know the prefixes: none is the session, `user:` follows the user, `app:` is shared, `temp:` is never saved.
- Session state covers one conversation; Memory Bank carries extracted, consolidated facts across sessions, searched by meaning.
- Write state through the tool context, the callback context or `output_key`, so each change is recorded as an event.
- Secrets never go in state or memory, and a deletion request covers both sessions and memories.

## Key terms

- **Session**: one conversation's events and state, identified by app, user and session id.
- **State**: key and value pairs scoped by prefix.
- **Session service**: where sessions are stored (in-memory, database or managed).
- **Memory service**: long-term storage that sessions are added to and searched later.
- **Memory Bank**: the managed memory service on Agent Platform that extracts, consolidates and searches memories per user.
