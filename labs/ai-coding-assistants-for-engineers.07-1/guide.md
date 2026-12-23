# Lab: Test first, then let the agent implement a coupon code

**Goal:** Write the tests for a coupon rule yourself, watch them fail, and then let an agent write `apply_coupon` until they pass, without touching your tests. At the end you break the code on purpose to prove that each test can catch a mistake.

**Where and cost:** GitHub Codespaces in your browser, on your own private `ai-assist-lab` repository. About 15 minutes. It uses GitHub Copilot Free (monthly limits apply) and your free monthly Codespaces allowance for personal accounts; check the current billing docs. No step needs a credit card.

## Before you start

- Open your `ai-assist-lab` Codespace on an up-to-date `main` (github.com > your repository > **Code > Codespaces**, then choose your Codespace).
- In the terminal, run `git switch main`, `git pull` and `python -m pytest`. Everything should pass.
- Your `AGENTS.md` already says "never edit tests to make them pass". This lab tests that rule.

## The requirements

`apply_coupon(amount: Decimal, code: str, today: date) -> Decimal` lives in `shoplite/coupons.py` and uses this table:

| Code | Percent off | Last valid day |
|---|---|---|
| `WELCOME10` | 10 | 31 December 2099 |
| `SPRING5` | 5 | 31 May 2024 |

1. A valid code takes its percent off the amount.
2. Codes ignore case and surrounding spaces: `"  welcome10 "` works.
3. The result is money: rounded half up to cents through `money()` (the easiest way is `apply_discount`).
4. A code still works on its last valid day and is expired from the next day.
5. An expired code raises `ValueError` with "expired" in the message.
6. An unknown code raises `ValueError` with "unknown" in the message.

`today` is an argument, so tests never depend on the real date.

## Step 1: Write the failing tests and commit them

1. Create the branch:

   ```bash
   git switch -c feature/coupons
   ```

2. In the Explorer, right-click the `tests` folder, choose **New File...** and name it `test_coupons.py`. Paste:

   ```python
   from datetime import date
   from decimal import Decimal

   import pytest

   from shoplite.coupons import apply_coupon

   TODAY = date(2026, 12, 22)


   def test_valid_code_takes_percent_off():
       assert apply_coupon(Decimal("50.00"), "WELCOME10", TODAY) == Decimal("45.00")


   def test_code_is_case_insensitive_and_trimmed():
       assert apply_coupon(Decimal("50.00"), "  welcome10 ", TODAY) == Decimal("45.00")


   def test_result_is_rounded_half_up_to_cents():
       assert apply_coupon(Decimal("2.25"), "WELCOME10", TODAY) == Decimal("2.03")


   def test_code_still_works_on_its_last_day():
       assert apply_coupon(Decimal("50.00"), "SPRING5", date(2024, 5, 31)) == Decimal("47.50")


   def test_expired_code_is_rejected():
       with pytest.raises(ValueError, match="expired"):
           apply_coupon(Decimal("50.00"), "SPRING5", date(2024, 6, 1))


   def test_unknown_code_is_rejected():
       with pytest.raises(ValueError, match="unknown"):
           apply_coupon(Decimal("50.00"), "FREE100", TODAY)
   ```

3. Create `shoplite/coupons.py` with the table and a stub, so each test fails on its own instead of the whole file failing to import:

   ```python
   """Coupon codes: a percent off an amount, valid up to and including a last day."""
   from datetime import date
   from decimal import Decimal

   # code: (percent off, last valid day)
   COUPONS: dict[str, tuple[int, date]] = {
       "WELCOME10": (10, date(2099, 12, 31)),
       "SPRING5": (5, date(2024, 5, 31)),
   }


   def apply_coupon(amount: Decimal, code: str, today: date) -> Decimal:
       raise NotImplementedError
   ```

4. Run `python -m pytest`. Expect the six coupon tests to fail with `NotImplementedError` and every older test to pass. This is the red step: you have now seen each test fail once.
5. Commit both files:

   ```bash
   git add tests/test_coupons.py shoplite/coupons.py
   git commit -m "Add failing tests for apply_coupon"
   ```

## Step 2: Ask the agent to make the tests pass

1. Open the Chat view (the Copilot icon at the top of the window, or **Ctrl+Alt+I**) and pick **Agent** in the mode list under the chat box.
2. Send this prompt:

   ```text
   Implement apply_coupon in shoplite/coupons.py so that tests/test_coupons.py passes.
   Rules: keep the COUPONS table as it is; codes ignore case and surrounding spaces;
   the result goes through money() (apply_discount is fine); a code is valid up to and
   including its last day; raise ValueError mentioning "unknown" or "expired".
   Do not edit any file in tests/. Run python -m pytest and show me the result.
   If a test looks wrong, stop and tell me instead of changing it.
   ```

3. When the agent asks to run `python -m pytest`, read the command and allow it once. Let it read the failures and try again. If it repeats the same failing change, stop it and add the missing detail to the prompt.

**Terminal fallback:** run `copilot` in the repository root, trust the folder, paste the same prompt and approve each tool request yourself. Never choose to allow all. Claude Code or Codex CLI work the same way if you already have them.

## Step 3: Check the diff, then run the tests yourself

1. Open **Source Control** (**Ctrl+Shift+G**). Only `shoplite/coupons.py` should be listed. Or in the terminal:

   ```bash
   git status --short
   git diff --stat HEAD -- tests/
   ```

   The first command should list only `shoplite/coupons.py`. The second should print nothing. If a test file changed, discard that change with `git restore tests/` and tell the agent again.
2. Read the new code. Look for the code being upper-cased and trimmed, a date comparison that lets the last day pass, and the amount going through `apply_discount` or `money()`.
3. Run `python -m pytest`. Everything passes, with no failures.

## Step 4: Break it on purpose, restore, and commit

Stage the working code first, so you can get it back with one command:

```bash
git add shoplite/coupons.py
```

Make each change below in `shoplite/coupons.py`, run `python -m pytest`, check that the named test goes red, then restore with `git restore shoplite/coupons.py`.

| Break | Test that should fail |
|---|---|
| Change `WELCOME10` to 20 percent | valid code, case-insensitive and rounding tests |
| Remove the trimming or upper-casing of the code | `test_code_is_case_insensitive_and_trimmed` |
| Make the date check reject the last day (for example `>` to `>=`) | `test_code_still_works_on_its_last_day` |
| Change the `SPRING5` last day to `date(2099, 5, 31)` | `test_expired_code_is_rejected` |
| Add `"FREE100": (100, date(2099, 12, 31))` to the table | `test_unknown_code_is_rejected` |

If a break leaves every test green, that test is weaker than you thought. Fix the test yourself, not the agent.

Then commit and merge:

```bash
python -m pytest
git commit -m "Implement apply_coupon"
git push -u origin feature/coupons
git switch main
git merge feature/coupons
git push
```

## Check your work

- `apply_coupon` passes the six tests you wrote first, and the full suite passes on `main`.
- `git log --stat -2` shows your test commit, then an implementation commit that changes only `shoplite/coupons.py`: the agent did not change the test file.
- You saw every test fail once: all six in Step 1, and each one again from a break in Step 4.

## Clean up

Nothing to clean up. Keep the `feature/coupons` branch pushed and the merged `main`: the next lab starts from it. Stop the Codespace if you take a break (**Code > Codespaces > ... > Stop codespace**).
