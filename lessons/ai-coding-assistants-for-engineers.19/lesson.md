# Refactoring and legacy code with an assistant

You inherit a 300-line function called `process()`. It reads a file, applies discounts, writes to a database and prints a report, and nobody who wrote it is still on the team. There are no tests. You need to change one rule in it by Friday.

An assistant can help a great deal here: it reads unfamiliar code quickly and does mechanical edits tirelessly. It can also rewrite the whole thing in one confident pass and quietly change what it does. The safe approach is the same as without AI: understand first, pin the behaviour, then change it in small steps.

## Start with an explanation and a map

Before changing anything, ask the assistant to explain the code. Ask for a map, not a summary:

```text
Explain shoplite/legacy.py. List the entry points (who calls it), the data flow
from input to output, and every side effect: files written, database calls,
network calls, global state, printing. Say which parts you are unsure about.
```

Check the map against the code yourself, especially the side effects. An assistant can miss a hidden write or a global variable, and those are exactly what a refactor breaks.

## Characterisation tests first

A **characterisation test** pins down what the code does today, right or wrong. You are not checking the requirement; you are recording current behaviour so that any change to it shows up.

- Feed the code realistic inputs and assert on the exact output it gives now.
- Include the odd cases you find in the map: empty input, a bad row, a value that rounds.
- If the current behaviour looks like a bug, pin it anyway and write a note. Fix it later, in a separate change, on purpose.

Assistants are good at drafting these: "write characterisation tests for `summarise` that record its current output for these inputs". Run them on the unchanged code: they must all pass before you refactor.

## Refactor in small, behaviour-preserving steps

A refactor changes the structure, not the behaviour. Do it in steps small enough to review in a minute:

- **Rename** a variable or function to say what it does.
- **Extract a function** from a block that does one job.
- **Remove duplication** by calling one helper from two places.

Run the tests after every step, and commit when they pass. Ask the agent for one step at a time: "extract the parsing into `to_lines`; change nothing else; run the tests". If a step breaks a test, undo it rather than patching forward.

## Ask what could go wrong

Before and during the work, ask the assistant to list risks and what it is unsure about: "Which callers might depend on the current behaviour? What did you not check?" A good answer names concrete places to look. An answer with no doubts at all on legacy code is a warning sign.

## Translations and upgrades

Moving to a new language version, framework or library is a series of refactors with a bigger target. The same loop applies:

1. **Plan**: ask for the list of modules affected and the order to change them, and agree it.
2. **Do one module**, ideally one the rest depend on least.
3. **Verify**: tests, a type check and a run of the app.
4. **Repeat** with the next module.

An agent that converts everything at once leaves you with one huge change and no way to tell which part broke.

## Large mechanical changes

Some changes are large but simple: renaming a function used in 200 files, or replacing a deprecated call everywhere. Agents do these well. Handle them like this:

- Let the agent work **on a branch**, never on `main`.
- **Review by sampling**: read a handful of changed files closely, from different parts of the code, looking for the pattern being applied wrongly.
- Let the **tests, type checker and linter** check the rest.
- Search for leftovers: `git grep old_name` should find nothing.

Reading every line of 200 identical edits wastes attention; approving a summary without looking wastes the review. Sampling plus tests is the middle path.

## Worked example

A tangled `summarise(rows)` parses rows, totals them and formats a sentence in one block. First, a characterisation test:

```python
def test_summarise_current_output():
    rows = [("A1", "2.50", "4"), ("B2", "0.99", "3")]
    assert summarise(rows) == "2 lines, 7 units, total 12.97"
```

It passes on the old code. Then the agent extracts one function per step, running the test each time:

```python
def to_lines(rows: list[tuple[str, str, str]]) -> list[Line]:
    return [Line(sku, Decimal(price), int(qty)) for sku, price, qty in rows]


def format_summary(lines: list[Line], total: Decimal) -> str:
    units = sum(line.quantity for line in lines)
    return f"{len(lines)} lines, {units} units, total {total}"


def summarise(rows: list[tuple[str, str, str]]) -> str:
    lines = to_lines(rows)
    return format_summary(lines, order_total(lines))
```

The same test still passes, and now each piece can be tested and changed on its own.

## Try it

1. Pick a long function in a project you own and ask your assistant for a map: entry points, data flow and side effects.
2. Ask for characterisation tests for its current output, and run them on the unchanged code.
3. Ask the agent for one extract-function step, run the tests, and commit.
4. Repeat for one or two more steps, then ask what risks it sees.
5. If you worked on a practice branch, delete it with `git branch -D <name>` when you are done.

## Common mistakes

- Asking for a full rewrite of untested legacy code in one step.
- "Fixing" odd behaviour during a refactor, so the tests and the review can't tell structure changes from behaviour changes.
- Running the tests only at the end of many steps.
- Approving a large mechanical change from the agent's summary without sampling the diff.

## Key terms

- **Legacy code**: code you depend on but don't fully understand, often without tests.
- **Characterisation test**: a test that records what the code does today, right or wrong.
- **Refactoring**: changing the structure of code without changing its behaviour.
- **Mechanical change**: a large, repetitive edit, such as a rename across many files.
