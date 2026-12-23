# Prompting for code: goal, context, constraints and a way to check

You type "fix the CSV import, it's broken" into the chat panel. A few seconds later the assistant returns a confident rewrite of the whole file. It renamed a function, added a library your project doesn't use and never mentioned the error you saw. The model did what language models do: it filled every gap in your request with a guess.

A good coding prompt reads like a good ticket. It says what you want, where it lives, within which limits, and how you'll know it's done. When those four things are on the page, the assistant has much less to guess.

## Why vague prompts fail

An assistant only knows what is in its training data and what the tool puts into the context for this request. "Fix it" doesn't say what correct behaviour looks like, which file matters or what must stay the same. So the model picks the most likely reading, and the most likely reading is often a generic one. You then spend more time reviewing and undoing changes than the prompt saved.

## The four parts of a coding prompt

| Part | What to write | Example |
|---|---|---|
| Goal | The behaviour you want, not just "fix it" | "Read files that use semicolons as the separator" |
| Context | Files, functions, the exact error, sample input and output | "`parse_csv` in `shoplite/csv_import.py` fails with `KeyError: 'sku'`" |
| Constraints | Language version, allowed libraries, style, performance, what must not change | "Standard library only; keep the function signature" |
| A way to check | The test to pass, the command to run, the acceptance criteria | "`python -m pytest` passes, including a new test" |

**Goal.** Describe the behaviour, in the words a user or a test would use. "Totals must round half up to the cent" is a goal. "Improve the rounding" is not.

**Context.** Point at the exact files and functions. Most tools let you attach a file or mention it by path, so the assistant doesn't have to search for it. Paste the full error message and the command that produced it. The error names the line and the cause, which saves the model from guessing at both. A small example of input and the output you expect is often the clearest context of all.

**Constraints.** Say what the assistant may and may not do: the language version, whether new dependencies are allowed, the project style, any performance limit, and what must not change. A project instruction file such as `AGENTS.md` already carries the standing rules, so the prompt only needs the rules for this task.

**A way to check.** Name the test that must pass or the command that must succeed. This gives the assistant a target, and it gives you a quick way to verify the result. Agents that can run commands can check their own work against it.

## A worked example: one prompt, rewritten

The weak version:

```text
Fix the CSV import, it's broken.
```

The same request with all four parts:

```text
Goal: parse_csv should also read files that use ";" between
fields and "," as the decimal mark.

Context: shoplite/csv_import.py. Running
python -m shoplite.csv_import data/orders_eu.csv fails with
KeyError: 'sku'. The row A1;2,50;4 should give sku A1,
price 2.50, quantity 4.

Constraints: Python 3.10+, standard library only. Keep the
signature of parse_csv. Don't change pricing.py or any test.

Check: add a test for the semicolon file. python -m pytest
must pass, including the existing CSV test.
```

The second prompt is longer, but each line removes a guess. The assistant knows which file to open, what the bug looks like, which fixes are allowed and when to stop.

## When the task is unclear: questions and options first

Sometimes you don't know the right approach yet. Then don't ask for code. Ask for two or three options with their trade-offs, or ask the assistant to list the questions it needs answered before it starts. For example: "Before you write any code, ask me anything you need to know about the file formats." Answering two questions is cheaper than reviewing a wrong solution.

For a bigger change, ask for one small step at a time. "First, only add the failing test" produces a small diff you can read in a minute. A request for the whole feature at once produces a large diff that is hard to review.

## Iterating: correct with specifics, or start again

The first answer is rarely the last. When you correct the assistant, be specific. "That's wrong" teaches it nothing. "Keep `Decimal`, don't convert to float, and the test on line 12 still fails with this message" gives it something to act on.

Know when to stop correcting. If the conversation has gone round in circles, the context is now full of wrong attempts, and the model keeps reading them. Start a new chat. Write a better first prompt that includes what you learned, for example "the delimiter is the cause, not the encoding".

## Try it

1. Open your editor's chat panel in a small project you know, such as the `shoplite` lab repository.
2. Pick a small change and write it as a one-line prompt. Send it in Ask mode, so no files change, and save the answer.
3. Start a new chat. Rewrite the prompt with the four parts: goal, context (attach the file), constraints and a way to check.
4. Compare the two answers. Note which guesses disappeared.
5. Clean up: if you applied any change, discard it with `git restore .` or keep it on a branch you can delete.

## Common mistakes

- Asking to "fix it" without saying what correct behaviour looks like.
- Describing an error in your own words instead of pasting the exact message.
- Forgetting to say what must not change, then finding edits in unrelated files.
- Asking for a whole feature in one prompt, then skimming a huge diff.
- Correcting the same wrong idea five times instead of starting a new chat with a better prompt.

## Key terms

- **Goal**: the behaviour you want, stated so a test or a user could confirm it.
- **Context**: the files, functions, errors and examples the assistant needs for this task.
- **Constraints**: the limits on the solution, including what must not change.
- **Acceptance criteria**: the conditions that tell you the change is done.
