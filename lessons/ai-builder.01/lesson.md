# From AI demo to real product: the six gaps

You build a chatbot over a weekend. You ask it three friendly questions, it answers all three well, and everyone in the meeting is impressed. A month later it is live, and the support team is unhappy: some answers are invented, some requests time out, the bill is higher than anyone expected, and nobody can say whether last week's prompt change made things better or worse.

Nothing was wrong with the demo. A demo and a product are simply different jobs.

## Demo versus product

A demo answers a few friendly questions, once, while you watch. A product answers thousands of messy questions every day, from people you will never meet, within a budget, safely, and it should get better over time.

Think of a test drive on an empty road. The car works. Now imagine running a taxi service with the same car: fuel bills, breakdowns, rush hour, angry passengers and safety inspections. The car is the same; everything around it is new work.

| | Demo | Product |
|---|---|---|
| Questions | A few, chosen by you | Thousands, written by strangers |
| Failure | You retry by hand | Users see errors or wrong answers |
| Cost | A few calls | Every call, every day, on a bill |
| Quality | "Looks fine" | Measured, tracked, improved |
| Risk | None | Private data, misuse, the law |

## The six gaps

Between the demo and the product sit six gaps. Use them as a checklist for any AI feature.

1. **Reliability.** Model APIs time out, hit rate limits and sometimes return output in the wrong shape. A product retries what is temporary, validates what comes back and fails gracefully.
2. **Grounding.** A model answers from its training data unless you give it your own documents. A product answers from *your* help pages, policies and records, and shows its sources.
3. **Measurement.** "Looks fine" is not a test. A product has an evaluation set: real questions with known good answers, run after every change.
4. **Actions.** Once the assistant can do things (issue a refund, change an order), it needs permissions, approvals for risky steps and hard limits in code.
5. **Operations.** Someone has to deploy it, trace what happened on a bad request, and watch cost and latency every day.
6. **Safety.** Users and documents can carry prompt injection, conversations contain personal data, and privacy and AI laws apply.

A useful habit: when something goes wrong, name the gap first. "The answer quoted a return window we don't offer" is a grounding gap. "Last Tuesday's change broke order questions and nobody noticed" is a measurement gap. Naming the gap tells you which kind of fix to reach for.

## The project: the TrailMart Support Copilot

You will close each gap on one project: the **TrailMart Support Copilot**, a support assistant for a fictional online shop that sells outdoor gear. It answers questions about returns, delivery and products from TrailMart's help centre, looks up orders, and drafts replies for the support team. You build it step by step in your own GitHub repository, in a GitHub Codespace.

## Provider-neutral by design

The labs use one small client that talks to the **OpenAI-compatible chat completions API**. Many providers and local servers accept this format. In the labs, small open models run locally in **Ollama**, so you need no paid key. Change three settings (base URL, model name and key) and the same code calls Claude, OpenAI, Gemini or another provider that offers a compatible endpoint. Compatibility layers differ in what they support (structured output and usage reporting, for example), so check each provider's compatibility notes. Model names in this material are examples, never recommendations.

## The road map

The topics follow the gaps, in this order:

- **Setup**: a reproducible Python project, keys handled safely, cost guardrails.
- **Model APIs**: streaming, structured output, errors and retries, cost reduction (reliability).
- **Prompts and context**: system prompts as specifications, context engineering, chains and versioned prompts.
- **RAG**: parsing, chunking, hybrid search, reranking and citations (grounding).
- **Evaluation**: golden sets, judges and regression tests in CI (measurement).
- **Agents, MCP and skills**: tools, approvals and limits (actions).
- **Documents**: extracting data from invoices and forms.
- **Shipping**: an API, a UI, containers, tracing, cost reports and a cloud deploy (operations).
- **Security**: prompt injection, private data and the law (safety).
- **Open models**: comparing local models and a small fine-tune.
- **Capstones**: three projects that put it all together.

## Worked example: triage a complaint with the gaps

The support lead writes: "The bot told a customer their order TM-48213 was delivered. It wasn't, and the customer was charged twice for a retry." Walk the checklist:

- Reliability: a retry after a timeout repeated an action. Retries must be safe to repeat.
- Grounding: the bot stated an order status it never looked up. Order facts must come from a tool, not from memory.
- Actions: a charge happened with no approval step.
- Measurement: no test covered order-status questions.

One complaint, four gaps. Each one has a different owner and a different fix.

## Try it

1. Pick an AI feature you have seen or built, even a small one.
2. Write the six gap names down the side of a page.
3. For each gap, write one thing that could go wrong for that feature, and one sign you would see in logs or user complaints.
4. Mark the gap you think is weakest. Keep the page; you will close that gap later.

## Common mistakes

- Treating a good demo as proof of quality. Three questions say nothing about the thousandth.
- Fixing every problem with a bigger model. Most gaps are engineering problems: retries, retrieval, tests, limits.
- Adding actions before measurement. If you can't measure answers, you can't safely let the assistant act.
- Tying the code to one provider's SDK on day one, then finding that switching costs weeks.

## Key terms

- **Demo**: a working example shown under friendly conditions.
- **Grounding**: making answers come from supplied sources rather than the model's memory.
- **Evaluation set**: questions with known good answers, used to measure quality after each change.
- **OpenAI-compatible API**: the common request and response format for chat completions that many providers and local servers accept.
- **Ollama**: a tool that runs open models locally behind an HTTP API.
