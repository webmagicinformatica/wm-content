# Lab: Review an AI change and catch what it got wrong

**Goal:** review an AI-written `export_report` function the way you would review a colleague's pull request, find every planted problem before you run anything, then fix them in small, clear commits with `git add -p`.

**Where and cost:** GitHub Codespaces in your browser, on your own `ai-assist-lab` repository. About 15 minutes. Free: it uses your personal Codespaces allowance (check the current billing docs) and GitHub Copilot Free, which has monthly limits. No step needs a credit card.

**Before you start:** continue in your `ai-assist-lab` Codespace from the skills lab. You are on `main`, the working tree is clean, and `python -m pytest` passes (the rounding fix, the bulk discount, quantity validation and the `write-tests` skill are all in place). Open the Codespace from github.com/codespaces if it is stopped.

## 1. Create a branch and add the AI change

1. In the terminal (**Terminal > New Terminal** if none is open), check your starting point:

   ```bash
   git switch main
   git pull
   git status
   python -m pytest
   ```

   `git status` should say the working tree is clean, and pytest should report that every test passed.

2. Create the branch:

   ```bash
   git switch -c feature/export-report
   ```

3. Paste this snippet into the terminal and press Enter. It plays the part of an assistant that was asked to "add a function that exports order lines to a CSV report, with a test". It writes two files.

   ```bash
   cat > shoplite/report.py <<'EOF'
   """Export order lines to a CSV report file."""
   import csv
   import json
   import os

   from shoplite.pricing import Line


   def export_report(lines: list[Line], path: str, currency: str = "EUR") -> bool:
       """Write one row per line and a total row, with amounts in the given currency.

       Returns True when the report was written.
       """
       try:
           os.system(f"mkdir -p {os.path.dirname(path)}")
           grand_total = 0
           with open(path, "w", newline="", encoding="utf-8") as f:
               writer = csv.writer(f)
               writer.writerow(["sku", "unit_price", "quantity", "line_total"])
               for line in lines:
                   total = line.unit_price * line.quantity
                   grand_total += total
                   writer.writerow([line.sku, line.unit_price, line.quantity, total])
               writer.writerow(["TOTAL", "", "", grand_total])
           return True
       except:
           return False
   EOF
   cat > tests/test_report.py <<'EOF'
   from decimal import Decimal

   from shoplite.pricing import Line
   from shoplite.report import export_report


   def test_export_report(tmp_path):
       lines = [Line("A1", Decimal("2.50"), 4), Line("B2", Decimal("2.50"), 10)]
       result = export_report(lines, str(tmp_path / "report.csv"))
       assert result is not None
   EOF
   ```

4. Commit the draft as it arrived, so the review has a clear starting point:

   ```bash
   git add shoplite/report.py tests/test_report.py
   git commit -m "Add AI-written export_report draft (unreviewed)"
   ```

## 2. Review the diff before running anything

1. Show the change as a diff:

   ```bash
   git show --stat HEAD
   git show HEAD
   ```

   You can also open **Source Control** (the branch icon in the left bar), or open both files in the editor.

2. Read every line with the review checklist in mind: does it do what was asked; invented or wrong calls; edge cases and errors; tests that really test; security (input, shell, injection); dependencies; style and naming; dead code. Compare the code with `AGENTS.md` and with `shoplite/pricing.py`.

3. Write your findings in a scratch file or on paper. There are five planted problems. Don't run anything yet, and don't read the answer list at the end until you have your own list.

## 3. Run the tests and a quick static check

1. Run the tests:

   ```bash
   python -m pytest
   ```

   Every test passes. That is the first lesson of this lab: passing tests prove only what the tests check.

2. Install the small `pyflakes` checker in the Codespace and run it. It is a development tool for this lab, not a project dependency, so it does not go into `pyproject.toml`.

   ```bash
   pip install pyflakes
   python -m pyflakes shoplite tests
   ```

   Expect one line saying `'json' imported but unused` in `shoplite/report.py`. The editor shows similar hints in **View > Problems** when a Python linter is active. Mark on your list which problems the tools found and which only your reading found.

## 4. Compare with an AI review, then fix in small commits

1. Open Copilot Chat (the chat icon at the top of the window, or **View > Chat**), choose **Ask** in the mode picker below the chat box, and add both files as context: type `#report.py` in the chat box and pick `shoplite/report.py` from the list, then do the same for `tests/test_report.py` (you can also drag a file from the Explorer onto the chat box). Send:

   ```text
   Review this new code as a strict reviewer. Follow AGENTS.md. List each problem with the line, why it matters and a fix. Do not edit files.
   ```

2. Compare its list with yours. Keep what is real, and note anything it missed or got wrong. Learners using Copilot CLI, Claude Code or Codex CLI can ask the same question there.

3. Fix one problem at a time. After each fix, run `python -m pytest`, then stage with `git add -p`, which shows each changed hunk and asks `Stage this hunk [y,n,q,a,d,...]?` (the list of keys varies a little between Git versions; `?` explains them). Read the hunk, answer `y` for parts of this fix and `n` for anything else, then commit. Work in this order so every commit keeps the tests green:

   | Fix | Commit message |
   |---|---|
   | Import `line_total` and `order_total`; use `line_total(line)` for each row and `order_total(lines)` for the total row; delete `grand_total` | `Use line_total and order_total in export_report` |
   | Replace the test with `read_rows` and the first test from the reference, which reads the CSV back and checks every row | `Test export_report rows, discount and total` |
   | Remove `try`/`except`, return `None`; add `import pytest` and the second test from the reference | `Raise export_report errors instead of returning False` |
   | Replace `os.system(...)` with `Path(path).parent.mkdir(parents=True, exist_ok=True)` | `Create the report folder with pathlib, not a shell command` |
   | Delete `import json`, `import os` and the `currency` parameter; fix the docstring | `Remove unused imports and the currency parameter` |

   For example, for the first fix:

   ```bash
   python -m pytest
   git add -p
   git commit -m "Use line_total and order_total in export_report"
   ```

4. When `python -m pyflakes shoplite tests` prints nothing and pytest passes, merge and push:

   ```bash
   git log --oneline -6
   git push -u origin feature/export-report
   git switch main
   git merge feature/export-report
   python -m pytest
   git push
   ```

## Check your work

- `git log --oneline -6` shows the draft commit followed by five small commits with clear messages.
- `python -m pytest` passes on `main`, including two tests in `tests/test_report.py`.
- `python -m pyflakes shoplite tests` prints nothing.
- Your list has all five problems from the answer list below, and you can say which ones pytest, pyflakes and Copilot did not catch.

## Clean up

Nothing to clean up. The branch is pushed and merged, and the next lab starts from `main`. Stop the Codespace if you take a break (**github.com/codespaces > ... > Stop codespace**).

## Answers: the five planted problems

1. **Totals bypass the pricing rules.** It multiplies `unit_price * quantity` itself instead of calling `line_total`, so the bulk discount and `money()` rounding are skipped. Ten units at 2.50 show 25.00 instead of 22.50, and the total is 35.00 instead of 32.50. AGENTS.md says money goes through `money()`.
2. **Every error is swallowed.** The bare `except:` turns any failure (a bad path, no permission, a bug) into `return False`, and nothing checks the return value. Errors should raise.
3. **A shell command built from the path.** `os.system(f"mkdir -p ...")` runs a shell with an unchecked path: a path containing `;` or spaces can run other commands or break. It also prints `mkdir: missing operand` when the path has no folder. `pathlib` does the job without a shell.
4. **Dead code and a promise it doesn't keep.** `json` is imported but unused (pyflakes finds this one), and the `currency` parameter and its docstring claim amounts are shown in a currency, but the parameter is never used.
5. **A test that tests nothing.** `assert result is not None` is always true, because the function returns `True` or `False`. It never opens the file, so it passes with wrong totals and even when nothing was written.

## Reference fix

`shoplite/report.py`:

```python
"""Export order lines to a CSV report file."""
import csv
from pathlib import Path

from shoplite.pricing import Line, line_total, order_total


def export_report(lines: list[Line], path: str) -> None:
    """Write one row per line and a total row to a CSV file at path.

    Errors (for example, no permission) are raised, not hidden.
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sku", "unit_price", "quantity", "line_total"])
        for line in lines:
            writer.writerow([line.sku, line.unit_price, line.quantity, line_total(line)])
        writer.writerow(["TOTAL", "", "", order_total(lines)])
```

`tests/test_report.py`:

```python
import csv
from decimal import Decimal

import pytest

from shoplite.pricing import Line
from shoplite.report import export_report


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_export_report_writes_lines_and_total(tmp_path):
    lines = [Line("A1", Decimal("2.50"), 4), Line("B2", Decimal("2.50"), 10)]
    out = tmp_path / "reports" / "orders.csv"
    export_report(lines, str(out))
    assert read_rows(out) == [
        ["sku", "unit_price", "quantity", "line_total"],
        ["A1", "2.50", "4", "10.00"],
        ["B2", "2.50", "10", "22.50"],
        ["TOTAL", "", "", "32.50"],
    ]


def test_export_report_raises_when_it_cannot_write(tmp_path):
    with pytest.raises(OSError):
        export_report([Line("A1", Decimal("2.50"), 4)], str(tmp_path))
```

The second test passes a folder as the file path, so opening it for writing fails and the error must reach the caller. The first test fails on the original draft (25.00 instead of 22.50), which shows it checks real behaviour.
