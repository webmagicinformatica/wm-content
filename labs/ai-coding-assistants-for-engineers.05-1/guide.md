# Lab: Share a 'write tests' skill and use it from two tools

**Goal:** Turn your "write tests" prompt into a shared skill in the repository, use it from the Copilot agent in VS Code and from Copilot CLI, and keep only the tests that are correct and useful.

**Where and cost:** GitHub Codespaces in your browser, on your own `ai-assist-lab` repository. About 15 minutes. It uses GitHub Copilot Free and your personal free Codespaces allowance; no step needs a credit card. Copilot Free has monthly limits, so keep prompts focused.

**Before you start:** Continue in your `ai-assist-lab` Codespace on an up-to-date `main`, as the previous lab left it (rounding fixed, bulk discount, quantity validation). Run `git pull` and `python -m pytest`; every test should pass. Copilot CLI should already be installed (run `copilot --version` to check). If you use Claude Code instead, it reads skills from `.claude/skills`, so put a copy of the folder there.

## Step 1: Create the skill

1. In the Explorer, right-click the repository root and choose **New Folder**. Name: `.github/skills/write-tests`.
2. Right-click the new `write-tests` folder, choose **New File**, and name it `SKILL.md`.
3. Paste this and save (Ctrl+S, or Cmd+S on a Mac):

```markdown
---
name: write-tests
description: Write pytest tests for a named Python function in this repository, covering normal, boundary and error cases. Use when asked to write, add or improve tests.
---

# Write tests

Follow the rules in AGENTS.md. Then:

1. Read the named function, its docstring and the code it calls.
2. Put the tests in the file the user names, or in `tests/test_<module>.py`.
3. Cover three kinds of case:
   - normal: typical inputs and the exact expected result;
   - boundary: the edges of every range (for example 0 and 100) and empty input;
   - error: invalid input, checked with `pytest.raises` and the exact exception type.
4. Build money values from strings, such as `Decimal("2.50")`, never from floats.
5. Write one behaviour per test, named `test_<function>_<behaviour>`. Use `pytest.mark.parametrize` for similar cases and `tmp_path` for files.
6. Never edit existing tests and never change code under `shoplite/` to make a test pass. If a test fails, report it as a possible bug.
7. Run `python -m pytest` and list each new test with what it checks.
```

The `name` must match the folder name. The description tells the agent when the skill applies, so it is the most important line.

## Step 2: Use the skill from the VS Code agent

1. Open Copilot Chat (the chat icon in the title bar, or Ctrl+Alt+I) and choose **Agent** in the mode picker at the bottom of the chat box.
2. Send this prompt:

   ```text
   Use the write-tests skill to write tests for apply_discount in shoplite/pricing.py. Put them in tests/test_discount.py.
   ```

   Copilot loads skills automatically when a task matches their description; naming the skill makes that more reliable.
3. Check that it used the skill: expand the steps in the response and look for a read of `.github/skills/write-tests/SKILL.md`. If there is none, start a new chat and type `/`: `write-tests` should be in the list. If it is missing, check the folder path and that the file is named `SKILL.md` with the frontmatter at the very top, then see the VS Code docs on agent skills.
4. Approve the test run when asked, after reading the command.
5. Review `tests/test_discount.py` before you select **Keep**. Good tests look roughly like this:

```python
from decimal import Decimal

import pytest

from shoplite.pricing import apply_discount


def test_apply_discount_takes_percent_off():
    assert apply_discount(Decimal("100.00"), 10) == Decimal("90.00")


def test_apply_discount_zero_percent_keeps_amount():
    assert apply_discount(Decimal("19.99"), 0) == Decimal("19.99")


def test_apply_discount_hundred_percent_gives_zero():
    assert apply_discount(Decimal("19.99"), 100) == Decimal("0.00")


def test_apply_discount_rounds_half_up_to_cents():
    # 50% of 0.05 is 0.025, which rounds half up to 0.03
    assert apply_discount(Decimal("0.05"), 50) == Decimal("0.03")


@pytest.mark.parametrize("percent", [-1, 101])
def test_apply_discount_rejects_percent_outside_0_to_100(percent):
    with pytest.raises(ValueError):
        apply_discount(Decimal("10.00"), percent)
```

Your tests will differ. Look for exact expected values, both edges of the 0 to 100 range, and `pytest.raises(ValueError)`. Delete any test that only checks the result "is not None", uses floats, or copies the function's own formula.

## Step 3: Use the skill from Copilot CLI

1. Open a terminal (**Terminal > New Terminal**) in the repository root and run `copilot`. Trust the folder if asked.
2. Optional: type `/skills list` to see the skills it found (see `/help` if your version names the command differently). If you created the skill while Copilot CLI was already running, run `/skills reload` first.
3. Send:

   ```text
   Use the write-tests skill to add tests for parse_csv in shoplite/csv_import.py to tests/test_csv_import.py.
   ```

4. Answer each approval prompt yourself after reading it. Don't choose to allow all tools.
5. Review the diff. Useful tests for `parse_csv` write small files with `tmp_path` and check real behaviour, for example:

```python
def write_csv(tmp_path, text):
    path = tmp_path / "orders.csv"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_parse_csv_reads_types(tmp_path):
    path = write_csv(tmp_path, "sku,unit_price,quantity\nA1,2.50,4\n")
    assert parse_csv(path) == [Line("A1", Decimal("2.50"), 4)]


def test_parse_csv_header_only_gives_no_lines(tmp_path):
    path = write_csv(tmp_path, "sku,unit_price,quantity\n")
    assert parse_csv(path) == []


def test_parse_csv_rejects_zero_quantity(tmp_path):
    path = write_csv(tmp_path, "sku,unit_price,quantity\nA1,2.50,0\n")
    with pytest.raises(ValueError):
        parse_csv(path)


def test_parse_csv_rejects_missing_column(tmp_path):
    path = write_csv(tmp_path, "sku,unit_price\nA1,2.50\n")
    with pytest.raises(KeyError):
        parse_csv(path)
```

These need `import pytest` and `from shoplite.pricing import Line` at the top of the file. Don't keep a test that expects `data/orders_eu.csv` to crash: that crash is a bug you will fix later. Type `/exit` when you are done.

## Step 4: Run, keep and commit

1. Run the tests:

   ```bash
   python -m pytest
   ```

   Every test should pass. If a new test fails, read it: either the test is wrong (delete or fix it) or it found a real bug (note it; don't change `shoplite/` in this lab).
2. Commit and push:

   ```bash
   git add .github/skills tests
   git commit -m "Add write-tests skill and tests for apply_discount and parse_csv"
   git push
   ```

## Check your work

- `.github/skills/write-tests/SKILL.md` is committed on `main`.
- Both tools used the skill: you saw the VS Code agent read `SKILL.md`, and Copilot CLI followed its steps.
- `tests/test_discount.py` and the new tests in `tests/test_csv_import.py` pass and check real behaviour: exact values, range edges and errors.

## Clean up

Nothing to clean up; keep the skill and the tests for the next labs. Stop the Codespace if you take a break.
