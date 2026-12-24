# Lab: Refactor the inventory into functions and a module

**Goal:** turn the one-file inventory script from the last lab into reusable, typed functions in a proper module, `src/opsctl/inventory.py`, and call them from the `opsctl` command. Along the way you use dictionaries, `Counter`, `defaultdict`, a set difference and `sorted` with a key, run a module with `python -m`, and see how a file named like a standard library module breaks an import.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 30 minutes. It uses your free Codespaces allowance only; no cloud account is needed.

## Before you start

- You finished the previous lab: `inventory.py` and `data/inventory.txt` are in `py-lab`.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Create the inventory module

1. In the editor, create the file `src/opsctl/inventory.py`, next to the `__init__.py` that uv created, with this content:

   ```python
   """Parse and summarise a plain-text server inventory."""
   from collections import Counter, defaultdict

   SAMPLE = """
   # name region state cpu memory_gb
   web-01 eu-west running 4 16
   web-02 eu-west running 4 16
   api-01 us-east running 8 32

   db-01 us-east running 16 64
   batch-01 eu-west stopped 8 32
   cache-01 ap-south running 2 8
   old-01 us-east stopped 2 4
   """

   MONITORED = {"web-01", "web-02", "api-01", "db-01", "mail-01"}


   def parse_line(line: str) -> dict | None:
       """Turn one inventory line into a record, or None for blanks, comments and bad lines."""
       line = line.strip()
       if not line or line.startswith("#"):
           return None
       parts = line.split()
       if len(parts) != 5 or not (parts[3].isdigit() and parts[4].isdigit()):
           return None
       name, region, state, cpu, memory = parts
       return {"name": name, "region": region, "state": state, "cpu": int(cpu), "memory": int(memory)}


   def load_inventory(text: str) -> list[dict]:
       """Parse every line of the inventory text and keep the good records."""
       records = []
       for line in text.splitlines():
           record = parse_line(line)
           if record is not None:
               records.append(record)
       return records


   def summarise(records: list[dict]) -> dict:
       """Counts by state and region, and the servers in each region."""
       by_region = defaultdict(list)
       for r in records:
           by_region[r["region"]].append(r["name"])
       return {
           "by_state": Counter(r["state"] for r in records),
           "by_region": Counter(r["region"] for r in records),
           "names_by_region": dict(by_region),
           "total_cpu": sum(r["cpu"] for r in records),
           "total_memory": sum(r["memory"] for r in records),
       }


   def unmonitored(records: list[dict], monitored: set[str]) -> set[str]:
       """Servers in the inventory that the monitoring list doesn't know about."""
       return {r["name"] for r in records} - monitored


   def top_by_memory(records: list[dict], n: int = 3) -> list[dict]:
       """The n servers with the most memory, largest first."""
       return sorted(records, key=lambda r: r["memory"], reverse=True)[:n]


   if __name__ == "__main__":
       print(summarise(load_inventory(SAMPLE)))
   ```

   What each part does:

   - `parse_line` handles one line and returns a dictionary, or `None` for anything to skip. Each record now has named fields, such as `r["memory"]`, instead of positions in a list.
   - `Counter` counts how often each state and region appears. `defaultdict(list)` creates an empty list the first time a region is seen, so `append` always works.
   - `unmonitored` builds a set of names and subtracts the monitoring set: what's left is in the inventory but not monitored.
   - `sorted` with `key=lambda r: r["memory"]` sorts by memory and returns a new list; `reverse=True` puts the largest first.

## Run the module on its own

2. Run the module by its import name:

   ```bash
   uv run python -m opsctl.inventory
   ```

   You see one long line, the summary dictionary, starting with `{'by_state': Counter({'running': 5, 'stopped': 2}), ...`. The block under `if __name__ == "__main__":` runs because the module was started directly. When another file imports the module, `__name__` is `opsctl.inventory` and the block is skipped.

## Call the functions from the opsctl command

3. Replace the contents of `src/opsctl/__init__.py` with:

   ```python
   from rich.console import Console

   lazy from opsctl.inventory import (
       MONITORED,
       SAMPLE,
       load_inventory,
       summarise,
       top_by_memory,
       unmonitored,
   )

   console = Console()


   def main() -> None:
       records = load_inventory(SAMPLE)
       summary = summarise(records)

       console.print("[bold]Servers by region[/]")
       for region, count in summary["by_region"].most_common():
           names = ", ".join(summary["names_by_region"][region])
           console.print(f"  {region:<9} {count:>2}  {names}")

       console.print("[bold]Servers by state[/]")
       for state, count in summary["by_state"].most_common():
           console.print(f"  {state:<9} {count:>2}")

       console.print("[bold]Not monitored[/]")
       for name in sorted(unmonitored(records, MONITORED)):
           console.print(f"  [yellow]{name}[/]")

       console.print("[bold]Top 3 by memory[/]")
       for r in top_by_memory(records):
           console.print(f"  {r['name']:<9} {r['memory']:>3} GB")
   ```

   `lazy from ... import` is new in Python 3.15: the module is loaded only when one of the names is first used, inside `main`. Here it also keeps `python -m opsctl.inventory` clean, because importing the `opsctl` package no longer loads `opsctl.inventory` early. A plain `from opsctl.inventory import ...` works too, but `python -m` then prints a `RuntimeWarning`.

4. Run the command:

   ```bash
   uv run opsctl
   ```

   You see four headed lists:

   - **Servers by region**: `eu-west 3`, `us-east 3` and `ap-south 1`, each with its server names.
   - **Servers by state**: `running 5` and `stopped 2`.
   - **Not monitored**: `batch-01`, `cache-01` and `old-01`, in yellow.
   - **Top 3 by memory**: `db-01 64 GB`, `api-01 32 GB` and `batch-01 32 GB`.

5. The old root-level script is now replaced by the module, so remove it:

   ```bash
   git rm inventory.py
   ```

## See the import trap

6. Create a file named after a standard library module, and a second file that imports it:

   ```bash
   echo 'print("this is my json.py")' > json.py
   echo 'import json; print(json.dumps({"ok": True}))' > use_json.py
   uv run use_json.py
   ```

   Instead of `{"ok": true}`, you see `this is my json.py` and then `AttributeError: module 'json' has no attribute 'dumps'`. Python 3.15 even adds a hint: `consider renaming '.../json.py' since it has the same name as the standard library module`. Python searches the script's own folder first, so your `json.py` hid the real one.

7. Delete both files:

   ```bash
   rm json.py use_json.py
   ```

## Commit and push

8. Save your work:

   ```bash
   git add src/opsctl
   git commit -m "Move the inventory into the opsctl.inventory module"
   git push
   ```

## Check your work

- `uv run opsctl` prints the counts by region and by state, the three unmonitored servers and the top three by memory.
- `uv run python -m opsctl.inventory` prints the summary dictionary with no warning.
- `src/opsctl/__init__.py` imports its functions from `opsctl.inventory`, and the repository on github.com has no `inventory.py`, `json.py` or `use_json.py` in its root.

## Clean up

You deleted the two test files in step 7. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**); the next lab continues in the same repository.
