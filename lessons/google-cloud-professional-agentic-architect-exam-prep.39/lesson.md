# Domain-by-domain final review for the Agentic Architect exam

A week before the exam, a practice question describes a support agent, a strict budget and a rule about refunds. Four answers all look reasonable, and you need to choose quickly. More memorising will not help much at this stage. What helps is knowing the few decisions each domain tests, and the words in a question that settle them.

This review walks through the five exam domains in order. Each one comes down to three or four decisions you should be able to make without hesitating.

## Why review by decision

The multiple-choice part of the Professional Agentic Architect exam tests design choices more than recall. Most questions describe a team, a constraint and a goal, then ask what you should do. Reviewing by decision (when do I choose this over that?) matches the shape of those questions.

The current exam length, question count, fee and languages change. Check them on the official certification page.

| Domain | Approx. weight | What it decides |
|---|---|---|
| Building agents using low-code tools | ~13% | Which low-code tool, and how to steer and ground it |
| Using coding agents for application development | ~17% | How to connect, contain and customise a coding agent |
| Developing custom agents | ~33% | Model, memory, retrieval, identity and orchestration |
| Evaluating and deploying agentic workflows | ~22% | How to test, where to run, how to debug |
| Securing and governing agentic workflows | ~15% | Who may do what, what gets screened, who approves |

Custom agents carry about a third of the weight, so give that domain about a third of your revision time.

## Low-code agents

- **Regulated, step-by-step customer journey**: CX Agent Studio. Pages are states. Transition routes move between pages on intents or conditions. Event handlers deal with no-match and no-input.
- **Business users building agents over company data**: Workflow Builder (formerly Agent Designer) in Gemini Enterprise. When you need custom logic, tests or deployment control, hand off to the Agent Development Kit (ADK).
- **Keeping an agent on task**: a system instruction with role, scope, tone, refusal rules and output format, plus two or three few-shot examples that cover the edge cases.
- **Answers from company documents**: Agent Search (formerly Vertex AI Search). It grounds answers with citations and returns results that respect each user's own permissions.

## Coding agents

- **Connections**: MCP servers run locally over standard input and output (stdio) or remotely over HTTP. Limit what the agent may call with allow and deny lists and approval prompts.
- **Containment**: run the agent in a sandbox, such as Cloud Workstations inside your VPC, GKE Sandbox for isolated pods, or Antigravity's own sandboxing. Add network egress limits and short-lived credentials.
- **Customisation**: rules are conventions the agent always follows. Hooks run commands before or after its actions. Subagents are focused helpers with their own instructions and tools. Keep all of them in the repository so they are reviewed like code.
- **Agents CLI**: creates, runs, deploys and manages agents from the terminal, in agent mode or human mode.

## Custom agents

- **Model choice**: a small language model for routine, fast steps; a large one for deep reasoning. Managed models on Agent Platform leave you less to operate. Self-hosting open models on GKE or Cloud Run gives you control over data and licences.
- **ADK basics**: `root_agent` is the entry point. Use `adk web` for a test UI and `adk api_server` to serve the agent over HTTP. Tool names and descriptions decide whether the model picks the right tool.
- **Memory**: session state holds one conversation. Memory Bank keeps facts across sessions. Use managed sessions in production. Secrets belong in neither.
- **Retrieval**: embed documents and queries with the same model, rerank the results, and measure retrieval before you blame the model. Choose Vector Search for very large scale, Agent Search for enterprise search with permissions, and database vector features when the data already lives in that database.
- **Identity and protocols**: give each agent its own Agent Identity with least-privilege roles, not a shared service account or a user's keys. Use MCP when an agent calls tools, and Agent2Agent (A2A) when one agent delegates work to another through its agent card.
- **Workflow patterns**: sequential for a fixed order, parallel for independent steps, and loop for refine until good, always with a stopping condition.

## Evaluation and deployment

- **Test sets**: golden examples with expected answers and expected tool calls, plus ambiguous, out-of-scope and adversarial edge cases.
- **Tooling**: ADK evalsets and `adk eval` check trajectories and responses. The Gen AI evaluation service scores answers at scale. Check any custom autorater against human labels before you trust it. Run the evalset on every pull request so a regression is blocked before it ships.
- **Runtime**: Agent Runtime (formerly Agent Engine) for managed hosting with sessions and memory; Cloud Run for containers behind your own API that scale to zero; GKE for full control and GPUs.
- **Troubleshooting**: trace first. A repeated tool call is a reasoning loop: set step limits and return clearer tool errors. A long span in Cloud Trace is a slow tool: add timeouts or caching. Answers that change after a data, prompt or model update point to drift: pin versions and re-evaluate. Quota errors and outages are system failures: retry with backoff.

## Security and governance

- **OAuth 2.0**: client credentials for the agent's own access; the authorisation code flow when the agent works with a user's data, with that user's consent. Never paste API keys into prompts or instructions.
- **Principal Access Boundary (PAB)**: limits which resources an identity is eligible to reach, on top of its roles.
- **Agent Gateway**: sees and controls traffic between agents, tools and models.
- **Model Armor**: screens prompts and responses for prompt injection, sensitive data and harmful content.
- **Human-in-the-loop (HITL)**: an approval step before refunds, deletes, payments or emails.
- **Governance lifecycle**: register, review, approve, monitor, retire.

After the multiple-choice part, candidates who pass it move on to a set of hands-on labs. Practise in a real project, the way you built the support-desk agent, and check the certification page for the current format.

## Worked example

Scenario: a support agent calls the same ticket lookup tool again and again until the request times out. What should you do first?

1. **Name the domain.** This is troubleshooting, under evaluating and deploying.
2. **Find the deciding words.** Again and again points to a reasoning loop, not a slow tool.
3. **Pick the answer.** Set a step limit and return a clearer tool error the model can act on. Then add the case to your evalset.
4. **Eliminate the rest.** A bigger model costs more and does not stop the loop. More replicas only scale the problem.

## Try it

1. Write the five domain names on one page.
2. Under each, list the three decisions you feel least sure about.
3. For each decision, write in one line the requirement that would make you choose it.
4. Re-read the matching notes and redo the quiz questions on that topic.
5. Give the custom agents domain extra time, because it carries the most weight.

Nothing is created in your project, so there is nothing to clean up.

## Common mistakes

- Spending equal time on every domain instead of following the weights.
- Answering with old product names in mind: Agent Runtime was Agent Engine, Agent Search was Vertex AI Search, and Workflow Builder was Agent Designer.
- Choosing the most powerful option instead of the one that meets the stated requirement.
- Mixing up MCP (agent to tools) and A2A (agent to agent), or a PAB policy and a role grant.

## Key terms

- **Domain**: one of the five weighted areas of the exam guide.
- **Deciding requirement**: the phrase in a scenario that rules out every answer but one.
- **Golden data**: test inputs with the expected answer and expected tool calls.
- **Trajectory**: the sequence of tool calls an agent makes for one request.
- **Principal Access Boundary (PAB)**: a policy that limits which resources an identity can ever reach.
- **Human-in-the-loop (HITL)**: a person approves a high-risk action before the agent runs it.
