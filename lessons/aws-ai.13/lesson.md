# Amazon Bedrock Flows: prompt chains, conditions and reusable nodes

A support team wants every incoming email handled the same way: classify it, answer refund requests from the refund policy, write a short reply to everything else, and return the result to the ticket system. The steps are known in advance, so the team needs a fixed chain of generative AI steps that it can draw, test, version and call from code. That is what Amazon Bedrock Flows is for.

## What Amazon Bedrock Flows is

Amazon Bedrock Flows (formerly Prompt Flows) is a workflow of **nodes** connected by their **inputs and outputs**. You build a flow on a visual canvas in the Amazon Bedrock console, or define it as JSON through the API, the AWS SDKs or infrastructure as code. Data enters at an Input node, passes from node to node, and leaves at one or more Output nodes.

Each connection maps one node's output to the next node's input.

## Node types

| Group | Nodes | What they do |
|---|---|---|
| Start and end | **Input**, **Output** | Receive the flow's input; return its result |
| Generative AI | **Prompt**, **Agent**, **Knowledge Base** | Call a model with a prompt; hand a task to an agent; retrieve from a knowledge base or generate an answer from it |
| Code and services | **Lambda function**, **inline code**, **Lex** | Run your own AWS Lambda function, a short piece of code inside the flow, or an Amazon Lex bot |
| Logic | **Condition**, **Iterator**, **Collector**, **Loop** | Branch on a value; process each item of a list and gather the results; repeat steps until a condition is met |
| Storage | **S3 storage**, **S3 retrieval** | Write data to, or read data from, Amazon S3 |

The node list grows over time, so check the current Amazon Bedrock documentation for every option and its limits.

## Prompt chains with pre- and post-processing

The simplest useful flow is a **sequential prompt chain**: each Prompt node's output feeds the next prompt, for example extract facts, then summarise them, then translate the summary. Short, focused prompts are easier to test.

Around the prompts you can add **pre-processing** and **post-processing** steps. A Lambda function or inline code node can clean the input before the first prompt (remove signatures, normalise dates) and validate or reformat the result after the last one (check the JSON, add a ticket ID).

## Conditions and reusable prompts

A **Condition** node compares its inputs with rules you write, such as `category == "refund"`, and sends the data down the first branch whose condition is true. A **default** branch catches everything else. Put a classification prompt before the condition, ask it for a single word or a small JSON value, and the condition can branch on the model's answer.

A Prompt node can hold its prompt **inline**, or point to a prompt saved in **Amazon Bedrock Prompt Management**. Pointing to a managed prompt version means one reviewed, versioned prompt can be reused across several flows and applications.

## Versions, aliases and InvokeFlow

You edit the flow's **working draft** and test it in the console. When it works:

- create a **version**, an immutable snapshot of the flow;
- create an **alias**, a named pointer such as `prod` that refers to one version;
- applications call the **alias**. To release version 3, you update the `prod` alias; to roll back, you point it at version 2 again. The application code does not change.

Applications call a flow with **InvokeFlow** on the `bedrock-agent-runtime` client. The answer comes back as an event stream.

```python
import boto3

client = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

response = client.invoke_flow(
    flowIdentifier="<flow-id>",
    flowAliasIdentifier="<alias-id>",
    inputs=[{
        "nodeName": "FlowInputNode",
        "nodeOutputName": "document",
        "content": {"document": "I want a refund for order 5512."},
    }],
)

for event in response["responseStream"]:
    if "flowOutputEvent" in event:
        print(event["flowOutputEvent"]["content"]["document"])
    elif "flowCompletionEvent" in event:
        print("Finished:", event["flowCompletionEvent"]["completionReason"])
```

Replace the placeholders with the IDs shown on the flow and alias pages. Use the name of your own Input node if you renamed it. The output is the text from the Output node, then `Finished: SUCCESS`.

## Worked example: email triage

1. **Input** receives the email text.
2. **Prompt (classify)** returns one word: `refund` or `other`.
3. **Condition** checks `category == "refund"`.
4. The refund branch uses a **Knowledge Base** node over the refund policy and a **Prompt** node that writes the reply from the retrieved text.
5. The default branch uses a **Prompt** node that writes a short general reply.
6. Each branch ends at an **Output** node.

The ticket system calls the `prod` alias, which points at version 1.

## Flows, AWS Step Functions or an agent

| Choose | When |
|---|---|
| **Amazon Bedrock Flows** | The steps are known and mostly generative AI: prompts, knowledge bases, simple branches |
| **AWS Step Functions** | General orchestration across many AWS services, long waits, human approval, detailed retries and error handling |
| **An agent** (for example on Amazon Bedrock AgentCore) | The model must choose which tools to call and in what order, based on the request |

The two workflow options combine: a Step Functions workflow can call a flow as one step, and a flow can call an agent as one node.

## Try it

Flows are billed for node transitions in addition to the model calls; a few test runs cost a fraction of a cent. Check the current Amazon Bedrock pricing page.

1. In the Amazon Bedrock console in us-east-1, open **Flows** and choose **Create flow**. Let the console create a service role.
2. Connect Input to a Prompt node that classifies the text as `refund` or `other`, then to a Condition node with two Prompt branches, each ending at an Output node. Pick a low-cost model that Flows supports.
3. Save, then test with a refund email and with a general question. Check which branch ran in the trace.
4. Clean up: delete the flow, and delete the service role in IAM if the console created one.

## Exam tips

- "Fixed sequence of prompts with branching on the model's answer" points to **Amazon Bedrock Flows** with a **Condition** node.
- "Orchestrate many AWS services with waits, retries and human approval" points to **AWS Step Functions**.
- "The model decides which tools to use" points to an **agent**, not a flow.
- Release with **versions and aliases**; applications call the alias.
- "Prompt Flows" is the older name of the same feature.

## Key terms

- **Node**: one step of a flow, with inputs and outputs.
- **Condition node**: a node that sends data down the first branch whose rule is true.
- **Iterator and Collector**: nodes that process list items one at a time and gather the results.
- **Flow alias**: a named pointer to one flow version, called by applications.
- **InvokeFlow**: the runtime API that runs a flow and streams back its output.
