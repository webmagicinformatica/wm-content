# Lab: Plan, then build a bulk-discount rule in small steps

**Goal:** add a bulk discount to `shoplite` the plan-first way. You write a short spec, ask Copilot for a plan only, correct it, then build the change one small step at a time: run the tests, review the diff and commit after each step.

**Where and cost:** your `ai-assist-lab` Codespace in the browser, about 15 minutes. It uses GitHub Copilot Free and your free monthly Codespaces allowance for personal accounts (check the current billing docs). Copilot Free has monthly limits on chat; this lab needs only a few requests. No credit card is needed.

**Before you start:** continue in your `ai-assist-lab` Codespace from the previous lab, on `main`, with `AGENTS.md` and `.github/copilot-instructions.md` committed. Open it from github.com/codespaces if it is stopped. In the terminal, run `git pull` and then `python -m pytest`. You should still see `1 failed, 4 passed`: `test_money_rounds_half_up` fails because of the planted rounding bug. It keeps failing through this lab, and you fix it in a later lab. Leave it alone today.

If you use Copilot CLI, Claude Code or Codex CLI instead of Copilot Chat, follow the same steps with that tool's plan mode, or start your prompt with "Plan only. Don't edit any files."

## Write the spec

1. In the Explorer, right-click an empty area and choose **New Folder...**. Name: `docs`. Inside it, create a folder named `specs`, and inside that a file named `bulk-discount.md`.
2. Paste this content and save (Ctrl+S, or Cmd+S on macOS):

   ```markdown
   # Bulk discount

   ## Problem
   Customers who buy many units of one product should pay less per unit.

   ## Rule
   - A line with a quantity of 10 or more gets 10% off its line total.
   - A line with a quantity of 9 or less pays full price.
   - The discount is per line: units of different SKUs are not added together.

   ## Acceptance criteria
   - `line_total(Line("A1", Decimal("2.50"), 9))` returns `Decimal("22.50")` (no discount).
   - `line_total(Line("A1", Decimal("2.50"), 10))` returns `Decimal("22.50")` (25.00 minus 10%).
   - The discount is applied with `apply_discount()`, and money goes through `money()`.
   - Existing tests are not edited. New tests for exactly 9 and exactly 10 units pass.

   ## Out of scope
   - The rounding bug in `money()` (a known failing test, fixed separately).
   - Order-level discounts, coupons and the CSV import.
   ```

   The two expected totals are the same on purpose: 10 units at 10% off cost exactly what 9 units cost at full price.
3. Commit the spec. Open **Source Control** (Ctrl+Shift+G), type the message `Add bulk discount spec`, and select **Commit**. If VS Code asks whether to stage all changes, choose **Yes**.

## Ask for a plan only

1. Open Copilot Chat: select the Copilot icon at the top of the window, next to the search box, or press Ctrl+Alt+I. Select **New Chat** (the **+** icon) so no earlier conversation is in context.
2. In the agent picker at the bottom of the chat input, choose **Plan**. If you don't see **Plan**, choose **Ask**.
3. Attach the spec: select **Add Context...** (the paperclip), then pick `docs/specs/bulk-discount.md`. You can also type `#` in the input and choose the file.
4. Send this prompt:

   ```text
   Plan only. Don't edit any files yet.
   Goal: implement the bulk discount in the attached spec.
   Context: shoplite/pricing.py (line_total, apply_discount) and tests/test_pricing.py. Follow AGENTS.md.
   Constraints: standard library only. Use apply_discount(). Don't change money() or any existing test.
   Check: python -m pytest, with new tests for exactly 9 and exactly 10 units.
   Give me the files to change, numbered steps small enough to commit one at a time, the tests to add, and any risks.
   ```

5. Read the plan. A good plan changes only `line_total` in `shoplite/pricing.py`, calls `apply_discount`, and adds two tests to `tests/test_pricing.py`. It should not touch `money()`, `order_total` or the CSV import. If the Plan agent asks you questions, answer them from the spec.
6. Correct anything wrong in the chat, with specifics. For example: "Don't fix money(), it is out of scope", or "Don't add a discount parameter to order_total". Ask for the revised plan. Don't select **Start Implementation** (or any similar button that hands the plan to the agent): you build it step by step yourself.

The exact wording of the plan varies between runs. What matters is that it matches the spec and splits the work into small steps.

## Step 1: change line_total

1. Open `shoplite/pricing.py` and select the whole `line_total` function.
2. Press Ctrl+I (Cmd+I on macOS) to open inline chat, and type: `Give 10% off when line.quantity >= 10, using apply_discount. Put the minimum quantity and the percent in named constants. Keep money().` Press Enter.
3. Review the diff in the editor. Check that the comparison is `>=` (not `>`), that it calls `apply_discount`, and that nothing outside `line_total` and the new constants changed. Select **Accept** (in some versions **Keep**), or **Discard** and try again with a more specific instruction.
4. In the terminal, run:

   ```bash
   python -m pytest
   ```

   Expect `1 failed, 4 passed`: the same rounding failure as before, and nothing new broken.
5. In **Source Control**, select `pricing.py` to see the diff once more, then commit with the message `Apply bulk discount in line_total`.

## Step 2: add the boundary tests

1. Open `tests/test_pricing.py`, place the cursor on an empty line at the end, and press Ctrl+I.
2. Type: `Add two tests: line_total for Line("A1", Decimal("2.50"), 9) is 22.50, and for 10 units it is 22.50 after the 10% discount.` Press Enter, review the diff and accept it. Check that no existing test changed.
3. Run `python -m pytest`. Expect `1 failed, 6 passed`. The only failure is still `test_money_rounds_half_up`.
4. Check that the 10-unit test really tests the discount: in `pricing.py`, temporarily change `>=` to `>` and run the tests. The 10-unit test should now fail. Change it back and run the tests again.
5. Commit with the message `Add bulk discount tests for 9 and 10 units`, then push: select **Sync Changes** in Source Control, or run `git push`.

## Check your work

- `python -m pytest` shows `1 failed, 6 passed`, and the failure is only `test_money_rounds_half_up`.
- `docs/specs/bulk-discount.md` is in the repository on GitHub.
- `git log --oneline -4` shows three small commits from this lab (spec, code, tests) on top of the previous lab's work.

<details>
<summary>If you get stuck: a reference solution</summary>

In `shoplite/pricing.py`, add the constants under `CENT` and replace `line_total`:

```python
CENT = Decimal("0.01")
BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_PERCENT = 10
```

```python
def line_total(line: Line) -> Decimal:
    """Unit price times quantity, with 10% off when the quantity is 10 or more."""
    total = money(line.unit_price * line.quantity)
    if line.quantity >= BULK_MIN_QUANTITY:
        return apply_discount(total, BULK_DISCOUNT_PERCENT)
    return total
```

Add to the end of `tests/test_pricing.py`:

```python
def test_no_bulk_discount_at_9_units():
    assert line_total(Line("A1", Decimal("2.50"), 9)) == Decimal("22.50")


def test_bulk_discount_at_10_units():
    # 10 x 2.50 = 25.00, minus 10% = 22.50
    assert line_total(Line("A1", Decimal("2.50"), 10)) == Decimal("22.50")
```

With these changes `python -m pytest` shows `1 failed, 6 passed`.

</details>

## Clean up

Nothing to clean up: keep the repository, the spec and the commits for the next labs. Make sure your commits are pushed, and stop the Codespace if you take a break (github.com/codespaces, then **...** next to the Codespace, then **Stop codespace**).
