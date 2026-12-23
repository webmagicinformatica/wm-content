# Lab: Scan AI-written code for security issues and risky dependencies

**Goal:** add an AI-written admin report to `shoplite`, catch its security problems with Bandit and `detect-secrets`, fix them with your assistant, and check a suggested package before you install anything.

**Where and cost:** GitHub Codespaces in your browser, on your own private `ai-assist-lab` repository. About 15 minutes. Free: Bandit, `detect-secrets` and `pip-audit` are open-source tools, Copilot Free has monthly limits, and Codespaces time comes from your free monthly allowance (check the current billing docs).

**Before you start:** you need your `ai-assist-lab` repository with the work from the earlier labs. The API key in this lab is fake and has never worked anywhere, so nothing needs to be revoked.

## Open the repository and create a branch

1. Go to **github.com/codespaces** and open the Codespace for `ai-assist-lab` (or open the repository and choose **Code > Codespaces**).
2. Open a terminal with **Terminal > New Terminal** and start from an up-to-date `main`:

   ```bash
   git checkout main
   git pull
   git checkout -b fix/admin-report
   ```

   Git says `Switched to a new branch 'fix/admin-report'`.

## Add the AI-written report

3. Paste this whole block into the terminal. It creates the report exactly as an assistant might have written it:

   ```bash
   cat > shoplite/admin_report.py <<'EOF'
   """Admin sales report for shoplite. AI-written draft: review before use."""
   import sqlite3
   import subprocess
   import sys

   from shoplite.csv_import import parse_csv

   DEBUG = True
   API_KEY = "EXAMPLE-NOT-A-REAL-KEY"


   def load_orders(path: str) -> sqlite3.Connection:
       conn = sqlite3.connect(":memory:")
       conn.execute("CREATE TABLE orders (sku TEXT, unit_price TEXT, quantity INTEGER)")
       for line in parse_csv(path):
           conn.execute(
               "INSERT INTO orders VALUES (?, ?, ?)",
               (line.sku, str(line.unit_price), line.quantity),
           )
       return conn


   def sales_for_sku(conn: sqlite3.Connection, sku: str) -> list[tuple]:
       query = f"SELECT sku, unit_price, quantity FROM orders WHERE sku = '{sku}'"
       if DEBUG:
           print(f"debug: key={API_KEY} query={query}")
       return conn.execute(query).fetchall()


   def archive(path: str) -> None:
       subprocess.run(f"gzip -k {path}", shell=True, check=True)


   def main() -> None:
       conn = load_orders(sys.argv[1])
       rows = sales_for_sku(conn, sys.argv[2])
       print(f"{len(rows)} rows for {sys.argv[2]}")


   if __name__ == "__main__":
       main()
   EOF
   ```

4. Try it, first with a normal SKU and then with a quote in the input:

   ```bash
   python -m shoplite.admin_report data/orders.csv A1
   python -m shoplite.admin_report data/orders.csv "x' OR '1'='1"
   ```

   The first run prints a `debug:` line with the key and the query, then `1 rows for A1`. The second prints `3 rows for x' OR '1'='1`: the input changed the query and returned every row. That is SQL injection. Notice also that debug mode printed the key. Do not commit anything yet.

## Run the scanners on the draft

5. Install the three scanners and run Bandit on the package:

   ```bash
   pip install bandit detect-secrets pip-audit
   bandit -r shoplite
   ```

   Bandit lists each issue with an ID, a **Severity**, a **Confidence** and the file and line. Expect three: **B404** (importing `subprocess`, Low), **B608** (SQL built from a string, Medium) and **B602** (`subprocess` with `shell=True`, **High**). The summary under **Run metrics** counts them by severity. Bandit does not flag `DEBUG = True` or `API_KEY`: a linter is one layer, not the whole review.
6. `detect-secrets` only scans files Git tracks, so stage the file first (staging is not a commit), then scan:

   ```bash
   git add -A
   detect-secrets scan
   ```

   The output is JSON. Look at the `"results"` object at the end: it lists `shoplite/admin_report.py` with `"type": "Secret Keyword"` and the line number of `API_KEY`. Bandit missed this; the secret scanner caught it.

## Fix the code with your assistant

7. In the Copilot Chat view (**View > Chat**), choose **Agent**, attach `shoplite/admin_report.py` and send:

   > Fix the security problems in shoplite/admin_report.py: use a parameterised query, replace the shell gzip call with Python's gzip module, read the API key from the SHOPLITE_API_KEY environment variable when it is needed, and turn DEBUG off unless SHOPLITE_DEBUG=1. Never print the key. Add tests in tests/test_admin_report.py, including one that passes "x' OR '1'='1" as the SKU. Don't add dependencies.

   If you use Copilot CLI instead, run `copilot` in the repository root and send the same prompt; approve each tool request yourself. Claude Code or Codex CLI work the same way.
8. Review the diff before you keep it. Look for: a `?` placeholder with the SKU passed separately to `execute`, no `subprocess` import, `os.environ` for the key, `DEBUG` read from the environment, and no key in any `print`. Compare with the reference at the end of this guide if you are unsure.
9. Re-run every check:

   ```bash
   bandit -r shoplite
   git add -A
   detect-secrets scan
   python -m shoplite.admin_report data/orders.csv "x' OR '1'='1"
   python -m pytest
   ```

   Bandit now ends with `No issues identified.`, `"results"` is `{}`, the injection attempt prints `0 rows for x' OR '1'='1`, and all tests pass. If the secret scan still lists the file, the key is still in the code: ask the assistant to remove it and scan again.

## Check a suggested package before installing

10. In Copilot Chat, switch to **Ask** and send: `Which Python library should I use to parse dates like 2026-12-31 in shoplite?`
11. Before installing anything it names, open **pypi.org** and search for the exact package name. On the project page, check:
    - the name matches exactly (for example, `python-dateutil` is the package you install, even though you import `dateutil`)
    - **Release history**: a long history, not one brand-new release
    - **Project links** and **Maintainers**: a real source repository and known maintainers
    - if the search finds nothing, the package does not exist: do not install a similar name

    Terminal fallback: `pip index versions python-dateutil` lists the published versions.
12. Decide. For ISO dates like `2026-12-31`, the standard library's `date.fromisoformat` is enough, so you need no new dependency, and `AGENTS.md` says to ask before adding one. Install a package only if your check passed and you have a real need.
13. Audit what is installed in your Codespace:

    ```bash
    pip-audit
    ```

    It audits every package installed in the Codespace's Python, not only yours. It prints `No known vulnerabilities found`, or a table with **Name**, **Version**, **ID** and **Fix Versions**, and it may add a second table of packages it could not audit (**Skip Reason**), which you can ignore here. If one of the tools you installed in this lab is listed, upgrade it with `pip install --upgrade <name>` and run `pip-audit` again. Packages that came with the Codespace image are not part of `shoplite`; in a real project you audit the project's own dependencies, for example with `pip-audit -r requirements.txt`.

## Commit and merge

14. Commit, merge into `main` and push:

    ```bash
    git add -A
    git commit -m "Add admin report with parameterised SQL and key from environment"
    git checkout main
    git merge fix/admin-report
    git push
    ```

## Check your work

- `bandit -r shoplite` reports no High-severity issues in `admin_report.py` (ideally `No issues identified.`).
- `detect-secrets scan` shows `"results": {}`, and `git log -p` shows no key in any commit.
- You checked every package the assistant suggested on PyPI before installing it, and `pip-audit` ran.
- `python -m pytest` passes, and `main` on GitHub has the new files.

## Clean up

Nothing to clean up (the key in the lab was fake); stop the Codespace if you take a break (**github.com/codespaces > ... > Stop codespace**). Keep the repository and the `main` branch for the next lab.

## Reference: one good fix

Your assistant's version may differ. This one passes Bandit, `detect-secrets` and the tests:

```python
"""Admin sales report for shoplite."""
import gzip
import os
import shutil
import sqlite3
import sys

from shoplite.csv_import import parse_csv

DEBUG = os.environ.get("SHOPLITE_DEBUG") == "1"


def api_key() -> str:
    """Read the report service key from the environment, never from code."""
    return os.environ["SHOPLITE_API_KEY"]


def load_orders(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (sku TEXT, unit_price TEXT, quantity INTEGER)")
    for line in parse_csv(path):
        conn.execute(
            "INSERT INTO orders VALUES (?, ?, ?)",
            (line.sku, str(line.unit_price), line.quantity),
        )
    return conn


def sales_for_sku(conn: sqlite3.Connection, sku: str) -> list[tuple]:
    query = "SELECT sku, unit_price, quantity FROM orders WHERE sku = ?"
    if DEBUG:
        print(f"debug: query={query} sku={sku!r}")
    return conn.execute(query, (sku,)).fetchall()


def archive(path: str) -> None:
    with open(path, "rb") as src, gzip.open(f"{path}.gz", "wb") as dst:
        shutil.copyfileobj(src, dst)


def main() -> None:
    conn = load_orders(sys.argv[1])
    rows = sales_for_sku(conn, sys.argv[2])
    print(f"{len(rows)} rows for {sys.argv[2]}")


if __name__ == "__main__":
    main()
```

```python
# tests/test_admin_report.py
from shoplite.admin_report import load_orders, sales_for_sku


def test_sales_for_sku_finds_one_sku():
    conn = load_orders("data/orders.csv")
    assert len(sales_for_sku(conn, "A1")) == 1


def test_sales_for_sku_treats_quotes_as_data():
    conn = load_orders("data/orders.csv")
    assert sales_for_sku(conn, "x' OR '1'='1") == []
```
