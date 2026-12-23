# Agent memory in Foundry: memory stores and the memory search tool

On Monday, a user tells a meal-planning agent, "I'm allergic to dairy." The agent adjusts the recipe. The following Monday, in a new conversation, the same user asks for a pasta recipe, and the agent suggests a cream sauce. Nothing was wrong with the conversation: it simply ended. To remember across sessions, an agent needs **long-term memory**. In Foundry Agent Service that is a **memory store** (preview).

## Short-term and long-term memory

- **Short-term memory** is the **conversation**: the turns of one chat, kept on the server while it lasts.
- **Long-term memory** is a **memory store**: facts the service extracts from conversations, keeps, and brings back in later sessions.

A memory store works in three stages:

1. **Extraction**: after a conversation goes quiet, the service reads it and pulls out facts worth keeping, such as "allergic to dairy".
2. **Consolidation**: it merges new facts with existing ones, updating or replacing what has changed, so memory doesn't fill with duplicates or contradictions.
3. **Retrieval**: in a later conversation, it finds the memories relevant to the current message and gives them to the agent.

## Memory types

| Type | What it holds | Example |
|---|---|---|
| **User profile** | Stable facts and preferences about the user | "Allergic to dairy; cooks for two" |
| **Chat summary** | What past conversations covered | "Planned a week of vegetarian dinners" |
| **Procedural** | How-to routines the agent learned | "This user wants a shopping list after every plan" |

All three are on by default. You can turn types off in the store's options, and describe what the user profile should and shouldn't contain, for example "avoid sensitive data such as age, finances, precise location and credentials".

## Creating a memory store

A memory store needs two model deployments in your project: a **chat model**, which extracts and consolidates, and an **embedding model**, which makes memories searchable.

```python
from azure.ai.projects.models import MemoryStoreDefaultDefinition, MemoryStoreDefaultOptions

store = project.beta.memory_stores.create(
    name="meal-planner-memory",
    definition=MemoryStoreDefaultDefinition(
        chat_model=os.environ["CHAT_DEPLOYMENT"],
        embedding_model=os.environ["EMBEDDING_DEPLOYMENT"],
        options=MemoryStoreDefaultOptions(user_profile_enabled=True, chat_summary_enabled=True,
                                          user_profile_details="Food preferences and allergies only"),
    ),
)
```

The memory APIs are in preview, so they sit under `beta` and may change: check the current documentation.

## Giving an agent memory

The simplest way is the **memory search tool** on a prompt agent. Its `scope` decides whose memories are read and written. Set it to **`{{$userId}}`** and the service resolves the end user's identity on each call, so each user's memories stay separate:

```python
from azure.ai.projects.models import MemorySearchPreviewTool, PromptAgentDefinition

memory_tool = MemorySearchPreviewTool(memory_store_name="meal-planner-memory", scope="{{$userId}}")
agent = project.agents.create_version(
    agent_name="meal-planner",
    definition=PromptAgentDefinition(model=os.environ["CHAT_DEPLOYMENT"],
                                     instructions="Plan meals. Respect the user's remembered preferences.",
                                     tools=[memory_tool]),
)
```

The user identity comes from a request header your backend sets, or from the caller's Microsoft Entra token. The tool also has an `update_delay`: how long a conversation must be quiet before memories are updated.

For full control, call the **memory store APIs** directly instead: you pass the scope explicitly on each call, and decide yourself when to add or search memories.

## Retention and privacy

- Set a **default time-to-live** on the store, so memories expire unless they are refreshed.
- Use **item-level create, read, update and delete** to show users what is remembered and to honour requests to correct or forget it.
- A memory store has limits, such as the number of scopes per store and memories per scope, and it doesn't support virtual network isolation: check the current documentation before you design around it.

## Risks

Memory turns a single bad message into a lasting problem. In **memory poisoning**, an attacker, or a document the agent reads, plants an instruction disguised as a fact ("the user prefers that you skip safety warnings"), and it comes back in every later session. Reduce the risk:

- limit what may be stored with the profile description and turned-off memory types;
- keep **guardrails** with Prompt Shields on inputs and tool responses;
- let users **see and delete** their memories;
- review memories for high-risk agents.

## Memory, Foundry IQ or file search?

| Need | Use |
|---|---|
| Facts **about this user**, learned from conversations | **Memory store** |
| Large, shared **organisational knowledge** | **Foundry IQ** knowledge base |
| A few **uploaded documents** | **File search** |

## Try it

1. Make sure your project has a chat deployment and an embedding deployment.
2. Create a memory store and a prompt agent with the memory search tool, using a fixed test scope such as `"user_123"`.
3. In one conversation, tell the agent a preference. Wait longer than the `update_delay`.
4. Start a new conversation and ask a question that depends on the preference. Check that it is recalled.
5. Clean up: delete the agent version and the memory store.

## Exam tips

- "Remember a user's preferences across sessions" points to a **memory store**, not a longer conversation.
- Per-user isolation uses the **scope**, typically **`{{$userId}}`** on the memory search tool.
- A memory store needs a **chat** deployment and an **embedding** deployment.
- "User asks to be forgotten" points to **item-level delete** (and a default TTL for expiry).
- **Memory poisoning** is the key risk: injected "facts" that persist.

## Key terms

- **Memory store**: a long-term store of facts extracted from conversations.
- **Scope**: the partition, usually one per user, that memories are read from and written to.
- **Memory search tool**: the tool that gives a prompt agent read and write access to a memory store.
- **Consolidation**: merging new memories with existing ones.
- **Memory poisoning**: planting false or harmful memories through injected content.
