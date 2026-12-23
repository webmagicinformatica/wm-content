# Lab: Capstone: ship an order summary feature through a pull request

**Goal**

Ship one small feature in `shoplite` the way a team would: an issue, a branch, a plan, failing tests first, an agent build, a review with a checklist, a Bandit scan, one new line in `AGENTS.md`, and a pull request that closes the issue when you merge it on GitHub.

**Where and cost**

- GitHub Codespaces in your browser, on your private `ai-assist-lab` repository. About 20 minutes.
- Free: GitHub Copilot Free (chat and agent mode in VS Code) and GitHub Copilot CLI. Copilot Free has monthly limits, and personal accounts get a monthly free Codespaces allowance; check the current plans and billing pages. No step needs a credit card. Stop the Codespace if you take a break.
- If you already use Claude Code or OpenAI Codex CLI, you can use it instead of Copilot CLI for the agent step.

**Before you start**

Continue in your `ai-assist-lab` Codespace from the security lab. In the terminal, make sure `main` is up to date and green:

```bash
git switch main
git pull
python -m pytest
```

Every test should pass. If this is a new Codespace, run `pip install pytest bandit` first, and install Copilot CLI again as in the earlier labs (`npm install -g @github/copilot`, which needs Node 22 or later).

## Open the issue and a branch

1. On github.com, open your `ai-assist-lab` repository and choose **Issues > New issue**.
2. Title: `Add order_summary report`. In the description, paste the issue text from **Reference: issue text** at the end of this guide.
3. Select **Create** (on some layouts the button is **Submit new issue**). Note the issue number after the title, for example `#1` if this is your first issue. Use your own number wherever this guide says `#1`.
4. In the Codespace terminal, create the branch:

```bash
git switch -c feature/order-summary
```

## Plan, then write the tests first

5. Open the Chat view (the chat icon in the title bar), choose **Plan** in the agent picker at the bottom of the chat box, and send:

```text
Read AGENTS.md and shoplite/pricing.py. Plan how to add order_summary(lines) -> dict in a new file shoplite/summary.py, with these requirements: <paste the acceptance criteria from the issue>. List the steps and files. Don't write code yet.
```

   Look for a plan that adds only `shoplite/summary.py` and `tests/test_summary.py`, reuses `money()` and `order_total()`, and keeps money as `Decimal`. If it wants to change `pricing.py`, use `float`, or copy the bulk discount rule, say so in chat and ask for a corrected plan.

6. Create `tests/test_summary.py` with the tests from **Reference: tests**. Read each assertion and check that it matches the issue. These tests are your definition of done.
7. Run the tests:

```bash
python -m pytest
```

   Expect an error while collecting `tests/test_summary.py`: `ModuleNotFoundError: No module named 'shoplite.summary'`. That is the right failure: the feature doesn't exist yet.

8. Commit the failing tests:

```bash
git add tests/test_summary.py
git commit -m "Add failing tests for order_summary (#1)"
```

## Let an agent build it

9. In the terminal, start Copilot CLI in the repository root with `copilot` (or switch the Chat view to **Agent**). Send:

```text
Implement order_summary in a new file shoplite/summary.py so that tests/test_summary.py passes. Follow AGENTS.md. Reuse money() and order_total() from shoplite/pricing.py. Don't edit any test or pricing.py. Run python -m pytest when you're done.
```

10. Answer each approval prompt yourself: read the proposed file before you allow the write, allow `python -m pytest`, and never choose "allow all". If a test still fails, paste the failure and ask for one fix at a time. The exact code varies between runs; what matters is that it meets the checklist below. When the tests pass, exit with `/exit`.

## Review and scan

11. Open the **Source Control** view (or run `git diff` and `git status`) and check the change against this list:
    - The only new file is `shoplite/summary.py`; no test file and no `pricing.py` change.
    - Money values are `Decimal`; there is no `float` anywhere.
    - The total comes from `order_total()`; the 10% rule is not copied in.
    - An empty list is handled, and the function is small, with type hints and a docstring.
    - No new dependencies.
12. Run the tests and the security scanner:

```bash
python -m pytest
bandit -r shoplite
```

   All tests should pass, and Bandit should report nothing for `shoplite/summary.py`. If it still lists a finding in an older file that you reviewed and accepted in the security lab, that is not part of this change.

13. Commit the feature:

```bash
git add shoplite/summary.py
git commit -m "Add order_summary report (#1)"
```

14. Open `AGENTS.md` and add one lesson learned under **Don't** (or your own, if the agent made a different mistake):

```markdown
- Don't recompute prices or discounts in reports; reuse the functions in shoplite/pricing.py.
```

15. Commit and push the branch:

```bash
git add AGENTS.md
git commit -m "AGENTS.md: reports reuse pricing functions"
git push -u origin feature/order-summary
```

## Open, review and merge the pull request

16. On github.com, open your repository. Select **Compare & pull request** on the yellow banner, or go to **Pull requests > New pull request** and set **base:** `main`, **compare:** `feature/order-summary`.
17. Title: `Add order_summary report`. Description: paste **Reference: pull request description** and change `#1` to your issue number. Select **Create pull request**.
18. Open the **Files changed** tab and read every line as a reviewer would. Add a comment on any line you want to remember, then select **Review changes**, choose **Comment** (GitHub doesn't let you approve your own pull request) and **Submit review**.
19. On the **Conversation** tab, select **Merge pull request > Confirm merge**, then **Delete branch**.
20. Open the **Issues** tab: your issue is closed, with a link to the pull request that closed it.
21. Back in the Codespace, check `main`:

```bash
git switch main
git pull
python -m pytest
```

   All tests pass on `main`, including the four new ones.

## Check your work

- The pull request is **Merged** and its description contains `Closes #1` (your number).
- The issue shows as **Closed**, closed by that pull request.
- `python -m pytest` passes on `main`, and `shoplite/summary.py` and the new `AGENTS.md` line are there.

## Clean up

When you have finished the course, delete the Codespace so it stops using storage: go to github.com/codespaces, select **...** next to your `ai-assist-lab` Codespace, then **Delete**. Push anything you want to keep first, because unpushed work is deleted with it. Keep or delete the repository as you like (to delete it: **Settings > General > Delete this repository**). The merged branch is already deleted, and nothing else needs cleaning up.

## Reference: issue text

```markdown
## Context
Admins want a quick summary of an order: how many lines and units, and how much the bulk discount saved.

## Files
- shoplite/summary.py (new)
- tests/test_summary.py (new)

## Acceptance criteria
- order_summary(lines) returns a dict with the keys lines, units, subtotal, discount, total
- lines: number of order lines; units: sum of the quantities
- subtotal: the sum of unit_price x quantity per line, before the bulk discount, rounded with money()
- total: equal to order_total(lines); discount: subtotal - total
- money values are Decimal; an empty list returns 0 for every value
- no change to shoplite/pricing.py and no new dependencies

## How to test
python -m pytest
```

## Reference: tests

```python
from decimal import Decimal

from shoplite.pricing import Line
from shoplite.summary import order_summary


def test_summary_without_bulk_discount():
    lines = [Line("A1", Decimal("2.50"), 4), Line("B2", Decimal("0.99"), 3)]
    assert order_summary(lines) == {
        "lines": 2,
        "units": 7,
        "subtotal": Decimal("12.97"),
        "discount": Decimal("0.00"),
        "total": Decimal("12.97"),
    }


def test_summary_shows_bulk_discount():
    lines = [Line("A1", Decimal("2.50"), 10), Line("C3", Decimal("12.00"), 1)]
    assert order_summary(lines) == {
        "lines": 2,
        "units": 11,
        "subtotal": Decimal("37.00"),
        "discount": Decimal("2.50"),
        "total": Decimal("34.50"),
    }


def test_summary_of_empty_order():
    assert order_summary([]) == {
        "lines": 0,
        "units": 0,
        "subtotal": Decimal("0.00"),
        "discount": Decimal("0.00"),
        "total": Decimal("0.00"),
    }


def test_summary_money_values_are_decimal():
    summary = order_summary([Line("B2", Decimal("0.99"), 3)])
    for key in ("subtotal", "discount", "total"):
        assert isinstance(summary[key], Decimal)
```

## Reference: pull request description

```markdown
## What
Adds order_summary(lines) in shoplite/summary.py: line count, units, subtotal before the bulk discount, discount and total.

Closes #1

## How it was tested
- Tests written first in tests/test_summary.py (failed, then passed)
- python -m pytest: all tests pass
- bandit -r shoplite: no issues in summary.py

## AI assistance
Plan from Copilot Chat (Plan). Implementation by an agent (Copilot CLI). I wrote and reviewed the tests and reviewed the diff line by line.
```

## Reference: one possible solution

If the agent gets stuck, compare its code with this version. Yours may differ and still be correct if the tests pass and the checklist holds.

```python
"""A short summary of an order: line count, units, subtotal, bulk discount and total."""
from decimal import Decimal

from shoplite.pricing import Line, money, order_total


def order_summary(lines: list[Line]) -> dict:
    """Summarise an order. Money values are Decimal, rounded to cents."""
    subtotal = money(sum((money(l.unit_price * l.quantity) for l in lines), Decimal("0")))
    total = order_total(lines)
    return {
        "lines": len(lines),
        "units": sum(l.quantity for l in lines),
        "subtotal": subtotal,
        "discount": money(subtotal - total),
        "total": total,
    }
```
