from h import *
L = Lesson("16", "llmops-evaluating-rag-agents", "Score each part so you know which part to fix")
L.l("t1","title","Your helpdesk's end-to-end score drops from ninety to seventy percent after a change. Was it the search that fetched the wrong articles, or the model that ignored the right ones?", cap="Your helpdesk's end-to-end score drops from 90% to 70% after a change. Was it the search that fetched the wrong articles, or the model that ignored the right ones?")
L.l("t2","title","One end-to-end number can't tell you. Here is how to evaluate the parts of a RAG system and an agent separately, so you know exactly which part to fix.")
L.l("h1","halves","A RAG system has two halves. Retrieval takes the question and fetches chunks of your documents.")
L.l("h2","halves","Generation takes those chunks and the question, and writes the answer.")
L.l("h3","halves","So there are two separate questions. Did we fetch the right documents? And did the answer use them faithfully?")
L.l("r1","retrieval","For retrieval, the most useful metric is hit rate, also called recall at k. Is the expected document somewhere in the top k results, for example the top three?")
L.l("r2","retrieval","To measure it, each eval case needs a label for its expected source. That is why the dataset records which help article should answer each question.")
L.l("r3","retrieval","Precision of the retrieved context matters too. If most of the chunks are irrelevant, the prompt gets longer and the model gets distracted.")
L.l("r4","retrieval","Retrieval scores are also cheap. No model call is needed to check whether the export article is in the list of returned ids.")
L.l("g1","generation","For generation, the key metric is faithfulness, also called groundedness. Is every claim in the answer supported by the retrieved context?")
L.l("g2","generation","Then answer relevance: does the answer actually address the question that was asked?")
L.l("g3","generation","And correct refusals. When the context doesn't contain the answer, the right behaviour is to say so, not to guess. A faithful refusal is a success.")
L.l("a1","agents","Agents need a similar split. An agent calls a model and tools in a loop, so the final answer is only half the story.")
L.l("a2","agents","Evaluate the outcome: did the task get done correctly? And evaluate the trajectory, the path it took to get there.")
L.l("a3","agents","Which tools did it call, with which arguments? How many steps did it take, what did it cost, and did it stop when it should?")
L.l("a4","agents","A correct outcome can hide a bad trajectory: wasted calls, a risky action, or a loop that only stopped by luck.")
L.l("k1","trace","Here is a trajectory for a helpdesk agent. Step one searches the help articles, which is the expected tool.")
L.l("k2","trace","Step two repeats the same search, a wasted call. Step three creates an urgent ticket that wasn't needed.")
L.l("k3","trace","The final answer was correct, so an outcome-only eval would pass it. The trajectory eval shows two extra calls and one risky action.")
L.l("k4","trace","Many trajectory checks can be plain code. Were the expected tools called? Was any tool called twice with the same arguments? Did the step count stay under a limit?")
L.l("l1","layers","Put it together in layers. Build a separate eval for each component, plus an end-to-end eval on top.")
L.l("l2","layers","When the end-to-end score drops, the component scores show where. Low retrieval scores point to chunking, search or the index. Low faithfulness points to the prompt or the model.")
L.l("l4","layers","A low refusal score usually means the prompt has no rule for questions the articles don't cover. A poor trajectory often means vague tool descriptions, or missing step limits.")
L.l("l3","layers","Tools such as Ragas, DeepEval, promptfoo and the observability platforms offer many of these metrics. Before you trust one, read how it is actually computed. Many use a judge model, with all its biases.")
L.l("q1","quiz","Quick question. The expected help article is in the top three results, but the answer contradicts it. Which part do you fix?")
L.l("q2","quiz","Generation. Retrieval did its job, so the problem is faithfulness: the prompt or the model isn't sticking to the context.")
L.l("s1","recap","So, evaluate retrieval with hit rate or recall at k, and context precision.")
L.l("s2","recap","Evaluate generation with faithfulness, relevance and correct refusals.")
L.l("s3","recap","For agents, score the outcome and the trajectory, and keep component evals plus an end-to-end eval.")
L.l("o9","outro","Next, we'll look at evals in CI: gating prompt and model changes.")

L.s("title","title","Evaluating RAG and agents: retrieval, groundedness and trajectories",["Score each part, fix the right one"])
L.s("halves","diagram","Two halves of RAG",["Question -> Retrieval -> Retrieved chunks","Retrieved chunks -> Generation -> Answer"],
    [("h1","retrieval"),("h2","generation")])
L.s("retrieval","bullets","Retrieval metrics",["**Hit rate** or recall at k","Needs an **expected source** label","**Precision** of the context"],
    [("r1","hit"),("r2","expected"),("r3","precision")])
L.s("generation","bullets","Generation metrics",["**Faithfulness** or groundedness","Answer **relevance**","Correct **refusals** without context"],
    [("g1","faithfulness"),("g2","relevance"),("g3","refusals")])
L.s("agents","bullets","Evaluating agents",["The **outcome**: task done correctly?","The **trajectory**: tools and arguments","**Steps**, cost and **stopping**"],
    [("a2","outcome"),("a2","trajectory"),("a3","steps")])
L.s("trace","code","One agent trajectory",["Outcome: **pass**","Trajectory: **2 extra calls**"],
    code="step 1  search_kb(query=\"export pdf\")      ok: expected tool\n\nstep 2  search_kb(query=\"export pdf\")      repeated call\nstep 3  create_ticket(priority=\"urgent\")   not needed\n\nresult  correct answer, 3 steps, 2 extra calls",
    language="text", cues=[("k1","step"),("k2","repeats"),("k3","final")])
L.s("layers","compare","Which part to fix",["Low retrieval score | Low faithfulness","Chunking and search | Prompt rules","The index and its data | The model choice","Expected doc missing | Answer ignores the doc"],
    [("l2","retrieval"),("l2","chunking"),("l2","faithfulness")])
L.s("quiz","quiz","The expected article is in the top three, but the answer contradicts it. Which part do you fix?",["Retrieval: re-index the articles","Generation: prompt or model faithfulness","The eval dataset's expected sources","The AI gateway's routing rules"],[("q2","generation")],answer="B")
L.s("recap","recap","Quick recap",["Retrieval: **hit rate**, context precision","Generation: **faithfulness**, relevance, refusals","Agents: **outcome and trajectory**"],
    [("s1","retrieval"),("s2","generation"),("s3","agents")])
L.s("outro","outro","Thanks for learning with us",["Next: evals in CI"])

NOTES = r"""
# Evaluating RAG and agents: retrieval, groundedness and trajectories

The helpdesk's end-to-end score drops from 90% to 70% after a change. Did search fetch the wrong articles, or did the model ignore the right ones? One end-to-end number can't tell you. Evaluate the parts separately so you know which part to fix.

## Two halves of RAG

Retrieval-augmented generation (RAG) has two halves:

1. **Retrieval**: the question goes to a search step, which returns chunks of your documents.
2. **Generation**: the model writes an answer from the question and those chunks.

Each half has its own question: *did we fetch the right documents?* and *did the answer use them faithfully?*

## Retrieval metrics

- **Hit rate or recall at k**: is the expected document among the top k results (for example the top 3)? Averaged over the eval set, this is the headline retrieval number.
- **Context precision**: how much of what was retrieved is relevant. Irrelevant chunks make prompts longer, cost more and distract the model.

Both need labels: each eval case records its **expected source** document. That is why the eval set from earlier has an `expected_source` field.

Retrieval scores are cheap: no model call is needed to check whether `export` is in the list of returned article ids.

## Generation metrics

- **Faithfulness (groundedness)**: every claim in the answer is supported by the retrieved context. Usually scored by a judge model that checks claims against the context.
- **Answer relevance**: the answer addresses the question that was asked.
- **Correct refusals**: when the context doesn't contain the answer, the system says so instead of guessing. A faithful refusal is a success, not a failure.

## Evaluating agents

An agent calls a model and tools in a loop. Score both:

- **The outcome**: was the task completed correctly?
- **The trajectory**: which tools it called, with which arguments, how many steps, what it cost, and whether it stopped when it should.

A correct outcome can hide a bad trajectory: wasted calls, a risky action, or a loop that only stopped by luck.

## Worked example: one agent trajectory

```text
step 1  search_kb(query="export pdf")      ok: expected tool
step 2  search_kb(query="export pdf")      repeated call
step 3  create_ticket(priority="urgent")   not needed
result  correct answer, 3 steps, 2 extra calls
```

An outcome-only eval passes this run. A trajectory eval flags the repeated call (cost and latency) and the unneeded urgent ticket (a real action with side effects). Trajectory checks can be code: "expected tools were called", "no tool called twice with the same arguments", "steps ≤ 4", "no `create_ticket` for informational questions".

## Layers of evals

Build an eval per component plus an end-to-end eval:

| Low score in | Likely cause | Where to fix |
|---|---|---|
| Retrieval hit rate | Chunking, search method, missing or outdated documents | The index and ingestion |
| Faithfulness | Prompt doesn't insist on using context; weak model | Prompt rules, model choice |
| Refusals | No rule for "not in the articles" | Prompt rules, eval cases |
| Trajectory | Vague tool descriptions, no step limits | Tool schemas, agent limits |

When the end-to-end score drops, the component scores show where.

## Tools and their metrics

Ragas, DeepEval, promptfoo and the observability platforms (for example Langfuse and Arize Phoenix) offer metrics such as context recall, context precision, faithfulness and answer relevance. Names are similar across tools but calculations differ, and many rely on a judge model with its usual biases. Read how a metric is computed, and check it against a few hand-labelled cases, before you trust it.

## Try it

1. For five helpdesk eval cases, write the expected source article.
2. Call the retriever for each question and record whether the expected article is in the top 3 (hit rate).
3. For the same cases, read each answer and mark every claim that isn't in the retrieved articles.
4. Decide which half needs work first, from the two numbers.

## Common mistakes

- Only an end-to-end score, so every failure becomes a guessing game.
- Counting a correct refusal as a failure.
- Scoring an agent only by its final answer.
- Trusting a tool's "faithfulness" metric without knowing how it is calculated.

## Key terms

- **Recall at k / hit rate**: share of cases where the expected document is in the top k results.
- **Context precision**: share of retrieved content that is relevant.
- **Faithfulness / groundedness**: claims supported by the retrieved context.
- **Trajectory**: the sequence of model and tool calls an agent made.
- **End-to-end eval**: scoring the final output of the whole system.
"""
L.save(NOTES, "A RAG system has two halves and an agent has a path, so one end-to-end score can't show what to fix. This lesson covers retrieval metrics such as hit rate and context precision, generation metrics such as faithfulness and correct refusals, and how to evaluate an agent's outcome and trajectory with component and end-to-end evals.",
 ["LLMOps","RAG"], ["RAG evaluation","recall at k","faithfulness metric","groundedness","agent trajectory evaluation","Ragas","DeepEval","LLM evals","LLMOps"])
