# Error analysis for LLM apps: reading eval results and deciding what to fix

Your evaluation run says 35 of 50 cases fail. That number tells you **how much** is wrong. It doesn't tell you **what** is wrong, and without that you will guess: a new model, a longer prompt, a different vector database. Error analysis replaces the guess with evidence. You read the failures, group them, count them, and fix the biggest group first.

## Numbers first, then reading

Metrics such as pass rate, hit rate and faithfulness point you at the problem area. Then you read the actual cases. Teams that skip the reading tend to fix things that weren't broken, because the most visible failure in a demo is rarely the most common one.

## Open coding

The method comes from qualitative research and is called **open coding**:

1. Take 50 to 100 failing cases, or failing production traces.
2. Read each one and write a **short note** on what went wrong, in your own words. "Retrieved the delivery page for a returns question." "Ignored the instruction to cite." "Called get_order with the email address instead of the order id."
3. Don't decide the categories in advance. Write what you see.
4. When you have all the notes, **group** them into categories. Typical groups for a support assistant are wrong retrieval, ignored instruction, bad tool choice, formatting and missing data (the answer simply isn't in the documents).
5. **Count** each group.

The result might look like this (illustrative counts):

| Failure type | Count | Example |
|---|---|---|
| Wrong retrieval | 18 | Delivery page retrieved for a returns question |
| Ignored instruction | 9 | No citation, or answered an off-topic question |
| Bad tool choice | 5 | Searched help pages instead of looking up the order |
| Formatting | 3 | Reply over the length limit |

## Look at the whole trace

Read the whole **trace**, not just the final answer: the user input, the retrieved passages, the full prompt that was sent, every tool call with its arguments and result, and the answer. Most failures start **upstream of the model**. If the retrieved passages don't contain the answer, no model can write a correct one. If a tool returned an error the model never saw, the model wasn't the problem.

This is why tracing matters from day one: a failure you can't replay is a failure you can't analyse.

## Decide what to fix first

Rank the groups by **size** and by **harm**. A small group can come first if it is harmful, for example wrong refund amounts or answers that reveal another customer's data. Then fix in the cheapest place that works:

1. **Data and retrieval**: missing documents, bad chunking, missing keyword search, no reranking.
2. **Prompts**: clearer instructions, examples, an explicit "I don't know" rule.
3. **Code checks**: validate formats and tool arguments, reject outputs that break rules.
4. **The model**: a different or larger model, last, because it is the most expensive change and affects everything.

Each fix gets **test cases**: add the failing examples to the golden set, so the regression suite proves the fix and keeps it fixed.

## A worked example

The TrailMart assistant fails 35 cases. Reading them shows 18 retrieval failures: most are questions built around a short code or term, such as COD (cash on delivery), UPI or "pin code", and vector search alone doesn't match exact codes well. The fix is in retrieval, not in the prompt: add keyword search alongside vector search. After the change, the whole golden set is re-run, and the retrieval group drops to 4. The next biggest group, ignored instructions, becomes the next week's work.

## Make it a habit

Repeat error analysis **weekly** with fresh samples from production: new failure types appear as users find new ways to ask. Keep the notes and counts in the repository (for example `evals/analysis.md`), so the team can see what changed over time.

## Try it

1. Run your golden set and collect every failing case with its retrieved passages and answer.
2. Write a one-line note on each, without using categories yet.
3. Group the notes and count each group.
4. Pick the biggest or most harmful group, make one fix, and add the failing cases as tests.
5. Re-run the full set and record the new counts.

## Common mistakes

- Looking only at the pass rate and guessing the cause.
- Deciding the categories before reading the cases.
- Reading only the final answer instead of the whole trace.
- Switching to a bigger model before checking retrieval and prompts.
- Fixing a failure without adding a test for it.

## Key terms

- **Error analysis**: reading failures to find out what is wrong and how often.
- **Open coding**: writing free-form notes on each failure, then grouping them.
- **Trace**: the full record of one request: input, retrieval, prompt, tool calls and output.
- **Upstream failure**: a problem before the model call, such as bad retrieval or a broken tool.
