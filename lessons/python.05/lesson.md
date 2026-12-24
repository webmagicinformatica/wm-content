# Making decisions and repeating work: if, for, while and match

You have a list of servers. For each one you want to skip the stopped ones, report the running ones, and raise an alarm if any database is down. Then you want to wait for a service to come up, checking every few seconds but never forever. Decisions and loops are how a script does the same careful work on every item, every time.

## Indentation is the syntax

Python groups statements into **blocks** by indentation. A line ending with a colon starts a block, and the indented lines below it belong to that block. Use four spaces. Mixing tabs and spaces, or indenting inconsistently, raises an `IndentationError`.

## Conditions

Comparisons produce `True` or `False`: `==`, `!=`, `<`, `<=`, `>`, `>=`, and `in` for membership. Combine them with `and`, `or` and `not`. Use `is` only for `None`: `if owner is None:`.

```python
if usage >= 95:
    level = "critical"
elif usage >= 80:
    level = "warning"
else:
    level = "ok"
```

Python checks the conditions from the top and runs the first block whose condition is true; `else` catches everything else. Any value can be a condition: empty strings, empty lists, `0` and `None` count as false, so `if errors:` means "if the list is not empty".

A **conditional expression** fits a simple choice on one line: `label = "up" if healthy else "down"`.

## for loops

A `for` loop takes each item from an **iterable** (a list, a string, a file, the items of a dictionary) in turn:

```python
servers = [("web-01", "running", 4), ("web-02", "stopped", 2), ("db-01", "running", 8)]

for i, (name, state, cpu) in enumerate(servers, start=1):
    if state != "running":
        print(f"{i}. {name}: {state}, skipped")
        continue
    print(f"{i}. {name}: {cpu} CPUs")
```

- `range(5)` gives 0 to 4; `range(1, 6)` gives 1 to 5.
- `enumerate()` adds a counter, so you never manage an index by hand.
- `zip(a, b)` walks two lists side by side, pairing their items.
- `continue` skips to the next item; `break` leaves the loop.

## while loops

A `while` loop repeats as long as a condition is true. Use it when you don't know in advance how many rounds you need, such as polling until a service is ready. Always give it a way out:

```python
import time

for attempt in range(1, 6):          # at most 5 tries, about 10 seconds in all
    if service_is_ready():
        break
    time.sleep(2)
else:
    raise SystemExit("service did not start")
```

A loop's `else` block runs only when the loop finished **without** `break`, which is exactly "we tried every time and never succeeded". The same works with `while attempts < 5:`. An unbounded `while True:` must contain a `break` that is guaranteed to happen.

## match statements

A `match` statement (structural pattern matching, since Python 3.10) compares a value against **patterns** and runs the first case that fits:

```python
def handle(event):
    match event:
        case {"type": "deploy", "service": svc}:
            return f"deploying {svc}"
        case {"type": "alert", "level": "critical" | "high"}:
            return "page the on-call engineer"
        case _:
            return "ignore"
```

- A literal case matches a fixed value, such as `case "start":`.
- `|` means "or" inside a pattern.
- A name in a pattern, such as `svc`, **captures** the matching value.
- A dictionary pattern matches when those keys exist with matching values; extra keys are allowed.
- `case _:` matches anything: the default.

Use `if`/`elif` for ranges and simple tests, and `match` when you are choosing by the **shape** or exact value of data, such as commands or events.

## Try it

1. Save the `servers` loop above as `loop.py` and run it with `python3 loop.py`.
2. Add a line before the loop that prints how many servers are running, using a loop and a counter.
3. Change the `if` so a stopped server whose name starts with `db` prints `ALERT` instead of `skipped`.
4. Add the `handle` function and call it with three different event dictionaries.
5. Clean up: delete `loop.py`.

## Common mistakes

- A `while` loop whose condition never changes, so it never ends. Count attempts or use `for ... in range`.
- Changing a list while looping over it. Loop over a copy, or build a new list.
- Writing `if x == True:`; write `if x:`.
- Forgetting `case _:` and silently doing nothing for unexpected input.
- Inconsistent indentation after copying code between editors.

## Key terms

- **Block**: indented lines that belong to the statement above them.
- **Iterable**: anything a `for` loop can walk through.
- **`enumerate` / `zip`**: built-ins that add a counter or pair two iterables.
- **`break` / `continue`**: leave the loop / skip to the next round.
- **Pattern matching**: `match` and `case` choosing by the shape of a value.
