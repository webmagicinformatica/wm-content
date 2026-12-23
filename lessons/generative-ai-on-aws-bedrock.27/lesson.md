# Evaluating agents with AgentCore Evaluations

The Ridgeway Gear agent answers "Your order RG-1042 has shipped" in a friendly, well-written sentence. An answer-quality judge gives it a high score. But the trace shows the agent never called the order tool: it guessed. For agents, a good-looking final answer is not enough. You also need to know whether the agent took the right steps to get there.

## What agents need beyond answer quality

An agent works in steps: it plans, picks tools, passes parameters, reads results and decides what to do next. So you evaluate:

- **tool selection**: did it pick the right tool, or any tool at all?
- **parameters**: did it pass the right order ID, the right category?
- **goal success**: did it finish the customer's task?
- **policy**: did it stay within its rules, for example no refunds without approval?

Answer-quality metrics such as correctness and helpfulness still matter, but they can't see the steps. A guessed answer can be right today and wrong tomorrow; only the steps tell you whether the agent can be trusted next time.

## How AgentCore Evaluations works

**AgentCore Evaluations** scores agent behaviour from **traces**. It works on three levels:

| Level | What it is | Example question |
|---|---|---|
| Session | A whole conversation | Did the customer's problem get solved? |
| Trace | One request and everything it triggered | Was this answer correct and helpful? |
| Span | One step: a model call or tool call | Was this the right tool with the right input? |

It reads traces from agents instrumented with **OpenTelemetry** or **OpenInference**, which includes agents built with Strands Agents and LangGraph, and agents running on Amazon Bedrock AgentCore.

**Evaluators** do the scoring. Built-in evaluators include **helpfulness**, **correctness**, **goal success** and **tool selection accuracy**. You can also write your own, for example "never quotes a delivery date without calling the order tool".

## On-demand and online evaluation

| | On-demand | Online |
|---|---|---|
| When | Before release, on a dataset you choose | Continuously, on live traffic |
| Input | A fixed set of test conversations | A sample of real sessions |
| Use | Compare versions; gate a release | Catch drift and new failure patterns |

Results appear in **AgentCore Observability** in Amazon CloudWatch, next to the traces they came from, so you can jump from a low score to the exact step that caused it. You need both modes: on-demand catches the problems you thought to test for, and online catches the ones real customers find first.

## AgentCore Optimization

**AgentCore Optimization** builds on evaluations. It suggests changes, such as a clearer system prompt or better tool descriptions, and runs **A/B tests** through AgentCore Gateway, so you can compare the current agent and the suggested change on real traffic before you switch.

Treat the suggestions as drafts: test them with on-demand evaluation like any other change.

## Alarms on quality

Set CloudWatch alarms on quality scores the same way you set them on errors and latency. If goal success drops below your usual level, or tool selection accuracy falls after a release, you want to know within hours, not after customer complaints.

## Worked example: the guessing agent

1. Ridgeway Gear runs an **on-demand** evaluation on 25 test conversations before a release.
2. **Correctness** looks fine, but **tool selection accuracy** is low on order questions.
3. The spans show the agent answering from earlier conversation instead of calling `get_order_status`.
4. The team sharpens the tool description ("always call this for any order question; never answer from memory") and reruns: tool selection accuracy rises.
5. After release, an **online** evaluation samples live sessions, with an alarm on goal success.

## Try it

1. If you deployed a harness earlier, open AgentCore Observability in the CloudWatch console and find one trace.
2. Look at its spans: which model call and which tool calls happened?
3. In the AgentCore console, open Evaluations and read the list of built-in evaluators.
4. Write one custom evaluator rule for the Ridgeway Gear agent in plain words.

Nothing new is created, so there is nothing to clean up.

## Common mistakes

- Scoring only the final answer and missing tools that were never called.
- Evaluating before release but never on live traffic.
- Accepting Optimization suggestions without rerunning the test set.
- Alarms on errors and latency, but none on quality.

## Key terms

- **AgentCore Evaluations**: scores agent sessions, traces and spans with evaluators.
- **Span**: one step inside a trace, such as a tool call.
- **Evaluator**: a built-in or custom scorer, such as tool selection accuracy.
- **Online evaluation**: continuous scoring of sampled live traffic.
- **AgentCore Optimization**: suggests prompt and tool-description changes and A/B tests them.
