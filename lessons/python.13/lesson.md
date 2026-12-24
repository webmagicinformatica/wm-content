# CSV and regular expressions for logs and reports

The incident review is in an hour, and someone asks: which services logged the most errors last night? The answer is buried in a few thousand log lines, and the people asking want a spreadsheet, not a terminal. Two standard library modules get you there: **`re`** pulls fields out of each line, and **`csv`** writes a report that opens in any spreadsheet.

## Regular expressions in one page

A **regular expression** (regex) is a pattern that describes text. The building blocks you will use most:

| Pattern | Matches |
|---|---|
| `\d` / `\d+` | one digit / one or more digits |
| `\w+` | a word: letters, digits, underscore |
| `\S+` | anything up to the next space |
| `.*` | anything, as much as possible |
| `[\w-]+` | letters, digits, underscores and hyphens |
| `ERROR\|WARN` | either word |
| `^` and `$` | the start and end of the text |
| `\b` | a word boundary |

Write patterns as **raw strings** (`r"..."`) so Python leaves the backslashes alone for the regex engine.

## The functions

- `re.search(pattern, text)` finds the first match anywhere and returns a **match object**, or `None`.
- `re.match(pattern, text)` only matches at the **start** of the text. Because that surprises people, Python 3.15 added `re.prefixmatch` as a clearer name for the same thing.
- `re.findall(pattern, text)` returns every match as a list: `re.findall(r"\b\d+s\b", "timeout after 30s and 5s")` gives `['30s', '5s']`.
- `re.finditer` returns match objects one at a time, for large texts.
- `re.compile(pattern)` builds the pattern once; call `.match()` or `.search()` on the result inside loops.

## Named groups

Brackets in a pattern capture part of the match as a **group**. Give groups names with `(?P<name>...)`, and the code that uses them reads like plain English:

```python
import re

LINE = re.compile(r"^(?P<ts>\S+) (?P<level>ERROR|WARN|INFO) (?P<service>[\w-]+) (?P<msg>.*)$")

m = LINE.match("2026-12-20T10:15:02Z ERROR api-7 timeout after 30s")
m["level"]        # 'ERROR', the same as m.group("level")
m["service"]      # 'api-7'
m.groupdict()     # {'ts': '...', 'level': 'ERROR', 'service': 'api-7', 'msg': 'timeout after 30s'}
```

## Keep patterns honest

- **Anchor** them with `^` and `$` when a whole line must match, so a partial match doesn't sneak through.
- **Test** them on real lines, including odd ones, before trusting a report.
- **Prefer `split()`** when the format is fixed and simple: it is faster to read and easier to fix. Use a regex when the format varies or you need to validate it.
- **Count what doesn't match** instead of skipping it silently, so a change in the log format shows up in your report.

## Dates in logs

ISO 8601 timestamps parse directly: `datetime.fromisoformat("2026-12-20T10:15:02Z")` gives a timezone-aware datetime in UTC. Keep times in UTC inside scripts and convert only for display; comparing a naive time with an aware one raises a `TypeError`.

## CSV with the csv module

CSV looks simple until a field contains a comma or a quote. The `csv` module handles the quoting rules for you:

```python
import csv

with open("errors.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["service", "errors"])
    writer.writeheader()
    for service, n in errors.most_common():
        writer.writerow({"service": service, "errors": n})

with open("errors.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["service"], int(row["errors"]))
```

- `DictWriter` writes dictionaries as rows, with a header line from `fieldnames`.
- `DictReader` reads each row as a dictionary keyed by the header.
- Open CSV files with **`newline=""`**, as the `csv` documentation says, or you can get blank lines between rows on Windows.
- Everything read from a CSV is **text**: convert numbers with `int()` or `float()`.

## A worked example

```python
from collections import Counter

errors, unparsed = Counter(), 0
with open("app.log", encoding="utf-8") as f:
    for line in f:
        m = LINE.match(line.rstrip("\n"))
        if not m:
            unparsed += 1
            continue
        if m["level"] == "ERROR":
            errors[m["service"]] += 1
```

Then write `errors` with the `DictWriter` code above, and print `unparsed` so a format change never goes unnoticed.

## Try it

1. Create `app.log` with five lines in the format above, including one malformed line.
2. Run the worked example and print `errors` and `unparsed`.
3. Write `errors.csv` and open it in a spreadsheet or with `cat`.
4. Try `re.findall(r"\b\d+s\b", ...)` on a line to pull out every duration.
5. Clean up: delete `app.log` and `errors.csv`.

## Common mistakes

- Forgetting the `r` prefix, so `\b` becomes a backspace character.
- Using `re.match` and expecting it to search the whole line.
- Unanchored patterns that match half a line.
- Writing CSV by joining strings with commas.
- Opening CSV files without `newline=""`.

## Key terms

- **Regular expression**: a pattern that describes text.
- **Match object**: the result of a successful match, holding its groups.
- **Named group**: `(?P<name>...)`, a captured part you read by name.
- **Anchor**: `^` or `$`, tying a pattern to the start or end.
- **`DictReader` / `DictWriter`**: read and write CSV rows as dictionaries.
