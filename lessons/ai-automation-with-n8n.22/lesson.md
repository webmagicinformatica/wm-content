# Memory and the Chat Trigger: agents that hold a conversation

A customer types "What is my order status?" and gets a good answer. Then they type "And when will it arrive?" and the agent replies, "Which order do you mean?" Each message reached the agent on its own, with no memory of the one before. A real conversation needs two things: a chat window to talk in, and memory to connect the messages.

## The Chat Trigger

The **Chat Trigger** starts a workflow each time someone sends a chat message. Connect it to an AI Agent and the agent receives the message as its prompt automatically.

- **While you build**, open the chat panel in the editor and type messages to test. Leave **Make Chat Publicly Available** turned off.
- **When you are ready**, turn **Make Chat Publicly Available** on and publish the workflow. Choose a **Mode**: **Hosted Chat** gives you a chat page that n8n serves; **Embedded Chat** is for your own website, using n8n's chat widget or your own interface calling the node's **Chat URL**.
- **Authentication** decides who may use a public chat: **None** (anyone with the link), **Basic Auth** (one shared username and password), or **n8n User Auth** (only people logged in to your n8n).

Every message runs the workflow once. A conversation of ten messages is ten executions, which matters if your plan counts executions.

## Without memory, every message is new

A chat model does not remember anything between calls. Each time, it sees only the text you send it. Memory is the part that sends the recent conversation along with the new message, so "it" and "that order" make sense.

**Simple Memory** is the easiest memory sub-node. Connect it to the AI Agent's **Memory** connector. It keeps the most recent messages of each conversation inside your n8n instance; you don't need a database. Two settings matter:

| Setting | What it does |
|---|---|
| Session ID (session key) | Which conversation the messages belong to |
| Context Window Length | How many past interactions are sent to the model |

## The session id

Many people can chat at once. The **session id** keeps their histories apart. The Chat Trigger gives every chat a session id, and Simple Memory uses it automatically. If your agent starts from something else, such as a Telegram message or a form, define your own key: the customer's email or chat id works well. If two Simple Memory nodes in one workflow need separate histories, give them different session ids, because by default they share the same memory.

A fixed test key such as `my_test_session` is fine while building. Replace it before you publish, or every user will share one conversation.

## Context window length: more is not always better

The context window length sets how many past interactions go to the model with each new message. It is tempting to set it high, but:

- **Cost**: every past message is sent again on every call, so long windows use more tokens.
- **Confusion**: old, unrelated turns can pull the model off track or make it repeat earlier answers.
- **Speed**: more text takes longer to process.

For a support chat, a window of about 10 is a sensible start. Raise it only if the agent forgets things it needs.

## Memory for production

Simple Memory is meant for getting started. It lives inside the running n8n instance, and the documentation warns that it doesn't work for published workflows when n8n runs in queue mode (several workers), because messages may reach different workers. For production, use a memory node that stores history in a database you run, such as **Postgres Chat Memory** or **Redis Chat Memory**; n8n has others too.

If you use the hosted chat's **Load Previous Session** option, connect the Chat Trigger and the agent to the same memory node, so both see one history.

## Privacy: chat history is personal data

People type names, emails, order numbers and complaints into chats. Treat that history as personal data:

- Keep it only as long as the conversation needs it. Persistent memory should have a clean-up rule.
- Don't put more in the system message or memory than the job needs.
- Protect public chats with authentication when they show customer data.
- On a free model tier whose terms may allow data use for product improvement, don't send real personal data.

## Worked example

A chat window on the support desk:

1. The user types "What is my order status? My email is asha@example.com." The agent calls its find tool, finds the request and answers.
2. The user types "And when will it arrive?" Simple Memory sends the first question and answer along with it, under the same session id. The agent knows which order "it" is and answers without asking again.

Open the Simple Memory sub-node's output in the logs and you can see both turns stored under one session id.

## Try it

1. Open your `AI sandbox` workflow and add a **Chat Trigger**, then an **AI Agent** with your chat model and a Calculator tool.
2. Open the chat panel and type "My budget is 4,000." Then type "What is 15 percent of my budget?" Without memory, the agent can't know the budget.
3. Connect **Simple Memory** to the **Memory** connector, with a context window length of 10.
4. Repeat both messages. Now the second answer uses the budget.
5. Open the logs and find the session id on the memory step.
6. Clean up: remove the Chat Trigger and agent from the sandbox, or keep them for experiments.

## Common mistakes

- Expecting the agent to remember without a memory node.
- A fixed session key in a published chat, so users share one history.
- A very long context window, which costs more and confuses the model.
- Making a chat public with no authentication while it can read customer data.
- Using Simple Memory in a queue-mode production setup.

## Key terms

- **Chat Trigger**: starts a workflow for each chat message; hosted or embedded when public.
- **Simple Memory**: keeps recent messages of each session inside n8n.
- **Session id**: the key that says which conversation a message belongs to.
- **Context window length**: how many past interactions are sent with each new message.
- **Persistent memory**: chat memory stored in a database, such as Postgres or Redis.
