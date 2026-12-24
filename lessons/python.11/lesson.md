# JSON in Python: load, dump and handle bad data

Nearly every API you call answers in JSON, cloud command-line tools print JSON with one flag, and many tools keep their settings in JSON files. Your script needs to turn that text into data it can work with, and turn its own results back into JSON for the next tool in the chain. Python's built-in `json` module does both, and it tells you exactly where a broken document went wrong.

## How JSON maps to Python

| JSON | Python |
|---|---|
| object `{...}` | `dict` |
| array `[...]` | `list` |
| string `"text"` | `str` |
| number `42`, `0.5` | `int`, `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Turning JSON text into Python objects is called **parsing** or **deserialising**; turning Python objects into JSON text is **serialising**.

## The four functions

The `s` at the end stands for **string**:

| Function | From | To |
|---|---|---|
| `json.loads(text)` | a JSON string | Python objects |
| `json.dumps(obj)` | Python objects | a JSON string |
| `json.load(f)` | an open file | Python objects |
| `json.dump(obj, f)` | Python objects | an open file |

```python
import json
from pathlib import Path

doc = '{"name": "web-01", "ports": [80, 443], "public": true, "backup": null}'
vm = json.loads(doc)
vm["ports"][1]        # 443
vm["public"]          # True
vm["backup"]          # None

report = {"errors": 3, "services": ["api", "worker"]}
Path("report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
```

`indent=2` makes the output readable for people and keeps diffs in Git small; `sort_keys=True` gives the same order every time. Leave both out for compact output sent to another program.

## Invalid JSON

JSON is strict: double quotes only, no trailing commas, no comments, `true` in lower case. A bad document raises `json.JSONDecodeError`, which carries the problem and its position:

```python
try:
    json.loads('{"name": "web-01",}')
except json.JSONDecodeError as err:
    print(f"bad JSON at line {err.lineno}, column {err.colno}: {err.msg}")
# bad JSON at line 1, column 18: Illegal trailing comma before end of object
```

Catch it where the JSON enters your program, such as reading a config file, and turn it into one clear message that names the file.

## What JSON can't hold

JSON has no type for dates, sets, bytes or your own objects. `json.dumps` raises `TypeError: Object of type datetime is not JSON serializable`. Convert those values first:

- a `datetime` to an ISO 8601 string with `.isoformat()`;
- a `set` to a sorted list with `sorted(s)`;
- your own records to dictionaries.

`json.dumps(obj, default=str)` is a quick catch-all that turns anything unknown into its string form, which is fine for logs but too loose for data another program must read back.

## Reading API-shaped data

API responses are usually nested: a dictionary with a list of items, each item a dictionary. Walk them as you would any nested data, and use `get` for fields that may be missing:

```python
for item in response.get("items", []):
    owner = item.get("tags", {}).get("owner", "unknown")
```

## JSON Lines

Logs and large exports often use **JSON Lines** (`.jsonl`): one complete JSON object per line. Read them line by line, so the file never has to fit in memory:

```python
with open("events.jsonl", encoding="utf-8") as f:
    for line in f:
        event = json.loads(line)
```

Write them with `f.write(json.dumps(event) + "\n")`.

## A quick check from the shell

`python -m json.tool file.json` pretty-prints a file, or reports the first error with its line and column. It's handy for checking a config before a deploy.

## Try it

1. In the REPL, parse the `doc` string above and print `vm["ports"]` and `vm["backup"]`.
2. Add a trailing comma to the string and catch the `JSONDecodeError`; print its line and column.
3. Try `json.dumps({"when": datetime.now()})` and read the error; then fix it with `.isoformat()`.
4. Save a report with `indent=2` and check it with `python -m json.tool report.json`.
5. Clean up: delete `report.json`.

## Common mistakes

- Mixing up `load` and `loads`: `loads` takes a string, `load` takes a file. It is the most common JSON mistake of all.
- Writing JSON by joining strings yourself instead of calling `json.dumps`.
- Using `default=str` for data that another program must parse back.
- Reading a whole JSON Lines file with one `json.load` call.
- Letting a `JSONDecodeError` from a config file crash with a long traceback and no file name.

## Key terms

- **Serialise / parse**: turn objects into text / text into objects.
- **`json.loads` / `json.dumps`**: parse from / serialise to a string.
- **`JSONDecodeError`**: the error for invalid JSON, with line and column.
- **JSON Lines**: one JSON object per line.
- **ISO 8601**: the standard text format for dates and times, such as `2026-12-20T10:15:02+00:00`.
