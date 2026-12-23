# The limits of foundation models: data dependency, knowledge cutoff, bias, hallucinations and edge cases

An HR team launches an assistant that answers staff questions about leave. In the first week it tells one employee about a parental leave rule the company changed last month, invents a policy number for another, and gives a confusing answer to a part-time worker on a rare contract. Nothing is broken. The team has simply met the **limits of foundation models**.

A **foundation model** is a large model trained on broad data that can do many tasks, such as a Gemini model. It is powerful, but it has predictable weaknesses. The exam expects you to recognise each one in a scenario and name the practice that addresses it.

## Five common limitations

### 1. Data dependency

A model is only as good as the data it learned from and the data you give it. If the training data or your own documents are incomplete, out of date or wrong, the output will be too. **Example**: the HR assistant reads an old copy of the leave policy, so its answers are old as well.

### 2. Knowledge cutoff

A model learns from data up to a certain date, its **knowledge cutoff**. It knows nothing after that date unless you give it newer information. **Example**: ask about a regulation published last month and the model may describe the old rule, or guess.

### 3. Bias and fairness

Training data reflects the world, including its unfair patterns. A model can repeat or even **amplify** those patterns. **Bias** is a systematic lean in the output; **fairness** is about whether different groups are treated equally. **Example**: a model that drafts job adverts keeps using wording that appeals mainly to one group of applicants.

### 4. Hallucinations

A **hallucination** is an answer that is confident and plausible, but wrong. The model produces likely-sounding text; it does not check facts. **Example**: the assistant invents a policy number that looks real.

### 5. Edge cases

An **edge case** is a rare or unusual input that the model saw little of in training. Edge cases expose weaknesses. **Example**: an employee on an unusual contract type gets an answer meant for full-time staff.

## The Google-recommended fixes

Google Cloud recommends a small set of practices. Learn which one fits which limitation.

| Practice | What it does | Best for |
|---|---|---|
| **Grounding and RAG** | Connects answers to trusted, current sources | Data dependency, knowledge cutoff, hallucinations |
| **Prompt engineering** | Clearer instructions, context, examples and constraints | Vague or inconsistent output; telling the model to say "I don't know" |
| **Fine-tuning** | Further training on your own examples | Specialised tasks, tone or format the base model does poorly |
| **Human in the loop (HITL)** | A person reviews, corrects or approves output | Bias, edge cases, high-risk decisions |

**Grounding** means connecting a model's output to verifiable sources. **Retrieval-augmented generation (RAG)** is a common way to do it: the system first finds relevant passages in your documents, then gives them to the model with the question.

## Matching limitation to fix

| Limitation | Main fix | Why |
|---|---|---|
| Data dependency | Better data, plus grounding | Good, current sources in, good answers out |
| Knowledge cutoff | Grounding and RAG | Gives the model information newer than its training |
| Bias and fairness | Diverse data, testing, human review | People spot unfair patterns the model cannot |
| Hallucinations | Grounding, with citations | Answers come from real sources you can check |
| Edge cases | Testing, human in the loop | Rare inputs get a person's judgement |

No single fix solves everything. Real systems combine them.

## A worked example

The HR team fixes its assistant:

1. **Data dependency**: they replace old files with the current, approved policy documents.
2. **Knowledge cutoff and hallucinations**: they ground the assistant on those documents with RAG, and ask it to cite the policy section for every answer.
3. **Prompt engineering**: the instructions say "If the policies don't cover the question, say so and suggest contacting HR."
4. **Bias**: they test answers for different groups of staff and review the wording.
5. **Edge cases**: questions about unusual contracts are routed to an HR adviser, a human in the loop.

Within a month, answers are current, cited, and rare cases reach a person.

## Try it

1. Open the Gemini app at gemini.google.com with a personal account.
2. Ask: "What happened in the news this week?" Notice whether it searches the web or tells you its knowledge is limited.
3. Ask for a citation for a very specific, made-up fact, such as "the 2019 policy number for Asha's shop leave rules". See whether it admits it doesn't know or invents one.
4. Write down which limitation each answer shows and which fix would help. Nothing to clean up.

## Exam tips

- "Outdated answer" or "recent event" points to the **knowledge cutoff**; the fix is **grounding** or RAG.
- "Confident but wrong" is a **hallucination**; ground the model and ask for citations.
- "Unfair to a group" is **bias and fairness**; use diverse data, testing and **human review**.
- "Rare or unusual input" is an **edge case**; test for it and keep a **human in the loop**.
- Fine-tuning changes the model's behaviour; it is not the usual fix for fresh facts.

## Key terms

- **Foundation model**: a large model trained on broad data that adapts to many tasks.
- **Knowledge cutoff**: the date after which a model has no training data.
- **Hallucination**: a confident, plausible and wrong output.
- **Edge case**: a rare or unusual input that exposes a model's weaknesses.
- **Grounding**: connecting output to verifiable sources.
- **Human in the loop (HITL)**: a person reviews, corrects or approves AI output.
