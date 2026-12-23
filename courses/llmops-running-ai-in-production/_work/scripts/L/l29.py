import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.29"
TITLE = "OWASP risks for LLM and agentic applications"
notes = r'''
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
'''
lines = [
 ("t1","title","The helpdesk is ready to launch, and a security reviewer asks: have you threat-modelled it? You have guardrails, evals and scoped keys, but no list of what you checked against."),
 ("t2","title","The OWASP GenAI Security Project publishes exactly that list. Used well, it turns a vague security conversation into a checklist you work through component by component."),
 ("l1","lists","OWASP is the open community best known for the web application Top 10, and its GenAI project maintains two lists. The Top 10 for LLM Applications has a twenty twenty-five edition, updated in a twenty twenty-six edition.", {"cap":"OWASP is the open community best known for the web application Top 10, and its GenAI project maintains two lists. The Top 10 for LLM Applications has a 2025 edition, updated in a 2026 edition."}),
 ("l2","lists","Since December twenty twenty-five there is also a Top 10 for Agentic Applications, for systems where models plan and act with tools. Names and order change between editions, so check the current lists before a review.", {"cap":"Since December 2025 there is also a Top 10 for Agentic Applications, for systems where models plan and act with tools. Names and order change between editions, so check the current lists before a review."}),
 ("m1","llm","At the top of the LLM list are prompt injection, and sensitive information disclosure, where the model reveals personal, secret or confidential data. They are still first and second in the newest edition."),
 ("m2","llm","Then supply chain, and data and model poisoning, which includes tampered retrieval data. Improper output handling means using model output unchecked, for example as HTML or a shell command."),
 ("m3","llm","Excessive agency means the model can do more than the feature needs. System prompt leakage, and vector and embedding weaknesses in the retrieval store, follow."),
 ("m4","llm","The list ends with misinformation, confident wrong answers people rely on, and unbounded consumption, which covers runaway tokens, cost and denial of service."),
 ("a1","agentic","The agentic list focuses on what goes wrong when a model plans and uses tools on its own. It starts with agent goal hijack, where an attacker redirects what the agent is trying to achieve."),
 ("a2","agentic","Others include tool misuse, identity and privilege abuse, where an agent uses credentials beyond its task, and cascading failures, where one agent's error spreads through others."),
 ("a3","agentic","Even a helpdesk that only calls one tool is an agent in this sense, so if your feature uses tools at all, walk through the agentic list as well."),
 ("u1","use","A Top 10 isn't a certificate. It's a set of questions. For each risk, ask where it could happen in your system, and name the component."),
 ("u2","use","Then ask which control covers it, and how you know the control works: point to the eval, test or alert. Anything missing becomes an item with an owner."),
 ("u3","use","Run the review with the architecture diagram on the screen, pinning risk tags to the components as you go."),
 ("w1","example","Here's the helpdesk. The ask endpoint carries prompt injection and unbounded consumption, covered by the input guardrail and the per-user token budget."),
 ("w2","example","The help articles carry poisoning and indirect injection. The system prompt carries leakage, covered by keeping secrets out of it and an output check for prompt markers."),
 ("w3","example","Model output carries disclosure, improper handling and misinformation, covered by redaction, rendering answers as plain text, and groundedness evals. Dependencies carry supply chain risk."),
 ("w4","example","The review finds one gap. Anyone on the support team can edit help articles without review, so a poisoned article would go straight into answers. That becomes an issue with an owner."),
 ("w5","example","Notice what made this useful. Every risk was tied to a component, a named control and some evidence, so the one real gap stood out instead of hiding in a long document."),
 ("q1","quiz","Quick question. The helpdesk inserts model output directly into a web page as HTML. Which OWASP risk is this?"),
 ("q2","quiz","Improper output handling. Model output is untrusted input to the next system, so render it as text or sanitise it first."),
 ("r1","recap","So, OWASP publishes a Top 10 for LLM applications and one for agentic applications, and both change between editions."),
 ("r2","recap","Prompt injection and sensitive information disclosure stay at the top, and agent goal hijack leads the agentic list."),
 ("r3","recap","Use them as questions in a design review: where, which control, what evidence, and who owns each gap."),
 ("o1","outro","Next, we'll look at secrets: what not to hard-code, and where to keep them."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["A threat-modelling checklist for AI features"]},
 {"id":"lists","template":"bullets","title":"The OWASP GenAI lists",
  "items":["Top 10 for **LLM Applications**","Top 10 for **Agentic Applications**","Check the **current edition**"],
  "cues":[("l1","LLM"),("l2","agentic"),("l2","check")]},
 {"id":"llm","template":"bullets","title":"LLM application risks",
  "items":["**Prompt injection**, **sensitive data** disclosure","Supply chain, **poisoning**, output handling","**Excessive agency**, prompt leakage, vectors","**Misinformation**, **unbounded consumption**"],
  "cues":[("m1","injection"),("m2","supply"),("m3","excessive"),("m4","misinformation")]},
 {"id":"agentic","template":"bullets","title":"Agentic risks",
  "items":["**Agent goal hijack** first","**Tool misuse**","**Identity** and privilege abuse","**Cascading** failures"],
  "cues":[("a1","hijack"),("a2","tool"),("a2","identity"),("a2","cascading")]},
 {"id":"use","template":"bullets","title":"Four questions per risk",
  "items":["**Where** could it happen?","Which **control** covers it?","What **evidence** shows it works?","Which **gap** needs an owner?"],
  "cues":[("u1","where"),("u2","control"),("u2","point"),("u2","missing")]},
 {"id":"example","template":"diagram","title":"Risks pinned to the helpdesk",
  "items":["/ask input: injection, consumption","Help articles: poisoning","System prompt: leakage","Model output: disclosure, misinformation"],
  "cues":[("w1","ask"),("w2","articles"),("w2","system"),("w3","output")]},
 {"id":"quiz","template":"quiz","title":"Model output is inserted into a web page as raw HTML. Which OWASP risk?",
  "items":["Excessive agency","Improper output handling","System prompt leakage","Data and model poisoning"],"answer":"B",
  "cues":[("q2","improper")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**LLM** and **agentic** Top 10 lists","Injection and disclosure **on top**","Questions with **controls** and **owners**"],
  "cues":[("r1","OWASP"),("r2","injection"),("r3","questions")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: secrets, and where to keep them"]},
]
yt = {"summary":"The OWASP GenAI Security Project's Top 10 lists for LLM and agentic applications make a practical threat-modelling checklist. This lesson walks through the LLM risks from prompt injection to unbounded consumption, the agentic risks led by agent goal hijack, and how to use both in a design review by pinning risks, controls and owners to each component.",
      "hashtags":["LLMOps","OWASP"],
      "tags":["OWASP Top 10 for LLM Applications","OWASP agentic Top 10","agent goal hijack","prompt injection","LLM threat modelling","improper output handling","AI security","LLM security","LLMOps"]}
build(KEY, notes, "The LLM and agentic Top 10 as a review checklist", lines, scenes, yt, "llmops-owasp")
