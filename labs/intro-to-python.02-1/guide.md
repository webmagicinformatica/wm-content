# Lab: Parse a server inventory with strings and loops

**Goal:** write `inventory.py`, a script that reads a small server inventory, skips comments and blank lines, turns each line into fields and numbers, and prints an aligned table, counts by state and totals. A `match` statement chooses what to print from a command you type, and a deliberately bad line shows you how a `ValueError` happens and how to avoid it.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 25 minutes. It uses your free Codespaces allowance only; no cloud account is needed.

## Before you start

- You finished the first lab: `py-lab` has the `opsctl` uv project and `uv run opsctl` works.
- Open the Codespace: on github.com, open `py-lab`, select **Code > Codespaces** and select your existing Codespace. Open a terminal with **Terminal > New Terminal** if none is open, and check that `pwd` prints `/workspaces/py-lab`.

## Create the inventory data

1. Create a `data` folder and the inventory file. Copy the whole block into the terminal:

   ```bash
   mkdir -p data
   cat > data/inventory.txt <<'EOF'
   # name region state cpu memory_gb
   web-01 eu-west running 4 16
   web-02 eu-west running 4 16
   api-01 us-east running 8 32

   db-01 us-east running 16 64
   batch-01 eu-west stopped 8 32
   cache-01 ap-south running 2 8
   old-01 us-east stopped 2 4
   EOF
   cat data/inventory.txt
   ```

   The file has a comment line, seven servers and one blank line. Each server line holds a name, a region, a state, a number of vCPUs and the memory in GB. A later lab reads this file from disk; today the script keeps a copy of the same text in a string.

## Write the parser

2. In the editor, create `inventory.py` in the repository root (not inside `src`) with this content:

   ```python
   INVENTORY = """
   # name region state cpu memory_gb
   web-01 eu-west running 4 16
   web-02 eu-west running 4 16
   api-01 us-east running 8 32

   db-01 us-east running 16 64
   batch-01 eu-west stopped 8 32
   cache-01 ap-south running 2 8
   old-01 us-east stopped 2 4
   """

   servers = []
   for line in INVENTORY.splitlines():
       line = line.strip()
       if not line or line.startswith("#"):
           continue
       name, region, state, cpu, memory = line.split()
       servers.append([name, region, state, int(cpu), int(memory)])

   print(f"Parsed {len(servers)} servers")
   ```

   - `splitlines()` turns the text into a list of lines, and `strip()` removes spaces and the line ending.
   - `not line` is true for an empty string, so the `if` skips blank lines and comments.
   - `split()` with no argument splits on any run of spaces and unpacks into five names.
   - `int()` turns the text `"16"` into the number `16`.

3. Run it:

   ```bash
   uv run inventory.py
   ```

   You see `Parsed 7 servers`. `uv run` runs the script with the project's Python 3.15 and its packages.

## See a ValueError, then avoid it

4. Add a bad line to the `INVENTORY` text, just before the closing `"""`:

   ```text
   web-03 eu-west running four 16
   ```

5. Run `uv run inventory.py` again. Python stops with a traceback whose last line is:

   ```text
   ValueError: invalid literal for int() with base 10: 'four'
   ```

   `int()` can only convert text that is a whole number.

6. Replace the `servers.append(...)` line with a check that skips bad lines with a clear message:

   ```python
       if not (cpu.isdigit() and memory.isdigit()):
           print(f"skipping bad line: {line}")
           continue
       servers.append([name, region, state, int(cpu), int(memory)])
   ```

   Keep the indentation: these lines are inside the `for` loop. Run the script again. You see `skipping bad line: web-03 eu-west running four 16` and `Parsed 7 servers`.

## Count and total

7. Delete the `print(f"Parsed ...")` line and add this block at the end of the file:

   ```python
   counts = {}
   total_cpu = 0
   total_memory = 0
   for name, region, state, cpu, memory in servers:
       counts[state] = counts.get(state, 0) + 1
       total_cpu += cpu
       total_memory += memory
   ```

   `counts.get(state, 0)` returns 0 the first time a state appears, so the dictionary builds up counts such as `{"running": 5, "stopped": 2}`.

## Choose the view with match

8. Add the command handling at the end of the file:

   ```python
   command = input("Command (list, stopped, total): ").strip().lower()

   match command:
       case "list":
           print(f"{'NAME':<10} {'REGION':<9} {'STATE':<8} {'CPU':>4} {'MEM GB':>7}")
           for name, region, state, cpu, memory in servers:
               print(f"{name:<10} {region:<9} {state:<8} {cpu:>4} {memory:>7}")
       case "stopped":
           for name, region, state, cpu, memory in servers:
               if state == "stopped":
                   print(f"{name} in {region} is stopped")
       case "total":
           for state, count in counts.items():
               print(f"{state:<8} {count:>3} servers")
           print(f"Total: {len(servers)} servers, {total_cpu} vCPUs, {total_memory} GB of memory")
       case _:
           print(f"Unknown command: {command!r}. Try list, stopped or total.")
   ```

   - In the f-strings, `<10` pads a value to 10 characters, aligned left, and `>4` aligns it right in 4, so the columns line up.
   - `case _` matches anything the earlier cases didn't.

9. Run the script four times, typing a different command each time:

   ```bash
   uv run inventory.py
   ```

   - `list` prints a table with a header row and seven aligned rows.
   - `stopped` prints `batch-01 in eu-west is stopped` and `old-01 in us-east is stopped`.
   - `total` prints `running 5 servers`, `stopped 2 servers` and `Total: 7 servers, 44 vCPUs, 172 GB of memory`.
   - `restart` prints `Unknown command: 'restart'. Try list, stopped or total.`

   Each run also prints the `skipping bad line` message first, because the bad line is still in the data. That's expected.

## Commit and push

10. Save your work to GitHub:

    ```bash
    git add data/inventory.txt inventory.py
    git commit -m "Parse the server inventory"
    git push
    ```

## Check your work

- `uv run inventory.py` with `list` prints an aligned table of seven servers.
- `total` prints the counts by state and the totals of 44 vCPUs and 172 GB.
- `stopped` and an unknown command each print the right view, and the bad line is skipped with a message rather than a traceback.
- Your `py-lab` repository on github.com shows `inventory.py` and `data/inventory.txt`.

## Clean up

Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**). Stopping keeps your files; the next lab continues in the same repository.
