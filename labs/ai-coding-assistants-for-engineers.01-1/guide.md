# Lab: Create the lab repository in a Codespace and turn on Copilot Free

**Goal:** create your own private lab repository, `ai-assist-lab`, open it in a GitHub Codespace, add the small Python package `shoplite` with its tests, record the test baseline, and ask GitHub Copilot Chat a first question about the code. Every later lab starts from this repository.

**Where and cost:** GitHub Codespaces in your browser, on your own copy of the lab repository. About 12 minutes. Personal GitHub accounts get a monthly free allowance of Codespaces usage; check the current GitHub billing documentation for what it includes, and stop the Codespace when you take a break. GitHub Copilot Free has monthly limits, which this lab uses only lightly. No step needs a credit card.

## Before you start

- A GitHub account, signed in at github.com.
- A desktop browser. Nothing needs to be installed on your computer.
- Basic Git: you know what a commit and a push are.
- If you already have Claude Code or Codex CLI, you may use them in later labs instead of Copilot CLI. This lab only needs Copilot Chat.

## Create the repository

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `ai-assist-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page this is a check box, **Add a README file**).
3. Select **Create repository**. You land on the repository page, which shows `README.md`.

## Open a Codespace

4. On the repository page, select the green **Code** button, open the **Codespaces** tab, and select **Create codespace on main**.
5. Wait for VS Code to open in the browser. This can take a minute the first time.
6. If no terminal is open at the bottom, open one from the menu (the three-line icon at the top left): **Terminal > New Terminal**.
7. Check where you are:

   ```bash
   pwd
   ```

   It prints `/workspaces/ai-assist-lab`, the repository root. Run every command in this lab from here.

## Add the shoplite package

8. Install pytest:

   ```bash
   pip install pytest
   ```

   You see either `Successfully installed ...` or `Requirement already satisfied`. Both are fine.

9. Copy the whole block below, paste it into the terminal, and press **Enter** if the last line has not run yet. If the browser asks for permission to paste, allow it. While it pastes, you see lines starting with `>`; that is normal. The script prints nothing when it succeeds.

```bash
mkdir -p shoplite tests data
cat > shoplite/__init__.py <<'EOF'
"""shoplite: a tiny order-pricing package used in the AI coding assistant labs."""
EOF
cat > shoplite/pricing.py <<'EOF'
"""Prices, line totals and order totals. Money is Decimal, rounded half up to 2 places."""
from dataclasses import dataclass
from decimal import Decimal

CENT = Decimal("0.01")


@dataclass
class Line:
    sku: str
    unit_price: Decimal
    quantity: int


def money(value) -> Decimal:
    """Round a value to cents, half up (0.005 -> 0.01)."""
    return Decimal(str(round(float(value), 2)))


def line_total(line: Line) -> Decimal:
    return money(line.unit_price * line.quantity)


def apply_discount(amount: Decimal, percent: int) -> Decimal:
    """Take percent (0-100) off amount."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return money(amount * (100 - percent) / 100)


def order_total(lines: list[Line]) -> Decimal:
    return money(sum((line_total(l) for l in lines), Decimal("0")))
EOF
cat > shoplite/csv_import.py <<'EOF'
"""Read order lines from a CSV file with the columns sku, unit_price, quantity."""
import csv
import sys
from decimal import Decimal

from shoplite.pricing import Line, order_total


def parse_csv(path: str) -> list[Line]:
    lines = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lines.append(Line(row["sku"], Decimal(row["unit_price"]), int(row["quantity"])))
    return lines


def main() -> None:
    lines = parse_csv(sys.argv[1])
    print(f"{len(lines)} lines, total {order_total(lines)}")


if __name__ == "__main__":
    main()
EOF
cat > tests/test_pricing.py <<'EOF'
from decimal import Decimal

import pytest

from shoplite.pricing import Line, apply_discount, line_total, money, order_total


def test_line_total():
    assert line_total(Line("A1", Decimal("2.50"), 4)) == Decimal("10.00")


def test_money_rounds_half_up():
    assert money(Decimal("2.675")) == Decimal("2.68")


def test_order_total():
    lines = [Line("A1", Decimal("2.50"), 4), Line("B2", Decimal("0.99"), 3)]
    assert order_total(lines) == Decimal("12.97")


def test_apply_discount_rejects_bad_percent():
    with pytest.raises(ValueError):
        apply_discount(Decimal("10"), 120)
EOF
cat > tests/test_csv_import.py <<'EOF'
from decimal import Decimal

from shoplite.csv_import import parse_csv


def test_parse_csv():
    lines = parse_csv("data/orders.csv")
    assert len(lines) == 3
    assert lines[0].sku == "A1"
    assert lines[0].unit_price == Decimal("2.50")
EOF
printf 'sku,unit_price,quantity\nA1,2.50,4\nB2,0.99,3\nC3,12.00,1\n' > data/orders.csv
printf 'sku;unit_price;quantity\nA1;2,50;4\nB2;0,99;3\nC3;12,00;1\n' > data/orders_eu.csv
cat > pyproject.toml <<'EOF'
[project]
name = "shoplite"
version = "0.1.0"
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
EOF
printf '__pycache__/\n.pytest_cache/\n.venv/\n.env\n' > .gitignore
```

10. Check the files it created:

    ```bash
    git status --short
    ```

    You see five untracked entries: `.gitignore`, `data/`, `pyproject.toml`, `shoplite/` and `tests/`. The Explorer on the left shows the same files.

The package is small on purpose:

| File | What it holds |
|---|---|
| `shoplite/pricing.py` | `Line` (one order line), `money()` for rounding to cents, `line_total`, `apply_discount` and `order_total` |
| `shoplite/csv_import.py` | `parse_csv()`, which reads order lines from a CSV file |
| `tests/` | Five pytest tests for pricing and CSV import |
| `data/` | Two sample order files |

## Record the test baseline

11. Run the tests:

    ```bash
    python -m pytest
    ```

    The last line reads `1 failed, 4 passed`. The failing test is `tests/test_pricing.py::test_money_rounds_half_up`, with `AssertionError: assert Decimal('2.67') == Decimal('2.68')`.

    This failure is planted on purpose. `money()` rounds through a Python `float`, and `2.675` cannot be stored exactly as a float, so it rounds down to `2.67` instead of up to `2.68`. Leave it as it is: a later lab fixes it with an agent. For now, `1 failed, 4 passed` is the correct baseline.

12. Optional: run the CSV import on the sample file.

    ```bash
    python -m shoplite.csv_import data/orders.csv
    ```

    It prints `3 lines, total 24.97`.

## Commit and push

13. Commit the package and push it to GitHub. The Codespace already knows who you are, so no Git setup is needed.

    ```bash
    git add .
    git commit -m "Add shoplite"
    git push
    ```

    The commit reports the new files, and the push ends with a line like `main -> main`.

    UI alternative: open **Source Control** in the left bar, select **+** (Stage All Changes) next to **Changes**, type `Add shoplite` as the message, select **Commit**, then **Sync Changes**.

14. Refresh the repository page on github.com. You see the `shoplite`, `tests` and `data` folders next to `README.md`.

## Turn on Copilot Free

15. In a new browser tab, open github.com/settings/copilot (or your profile picture > **Settings** > **Copilot** in the left sidebar).
    - If you have no Copilot plan yet, the page offers **Copilot Free**. Select the option to start using it and confirm.
    - If you already have a Copilot plan, keep it. You don't need to change anything.
16. Back in the Codespace, look at the status bar at the bottom of the window for the **Copilot icon**. If it asks you to sign in, select it and sign in with your GitHub account. If the icon does not appear, open the Command Palette (**F1**) and run **Developer: Reload Window**.

## Ask Copilot Chat one question

17. Open `shoplite/csv_import.py` in the editor.
18. Open the Chat view: **View > Chat** from the menu, or the chat icon at the top of the window.
19. In the mode picker under the chat box, choose **Ask**, so that Copilot answers without changing files.
20. Type this question and press **Enter**:

    ```text
    Explain what parse_csv in shoplite/csv_import.py does and which CSV columns it expects.
    ```

    AI answers vary, so the wording will differ. Look for these points: it reads the file with `csv.DictReader`, it expects the columns `sku`, `unit_price` and `quantity`, and it returns a list of `Line` objects. If the answer mentions something that is not in the file, that is a good reminder to check what an assistant tells you. Don't apply any code it suggests.

## Check your work

- The private repository `ai-assist-lab` exists on GitHub and shows the `shoplite` package, `tests`, `data`, `pyproject.toml` and `.gitignore`, pushed in a commit named "Add shoplite".
- `python -m pytest` shows `1 failed, 4 passed`, and the failing test is `test_money_rounds_half_up`.
- Copilot Chat answered your question about `parse_csv`.

## Clean up

Stop the Codespace when you finish, so it does not use your free allowance while idle: go to github.com/codespaces, select **...** next to your `ai-assist-lab` codespace, and select **Stop codespace**. Keep the repository and the Codespace: the next labs continue in them.
