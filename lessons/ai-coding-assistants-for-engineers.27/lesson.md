# Capstone: ship a feature end to end with an AI assistant

You've seen each piece on its own: instruction files, planning before code, agents in the IDE and the terminal, reviewing AI-written code, tests first, and security scans. Now picture one real feature request arriving. The question is no longer "can the assistant write this?" but "what does a dependable workflow look like, from the issue to the merge, and where do I stay in charge?"

## The workflow on one page

1. **Write the issue.** Context, acceptance criteria, files involved and how to test, written so a person or an agent could act on it.
2. **Plan.** Ask chat for the steps and the files it would change. Fix the plan before any code exists.
3. **Tests first.** Write or generate the tests, read them, run them and watch them fail for the right reason. Commit them.
4. **Build in small steps with an agent.** Let the agent implement one step at a time and run the tests after each one.
5. **Review the diff.** Read every changed line against the issue and your review checklist.
6. **Run the scanners.** Tests, linters and a security scanner such as Bandit for Python.
7. **Open a pull request** with a clear description: what changed, why, how it was tested, which issue it closes and how AI helped.

## Where each tool fits

| Tool | Best use |
|---|---|
| Completions | Typing code you already understand, faster |
| Chat (ask and plan) | Questions and plans, before anything changes |
| Agent (IDE or terminal) | The edit, run and fix loop: try, run the tests, fix, repeat |
| AI reviewer | A quick first pass on the pull request before a person reviews it |

The same agent can sit behind several of these. What matters is the mode: asking, planning and acting are different jobs, with different risks.

## Checkpoints where a human decides

Four points stay with you, whatever the tool:

- **The plan.** A wrong plan done well is still wrong.
- **The tests.** They define "done", so you read and approve them before the agent writes code to pass them.
- **The final diff.** Read all of it, not just the agent's summary of it.
- **The merge.** Only a person who understands the change should merge it, and branch protections should make sure of that.

Everything between these checkpoints can be fast and largely automatic. The checkpoints are what make it safe.

## The capstone feature: an order summary

In `shoplite`, the feature is a small report: `order_summary(lines)` in `shoplite/summary.py`. It returns a dictionary with the number of lines, the total units, the subtotal before the bulk discount, the discount and the total. It reuses the existing pricing functions instead of copying their logic, and every money value is a `Decimal`.

```python
from decimal import Decimal
from shoplite.pricing import Line
from shoplite.summary import order_summary

lines = [Line("A1", Decimal("2.50"), 10),
         Line("C3", Decimal("12.00"), 1)]

order_summary(lines)
# {'lines': 2, 'units': 11, 'subtotal': Decimal('37.00'),
#  'discount': Decimal('2.50'), 'total': Decimal('34.50')}
```

Ten units of `A1` at 2.50 earn the 10% bulk discount, so that line drops from 25.00 to 22.50. With one `C3` at 12.00, the subtotal is 37.00, the discount 2.50 and the total 34.50. An empty order returns zeros. You'll ship exactly this in the lab: an issue, failing tests, an agent build, review, Bandit, and a pull request that closes the issue when it merges.

## How to keep improving

Agents repeat mistakes. When the agent makes the **same mistake twice**, don't correct it a third time in chat. Add one line to your instruction file, such as `AGENTS.md`:

```markdown
- Reports reuse the functions in shoplite/pricing.py; never recompute prices or discounts.
```

That one line fixes the mistake for every future session, and for every teammate's assistant that reads the file. Review the instruction file now and then, and remove rules that no longer apply.

## Where to go next

AI coding tools change fast: names, plans, features and limits move every few months. Keep current from the source:

- each tool's **official documentation** and **changelog**
- your team playbook, revisited on its review date
- a small, real issue to test any new tool or mode before you rely on it

## Try it

1. Pick a small, real issue in one of your repositories.
2. Run the whole workflow once: issue, plan, tests first, agent build, review, scans and a pull request.
3. Note where you stepped in at each of the four checkpoints, and add one line to your instruction file if the agent repeated a mistake.
4. Clean up: delete the branch after the pull request merges, or close the pull request and delete the branch if you stopped early.

## Common mistakes

- Letting the agent write the tests and the code in one step, so nothing checks the tests.
- Merging because the summary sounds right and CI is green, without reading the diff.
- Correcting the same mistake in chat again and again instead of updating the instruction file.
- Learning about a tool from old posts instead of its current documentation.

## Key terms

- **Checkpoint**: a point in the workflow where a person, not the assistant, makes the decision.
- **Edit, run and fix loop**: the agent's cycle of changing code, running tests and correcting what fails.
- **Instruction file**: a file such as `AGENTS.md` that every session reads before it starts.
- **Closing keyword**: a phrase such as "Closes #1" in a pull request description that closes the issue when the pull request merges into the default branch.
