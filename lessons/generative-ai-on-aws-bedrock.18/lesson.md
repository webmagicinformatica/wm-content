# The AgentCore harness: a managed agent from configuration

Your Strands agent works in CloudShell, but it stops when the script stops, it forgets everything on restart, and nobody else can call it. To put it in front of customers you would need hosting, session isolation, memory, identity and tracing. The Amazon Bedrock AgentCore harness gives you all of that from a few lines of configuration.

## What the harness is

The **harness** turns an agent into configuration. You declare:

- the **model**,
- the **system prompt**,
- the **tools**, plus optional **skills** and **memory**.

AgentCore then runs the agent loop, the compute, memory, identity and tracing for you. Under the hood the harness is powered by Strands Agents, and you can export a harness to Strands code if you outgrow configuration.

## How a session works

Each session runs in its own **isolated microVM**, a small virtual machine with its own filesystem and shell. One customer's session can't see another's.

Sessions are **stateful**. You continue a conversation by sending the same **session ID** again. A new session ID starts fresh. Session IDs must be 33 to 100 characters, so use long, unique IDs such as a UUID, one per customer conversation.

## Tools the harness can use

| Tool type | What it is for |
|---|---|
| AgentCore Gateway targets | Your APIs and Lambda functions as MCP tools |
| Remote MCP servers | Tools someone else already exposes over MCP |
| Built-in Browser and Code Interpreter | Managed, sandboxed web browsing and code execution |
| Inline functions | Pause the agent and return control to your application, for example to ask a human to approve a refund |

Inline functions are the harness version of human-in-the-loop: the agent stops, your application does the step or asks a person, and then the agent continues with the result.

## Models

The harness can use any model from Amazon Bedrock, OpenAI, Google Gemini or a LiteLLM-compatible provider. You can override the model for one invocation, or switch it in the middle of a session.

Managed defaults can change. The CLI's default model is an Anthropic Claude model, which needs the one-time Anthropic first-time-use form. Set the model and the system prompt explicitly so your agent doesn't change behind your back. The labs use a low-cost Amazon Nova model.

## The AgentCore CLI

The CLI is an npm package. It needs Node.js 20.12 or later, Python 3.10 or later and uv.

```bash
npm install -g @aws/agentcore
agentcore --version
agentcore create --name RidgewayDesk --template empty
cd RidgewayDesk
agentcore add harness --name desk \
  --model '{"bedrockModelConfig":{"modelId":"us.amazon.nova-2-lite-v1:0"}}' \
  --system-prompt "You are the Ridgeway Gear help desk agent."
```

`agentcore create` makes the project, and `agentcore add harness` adds a harness to it. The `--model` flag takes a small JSON object; the system prompt is written to `app/desk/system-prompt.md` and the rest of the harness to `app/desk/harness.yaml`, which you can edit and redeploy. Run `agentcore create` without flags and its wizard walks you through the same choices.

```bash
agentcore deploy
agentcore status
agentcore invoke --harness desk \
  --session-id ridgeway-asha-session-0000000000001 \
  --prompt "Hi, I'm Asha and my boot size is 43."
```

The first `agentcore deploy` bootstraps AWS CDK in the account and takes a few minutes. `agentcore status` shows what is deployed. Other useful commands are `agentcore dev --mode browser` for local testing, and `agentcore logs harness --name desk` and `agentcore traces harness list --name desk` to see what happened on each call.

To tear everything down, run both commands from the project folder:

```bash
agentcore remove all --yes
agentcore deploy --yes
```

The first removes the resources from the project; the second applies that change to your account.

## Versions, endpoints and cost

A harness has **versions** and **named endpoints**. Point an endpoint such as `prod` at a tested version; to roll back, point it at the previous version. Your application keeps calling the same endpoint.

There is **no separate charge for the harness**. You pay for the AgentCore capabilities the agent uses and for model tokens. Check the AgentCore pricing page for current rates.

## Worked example: memory within a session

1. Invoke `desk` with session ID A: "Hi, I'm Asha and my boot size is 43."
2. Invoke again with session ID A: "What size boots do I wear?" The agent answers 43, because the session keeps its state.
3. Invoke with a new session ID B and ask the same question. B starts with no conversation history.

Remembering a customer *across* sessions is the job of long-term memory. A new harness gets **managed memory** from AgentCore Memory by default: it extracts facts and preferences in the background and brings them back in later sessions, scoped by an **actor ID**. Your application passes a different `actorId` for each customer when it calls the InvokeHarness API, so one customer's facts never reach another.

## Try it

1. In CloudShell, check `node --version` (20.12 or later), install the CLI and run `agentcore --version`.
2. Run `agentcore create --name RidgewayDesk --template empty`, then `agentcore add harness` with a Nova model and a help-desk system prompt.
3. Run `agentcore deploy`, then `agentcore status`.
4. Invoke twice with one session ID and once with another, and compare what the agent remembers.
5. Clean up: `agentcore remove all --yes`, then `agentcore deploy --yes`.

## Common mistakes

- Leaving the default model in place, then hitting the Anthropic first-time-use form or an unexpected model change.
- Creating a new session ID on every request, so the agent never remembers anything.
- Running only `agentcore remove all` and forgetting the `agentcore deploy` that applies it.
- Pointing applications at a version instead of a named endpoint, which makes rollback a code change.

## Key terms

- **Harness**: a managed agent defined by configuration in Amazon Bedrock AgentCore.
- **Session ID**: identifies one stateful conversation; reuse it to continue.
- **microVM**: the isolated virtual machine each session runs in.
- **Inline function**: a tool that returns control to your application.
- **Named endpoint**: a stable name that points at one harness version.
