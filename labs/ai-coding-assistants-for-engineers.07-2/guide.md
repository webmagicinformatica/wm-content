# Lab: Debug a CSV import bug from its stack trace

**Goal:** Fix a real bug the careful way: reproduce it, give the agent the evidence, ask for ranked hypotheses, confirm the cause yourself, lock it in with a failing regression test, and only then let the agent fix the code.

**Where and cost:** GitHub Codespaces in your browser, on your own private `ai-assist-lab` repository. About 12 minutes. It uses GitHub Copilot Free (monthly limits apply) and your free monthly Codespaces allowance; check the current billing docs. No step needs a credit card.

## Before you start

Continue in your `ai-assist-lab` Codespace from the coupon lab, on an up-to-date `main`:

```bash
git switch main
git pull
python -m pytest
git switch -c fix/eu-csv
```

All tests should pass before you create the branch.

## Step 1: Reproduce the bug and copy the trace

1. Run the import on the normal file first, so you know what good looks like:

   ```bash
   python -m shoplite.csv_import data/orders.csv
   ```

   It prints `3 lines, total 24.97`.
2. Now the file from the shop's European supplier:

   ```bash
   python -m shoplite.csv_import data/orders_eu.csv
   ```

   It crashes. The last lines of the trace point at `parse_csv` in `shoplite/csv_import.py`, at the line that builds `Line(row["sku"], ...)`, and end with:

   ```text
   KeyError: 'sku'
   ```

3. Select the whole trace in the terminal, from `Traceback` to `KeyError`, and copy it. Also look at the input:

   ```bash
   head -n 2 data/orders_eu.csv
   ```

   You see `sku;unit_price;quantity` and `A1;2,50;4`.

## Step 2: Ask for ranked hypotheses, not a fix

1. Open the Chat view and choose **Ask** in the mode list, so nothing is edited yet. (In the terminal, `copilot` works too.)
2. Send this prompt, pasting your trace where shown:

   ```text
   python -m shoplite.csv_import data/orders_eu.csv fails. Full trace:
   <paste the trace>
   First two lines of the input:
   sku;unit_price;quantity
   A1;2,50;4
   Expected: "3 lines, total 24.97", the same as data/orders.csv.
   Nothing in parse_csv changed recently; this is the first file from this supplier.
   Do not fix anything yet. Give me up to three hypotheses, most likely first,
   and a quick check that would confirm or rule out each one.
   ```

3. Read the answer. A good one ranks something like this, in its own words:
   - The file uses `;` as the delimiter, so `csv.DictReader` sees one column named `sku;unit_price;quantity`.
   - The file starts with a byte order mark (BOM), so the first header is not exactly `sku`.
   - The header is spelled differently or has extra spaces.

   It may also warn that `2,50` uses a decimal comma, which `Decimal` will not accept. Keep that in mind.

## Step 3: Confirm the cause yourself, then write a failing regression test

1. Check the top hypothesis by printing the first row as `DictReader` sees it:

   ```bash
   python -c "import csv; print(next(csv.DictReader(open('data/orders_eu.csv', newline=''))))"
   ```

   You see `{'sku;unit_price;quantity': 'A1;2', None: ['50;4']}`. There is one long column name and the price was split at its comma. The delimiter is confirmed as the cause.
2. Rule out the BOM: `head -c 3 data/orders_eu.csv | od -c` shows `s k u`, with no extra bytes before it.
3. Add this test to the end of `tests/test_csv_import.py`:

   ```python
   def test_parse_csv_eu_format():
       """Regression: semicolons and decimal commas used to raise KeyError: 'sku'."""
       lines = parse_csv("data/orders_eu.csv")
       assert len(lines) == 3
       assert lines[0].sku == "A1"
       assert lines[0].unit_price == Decimal("2.50")
       assert lines[1].quantity == 3
   ```

   The file already imports `Decimal` and `parse_csv`; if yours doesn't, add the imports at the top.
4. Run `python -m pytest`. The new test fails with `KeyError: 'sku'` and everything else passes. Commit the test now, so you can prove later that the agent did not change it:

   ```bash
   git add tests/test_csv_import.py
   git commit -m "Add failing regression test for EU-format CSV import"
   ```

## Step 4: Let the agent fix it, then verify

1. Switch the chat to **Agent** and send:

   ```text
   Fix parse_csv in shoplite/csv_import.py so tests/test_csv_import.py::test_parse_csv_eu_format
   passes. Cause (confirmed): the file uses ';' as the delimiter and a decimal comma in unit_price.
   Detect the delimiter with csv.Sniffer().sniff(sample, delimiters=",;") on the first 1024
   characters, then seek back to the start; fall back to the default comma dialect if sniffing
   fails. Turn a decimal comma in unit_price into a dot before Decimal(). Do not edit tests,
   do not catch and ignore errors. Run python -m pytest.
   ```

2. Allow the test run when asked. If the agent fixes only the delimiter, the next error is `decimal.InvalidOperation`. That is the decimal comma, as predicted.
3. Review the diff in **Source Control**. Only `shoplite/csv_import.py` changes. Look for the sniffing, the `f.seek(0)`, and `.replace(",", ".")` on the price. Reject any `try/except` that skips bad rows, or any special case for the file name: those hide the symptom.
4. Check both files and the suite yourself:

   ```bash
   python -m shoplite.csv_import data/orders_eu.csv
   python -m shoplite.csv_import data/orders.csv
   python -m pytest
   ```

   Both imports print `3 lines, total 24.97`, and every test passes.
5. Commit with a message that states the cause, then merge:

   ```bash
   git add shoplite/csv_import.py
   git commit -m "Fix EU CSV import: detect ';' delimiter and decimal commas" -m "Cause: parse_csv assumed comma-separated files, so a semicolon file had one column and row['sku'] raised KeyError. Prices like 2,50 also failed in Decimal."
   git push -u origin fix/eu-csv
   git switch main
   git merge fix/eu-csv
   git push
   ```

## Check your work

- `python -m shoplite.csv_import data/orders_eu.csv` prints `3 lines, total 24.97`.
- `test_parse_csv_eu_format` is in `tests/test_csv_import.py`, was committed while failing, and now passes with the rest of the suite.
- `git log -1` on `main` shows the fix, and its message states the cause.

## Clean up

Nothing to clean up. Keep the `fix/eu-csv` branch pushed and the merged `main` for the next lab. Stop the Codespace if you take a break.
