# Bedrock Agents Classic: action groups, knowledge bases, return of control and collaboration

An exam scenario describes a support agent that answers policy questions from documents, looks up orders through an AWS Lambda function, and must let the company's own application approve every refund. Most of those scenarios were written around Amazon Bedrock Agents, a managed agent service. You need its vocabulary to answer them, and you need to know where the service stands today.

## Status in 2026

Amazon Bedrock Agents is now called **Amazon Bedrock Agents Classic**. It has been **closed to new customers since 30 July 2026**. Accounts that already use it keep their agents, and those agents keep running. For new work, AWS recommends **Amazon Bedrock AgentCore**, which hosts agents built with any framework. The concepts below still appear in the exam and map closely onto AgentCore and open-source frameworks, so learn them as patterns.

## What an agent is made of

| Part | What it does |
|---|---|
| **Instructions** | Natural-language description of the agent's job, tone and rules |
| **Foundation model** | Plans the steps and writes the answers |
| **Action groups** | The actions the agent can take |
| **Knowledge bases** | Amazon Bedrock Knowledge Bases the agent can search for answers |
| **Guardrail** (optional) | Amazon Bedrock Guardrails applied to input and output |

An **action group** describes actions in one of two ways:

- an **OpenAPI schema**: API paths, methods and parameters, for actions that look like a REST API;
- **function details**: a simple list of functions with their parameters.

Behind the action group sits an **AWS Lambda function** that runs the action. The agent picks the action and fills in the parameters, calls the function, and reads the response. Give that function a narrow execution role, as with any tool.

## Orchestration and traces

For each request the agent runs a loop: understand the request, decide whether to call an action or search a knowledge base, read the result, and repeat until it can answer. With tracing turned on, the response includes a **trace** of each step:

- **Pre-processing**: checks and classifies the user input.
- **Orchestration**: the reasoning, the action group calls with their inputs and outputs, and knowledge base lookups.
- **Post-processing**: shapes the final answer.

Traces are how you debug an agent: they show which action it chose, with which parameters, and why. They are also part of transparency, because you can show reviewers how an answer was produced.

## Return of control

Sometimes you do not want the agent to call Lambda at all. With **return of control**, the action group is set to return control instead of invoking a function. When the agent chooses that action, `InvokeAgent` returns a `returnControl` event with the action name and the parameters. Your application then:

1. runs the action itself, with its own checks, user interface or approvals;
2. calls `InvokeAgent` again in the same session, passing the results in `sessionState` (`returnControlInvocationResults`, with the `invocationId` it received).

Choose return of control when the action must run inside your application: it needs the user's own session, a confirmation screen, a system Lambda cannot reach, or a human approval step.

## Multi-agent collaboration

One agent with many tools becomes hard to steer. **Multi-agent collaboration** splits the work: a **supervisor agent** coordinates several **collaborator agents**, each with its own instructions and tools.

| Mode | How it works | Good for |
|---|---|---|
| **Supervisor** | The supervisor breaks the request into parts, calls collaborators, and combines their answers | Complex requests that need several specialists |
| **Supervisor with routing** | Simple requests go straight to the right collaborator; complex ones fall back to full supervision | Mostly simple requests, where lower latency matters |

## Versions and aliases

You edit an agent's **working draft**. When it is ready, you create a **version**, an immutable snapshot, and point an **alias** such as `prod` at it. Applications call the alias. To release, point the alias at a new version; to roll back, point it back. Applications never change their code.

## Worked example

```python
import uuid
import boto3

rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

response = rt.invoke_agent(
    agentId="<agent-id>",
    agentAliasId="<agent-alias-id>",
    sessionId=str(uuid.uuid4()),
    inputText="Please refund order A100.",
    enableTrace=True,
)
for event in response["completion"]:
    if "chunk" in event:
        print(event["chunk"]["bytes"].decode())
    elif "trace" in event:
        print("trace step:", list(event["trace"]["trace"].keys()))
    elif "returnControl" in event:
        print("your app must run:", event["returnControl"]["invocationInputs"])
```

The response is a stream of events. Text arrives in `chunk` events, each trace step in a `trace` event such as `orchestrationTrace`, and a refund action set to return control arrives as a `returnControl` event with its parameters. This runs only in an account that already has an agent; use your own agent and alias IDs.

## Try it

1. If your account already uses Agents Classic, open **Amazon Bedrock > Agents**, choose an agent and open the **Test** panel.
2. Ask a question that needs an action, then open the trace and find the orchestration step that chose the action and its parameters.
3. If your account has no agents, you cannot create one now: study the worked example and the trace structure instead, and build new agents with Amazon Bedrock AgentCore.
4. Clean up: nothing was created.

## Exam tips

- Action groups are defined by an **OpenAPI schema** or **function details**, and run through **AWS Lambda** unless set to return control.
- "The application must run the action itself, for approval or its own session" points to **return of control**.
- "Several specialised agents, one entry point" points to **multi-agent collaboration** with a supervisor; routing mode for mostly simple requests.
- Debug wrong actions or parameters with the **trace**; release and roll back with **versions and aliases**.
- Agents Classic is closed to new customers; for a new build the answer is Amazon Bedrock AgentCore.

## Key terms

- **Action group**: a set of actions an agent can take, with a schema and an executor.
- **Return of control**: the agent returns the chosen action and parameters to your application instead of calling Lambda.
- **Supervisor agent**: an agent that coordinates collaborator agents.
- **Trace**: the step-by-step record of an agent's reasoning and actions.
- **Alias**: a stable pointer to an agent version.
