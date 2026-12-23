# Monitoring and evaluating agents: traces, agent evaluators and error analysis

A customer tells the bike shop that the support agent said their order "doesn't exist". The order is real. Was it the model, the instructions, the tool, or the data? With a plain chat log you can only guess. With **traces**, **agent evaluators** and a habit of **error analysis**, you can see exactly which step failed, measure how often it happens, fix it and prove the fix worked.

## Traces: what happened in one run

A **trace** records every step of one agent run, as a tree of **spans**:

- each **model call**, with its tokens and latency;
- each **tool call**, with the **arguments** the model chose and the **result** that came back;
- **retrieval** steps, such as file search or a knowledge base query;
- **handoffs** between agents in a multi-agent flow.

Foundry uses **OpenTelemetry** and stores traces in the **Application Insights** resource connected to your project. Prompt agents are traced by the service; for your own code, such as a Microsoft Agent Framework app or a hosted agent, you add OpenTelemetry instrumentation that exports to the same Application Insights resource. Recording message content is optional: turn it on in development, and decide carefully in production, because traces then hold customer text.

In the shop's case, the trace shows `get_order_status` called with `order_id: "A1O02"`: the model typed a letter O instead of a zero. The tool worked; the arguments didn't.

## Agent evaluators

Traces explain one run. **Evaluators** measure many runs. Foundry has evaluators built for agents:

| Evaluator | Question it answers |
|---|---|
| **Intent resolution** | Did the agent understand what the user wanted? |
| **Task adherence** | Did it follow its instructions and stay in scope? |
| **Task completion** | Did it actually finish the user's task? |
| **Tool call accuracy** | Were the right tools called with correct arguments? |
| **Tool selection** | Did it choose the right tool for the request? |

Add **groundedness** for answers based on retrieved content, and **risk and safety** evaluators on the final answers. AI-assisted evaluators use a judge model and return a score with a reason.

## Where the test data comes from

- **A test dataset**: your design-time test cases (happy paths, edge cases, attacks) run against the agent.
- **Simulated conversations**: a model plays the user, producing many varied multi-turn conversations to evaluate.
- **Production traces**: **continuous evaluation** scores a sample of real traffic on a schedule, so quality drops show up without waiting for complaints.

Run evaluations in the portal or as cloud evaluations with the Foundry SDK, and compare agent versions side by side before you switch an app to a new version.

## Error analysis

Scores tell you *that* something fails; error analysis tells you *why*:

1. **Collect** the failing runs from the evaluation results.
2. **Group** them by cause. Foundry's **cluster analysis** groups similar failures for you. Typical groups: wrong tool, bad arguments, missing knowledge, unsafe or off-scope output.
3. **Fix** the cause in the right place: instructions (scope, steps), tool schemas (descriptions, parameter formats), knowledge (a missing document), or guardrails.
4. **Re-evaluate** with the same dataset and confirm the group shrinks without new failures elsewhere.

For the shop, the "bad arguments" cluster held twelve order-id mistakes. The fix was a stricter parameter description with a pattern and an example, plus validation in `get_order_status` that returns a clear error the agent can act on.

## Operational monitoring

- The agent's **Monitor** tab in the Foundry portal shows runs, errors, token use and latency over time.
- **Application Insights** dashboards and **Azure Monitor alerts** cover the operational side: alert when the error rate or latency rises, or when evaluation scores from continuous evaluation drop below a threshold.

## The agent optimizer

The **agent optimizer** (preview) uses evaluation results to suggest better instructions and tool descriptions. Treat its suggestions like a colleague's pull request: review them, run them as a new agent version, and compare scores before adopting them.

## Try it

1. Connect Application Insights to your project if you haven't already.
2. Run a few conversations with the `bike-support` agent, including one with a mistyped order id.
3. Open the traces and find the `get_order_status` span: check its arguments and result.
4. Create an evaluation for the agent with tool call accuracy and task adherence, and read the reasons for the lowest scores.
5. Clean up: delete the evaluation runs if you want a tidy project; keep the agent for later labs.

## Exam tips

- "Which tool was called, with which arguments, and how long it took" points to **tracing** in **Application Insights**.
- "Did the agent call the right tools correctly?" is **tool call accuracy**; "did it stay within its instructions?" is **task adherence**.
- "Evaluate real traffic over time" points to **continuous evaluation**.
- "Group similar failures to find the root cause" points to **cluster analysis** in error analysis.
- "Alert when quality or latency degrades" points to **Azure Monitor alerts**.

## Key terms

- **Trace**: the record of one run, made of spans for each step.
- **Span**: one step in a trace, such as a model call or a tool call.
- **Agent evaluator**: an evaluator that scores agent behaviour, such as tool use or task completion.
- **Continuous evaluation**: scheduled evaluation of sampled production traffic.
- **Error analysis**: grouping failures by cause, fixing the cause and re-evaluating.
