# Final review: improving output and business strategy (Domains 3 and 4)

A scenario question describes a company whose assistant gives out-of-date answers about its own policies. One option says "fine-tune a larger model". Another says "ground the model in the current policy documents". Both sound reasonable. Domain 3 (techniques to improve output, about 20% of the exam) and Domain 4 (business strategy, about 15%) are full of choices like this, and a leader's way of reading them gets you to the right one. Check the exam guide for the current weights.

## Domain 3 on one page: improving model output

- **Limitations and fixes**: the **knowledge cutoff** (outdated answers) and **hallucinations** (confident but wrong) are fixed by **grounding** and RAG with citations; **bias** by diverse data, testing and human review; **edge cases** (rare inputs) by testing and a human in the loop; **data dependency** by better data.
- **Prompting**: the first and cheapest fix. **Zero-shot** (no examples), **one-shot** and **few-shot** (examples for a consistent format), **role prompting** (tone and expertise), **prompt chaining** (each answer feeds the next prompt).
- **Advanced prompting**: **chain-of-thought** (reason step by step: maths, logic, multi-step decisions) and **ReAct** (reason, act with tools, observe, repeat: the pattern behind agents).
- **Grounding types**: **first-party** (your own data), **third-party** (licensed or partner data), **world data** (public, current information).
- **Google Cloud grounding offerings**: **Agent Search** (managed, out-of-the-box RAG over your data, fastest to value), the **RAG APIs** (custom control for developers), **Grounding with Google Search** (fresh public web information).
- **Sampling parameters**: **temperature** (low for focused, repeatable output; high for varied, creative output), **top-p** (lower is more focused), **output length** (caps size and cost; too low cuts answers off), **token count**, **safety settings**.
- **Keeping it healthy**: **human in the loop** (HITL) for sensitive and high-risk decisions; **Model Monitoring** for drift; **Model Registry** for versions; retest before upgrading.

## Domain 4 on one page: business strategy

- **Choosing a solution**: start with the problem and metric; weigh needs (scale, customisation, user interaction, privacy, latency, connectivity) and resources (people, money, time); **buy, configure or build**.
- **Adoption**: **top-down** (vision, priorities, guardrails, funding) plus **bottom-up** (employee ideas and feedback); strategic focus, sandboxes, resourcing, responsible AI from the start, change management.
- **Measuring impact**: a **baseline**, target and owner; efficiency, quality, growth and adoption metrics; **ROI = (value − cost) ÷ cost**; scale, adjust or stop at checkpoints.
- **Secure AI**: threats across the lifecycle; **SAIF**, Google's conceptual framework with six elements; tools: secure-by-design infrastructure, **IAM** (least privilege), **Security Command Center** (central view), **Model Armor** (screens prompts and responses), **Sensitive Data Protection**, logging and monitoring.
- **Responsible AI**: safe, fair, private, transparent, accountable; Google's AI Principles (bold innovation, responsible development and deployment, collaborative progress); model cards, named owners, a review board and an AI register.
- **Privacy, fairness, explainability**: anonymisation vs pseudonymisation; bias from data, labels and use; test fairness across groups; explainability, human review and documentation for high-impact decisions.

## Common traps

| Trap | The better answer |
|---|---|
| **Fine-tuning when grounding is enough** | For current or company-specific facts, **ground** the model (RAG). Fine-tuning changes behaviour or style, costs more and still goes out of date |
| **High temperature for factual tasks** | Extraction, classification and factual answers need **low temperature** for focused, repeatable output |
| **Measuring without a baseline** | Record the **baseline** before launch, or you can't show impact |
| **Anonymised vs pseudonymised** | Codes plus a separate key is **pseudonymised**, and still personal data. Anonymised can't be reversed |

## The leader's lens

The exam tests a leader, not an engineer. The right answer usually:

1. Ties to **business value**: a clear problem, a metric, a measurable result.
2. Is **responsible**: secure, private, fair, with human review where the stakes are high.
3. Is the **least complex solution that meets the need**: prompt before grounding, ground before fine-tuning, buy or configure before building.

## Three sample scenarios

1. **An assistant gives outdated answers about company policies.** Ground it in the current policy documents with Agent Search. Not fine-tuning: that is more complex and still goes out of date.
2. **A bank wants AI to approve loans automatically.** Keep a human in the loop, explain each decision and run a fairness review. High-impact decisions need review and explainability.
3. **A team wants to prove its new assistant is worth the cost.** Record a baseline now, track efficiency, quality and adoption, and calculate ROI with all costs at a checkpoint.

## Try it

1. Cover this page and write Domains 3 and 4 from memory, half a page each.
2. Compare with this page and mark what you missed.
3. For each trap, write one scenario sentence that would test it.
4. Answer each with the leader's lens. Nothing to clean up.

## Exam tips

- Outdated or company-specific facts: **ground** the model; don't jump to fine-tuning.
- Factual tasks: **low temperature**; creative tasks: higher.
- No baseline, no proof of impact; ROI counts **all** costs.
- High-impact decisions: **human in the loop**, explainability, fairness review.
- Prefer the **least complex** option that meets every need responsibly.

## Key terms

- **Leader's lens**: judging an option by business value, responsibility and simplicity.
- **Grounding**: connecting model output to verifiable sources.
- **HITL**: human in the loop, a person reviewing or deciding.
