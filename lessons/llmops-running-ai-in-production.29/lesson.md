# OWASP risks for LLM and agentic applications

Your team is about to launch the helpdesk and a security reviewer asks: "Have you threat-modelled it?" You have guardrails, evals and least-privilege keys, but no list of what you checked against. The OWASP GenAI Security Project publishes exactly that list, and using it turns a vague security conversation into a checklist you can work through component by component.

## The lists

The **OWASP GenAI Security Project** (part of OWASP, the open community best known for the web application Top 10) maintains:

- the **Top 10 for LLM Applications**: a 2025 edition, updated in a 2026 edition;
- the **Top 10 for Agentic Applications**: first released in December 2025, for systems where models plan and act with tools.

Names and order change between editions, so check the current lists on the OWASP GenAI Security Project site before a review.

## The LLM application risks

The 2025 edition, in order:

| ID | Risk | One-line meaning |
|---|---|---|
| LLM01 | Prompt Injection | Input changes the model's behaviour against your intent |
| LLM02 | Sensitive Information Disclosure | The model reveals personal, secret or confidential data |
| LLM03 | Supply Chain | Compromised models, packages, datasets or services |
| LLM04 | Data and Model Poisoning | Tampered training, fine-tuning or retrieval data |
| LLM05 | Improper Output Handling | Model output used unchecked, for example as HTML, SQL or a shell command |
| LLM06 | Excessive Agency | The model can do more than the feature needs |
| LLM07 | System Prompt Leakage | Secrets or logic in the system prompt get revealed |
| LLM08 | Vector and Embedding Weaknesses | Weak access control or poisoning in the retrieval store |
| LLM09 | Misinformation | Confident, wrong answers that people rely on |
| LLM10 | Unbounded Consumption | Runaway tokens, cost or denial of service |

In the 2026 edition, prompt injection and sensitive information disclosure are still first and second.

## The agentic risks

Agents act, not just answer, so the agentic list focuses on what goes wrong when a model plans and uses tools on its own. It starts with **agent goal hijack** (ASI01): an attacker redirects what the agent is trying to achieve, often through injected content. Others include **tool misuse**, **identity and privilege abuse** (an agent using credentials beyond its task) and **cascading failures**, where one agent's error spreads through others. Agents in production have their own topic later.

## Using the lists in a design review

A Top 10 is not a compliance certificate. It is a prompt for a structured conversation. For each risk, ask:

1. **Where could this happen in our system?** Name the component.
2. **Which control covers it?** Name the guardrail, permission, test or process.
3. **How do we know the control works?** Point to the eval, test or alert.
4. **What's missing?** Create an item with an owner.

Do it with the architecture diagram on the screen, pinning risk tags to components.

## Worked example: the helpdesk

| Component | Risks | Controls |
|---|---|---|
| `/ask` input | LLM01 prompt injection, LLM10 unbounded consumption | Input guardrail, length limit, per-user token budget |
| Help articles (retrieval) | LLM04 poisoning, LLM08 embedding weaknesses, indirect injection | Articles edited only through reviewed pull requests; retrieved-content checks |
| System prompt | LLM07 leakage | No secrets in prompts; output check for prompt markers |
| Model output | LLM02 disclosure, LLM05 improper output handling, LLM09 misinformation | Output redaction, answers rendered as text not HTML, citations, groundedness evals |
| `/triage` JSON | LLM05, LLM06 | Pydantic schema with enums; no tools |
| Dependencies and gateway | LLM03 supply chain | Pinned versions and image digests, scanning |

The review finds one gap: help articles can be edited by anyone on the support team without review. That becomes an issue with an owner.

## Try it

1. Draw the components of an LLM feature you know.
2. For each of the ten LLM risks, write where it could occur, or "not applicable" with a reason.
3. Name the control and the evidence for each applicable risk.
4. If the feature uses tools, repeat the exercise for goal hijack, tool misuse and privilege abuse.

## Common mistakes

- Treating the Top 10 as a box to tick rather than a set of questions.
- Reviewing only the model and prompt, not retrieval data, tools and dependencies.
- Using an old edition from memory instead of the current list.
- Listing controls with no evidence that they work.
- Ignoring the agentic list because "it's just a chatbot" that already calls tools.

## Key terms

- **OWASP GenAI Security Project**: the OWASP initiative that publishes the LLM and agentic Top 10 lists.
- **Threat modelling**: systematically asking what can go wrong, where, and what prevents it.
- **Improper output handling**: trusting model output in code, HTML, SQL or commands.
- **Excessive agency**: more permissions or autonomy than a feature needs.
- **Agent goal hijack**: redirecting an agent's objective, the first agentic risk.
