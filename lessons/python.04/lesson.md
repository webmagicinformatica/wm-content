# Working with text: string methods, slicing and f-strings

Most of what operations scripts read is text: log lines, command output, file names, hostnames. Take this line from an application log:

```text
2026-12-20T10:15:02Z ERROR api-7 timeout after 30s
```

You want the date, the level, the service and the message, and then a neat summary line for a report. Python's string tools do all of that in a few lines, without any extra library.

## Strings are sequences

A **string** (`str`) is an immutable sequence of characters. **Immutable** means a string never changes; methods return a new string instead.

- **Indexing** picks one character: `s[0]` is the first, `s[-1]` the last.
- **Slicing** picks a range: `s[start:stop]` includes `start` and stops before `stop`. `s[:10]` is the first ten characters, `s[11:19]` characters 11 to 18, `s[::-1]` the string reversed.
- `len(s)` gives the length, and `"ERROR" in s` tests for a substring.

## Everyday methods

| Method | Example | Result |
|---|---|---|
| `strip()` | `"  web-01\n".strip()` | `"web-01"` |
| `lower()` / `upper()` | `"Error".lower()` | `"error"` |
| `startswith()` / `endswith()` | `"app.log".endswith(".log")` | `True` |
| `replace()` | `"eu-west".replace("-", "_")` | `"eu_west"` |
| `find()` | `"api-7".find("-")` | `3` (or `-1` if missing) |
| `split()` | `"a b  c".split()` | `["a", "b", "c"]` |
| `split(sep)` | `"k=v".split("=", 1)` | `["k", "v"]` |
| `splitlines()` | `"a\nb".splitlines()` | `["a", "b"]` |
| `join()` | `", ".join(["a", "b"])` | `"a, b"` |

`split()` with no argument splits on any run of whitespace and ignores leading and trailing spaces, which makes it ideal for log lines and command output. `split("=", 1)` splits at most once, so a value that itself contains `=` stays intact.

## f-strings for output

An **f-string** is a string with an `f` prefix whose `{}` parts are evaluated:

```python
name, pct, total = "web-01", 0.913, 1234567
print(f"{name:<8}|{pct:.1%}|{total:,}")   # web-01  |91.3%|1,234,567
print(f"{name!r}")                         # 'web-01'
print(f"{pct=}")                            # pct=0.913
```

- After the colon comes a **format specifier**: `<8` pads to 8 characters aligned left (`>8` aligns right), `.1%` shows a percentage with one decimal, `,` adds thousands separators, `.2f` shows two decimals.
- `!r` shows the value's representation, with quotes, which makes stray spaces visible.
- `{pct=}` prints the expression and its value: a quick debugging aid.

## Multi-line, raw and byte strings

- Triple quotes (`"""..."""`) hold text over several lines, such as a help message or a template.
- **Raw strings** (`r"\d+"`) keep backslashes as they are; use them for regular expressions and Windows paths.
- Data from networks and files opened in binary mode arrives as **bytes** (`b"..."`). Turn bytes into text with `.decode("utf-8")` and text into bytes with `.encode("utf-8")`. UTF-8 is Python's default encoding, and from Python 3.15 it is the default everywhere, whatever the system locale.

## t-strings

Python 3.14 added **template strings**, written `t"..."`. They look like f-strings, but instead of producing finished text they produce a `Template` object that keeps the literal parts and the values apart. A library can then escape the values safely, for example for SQL or HTML. You will meet them in libraries rather than write many yourself.

## A worked example

```python
line = "2026-12-20T10:15:02Z ERROR api-7 timeout after 30s"

timestamp, level, service, *words = line.split()
message = " ".join(words)

date, time = timestamp[:10], timestamp[11:19]
print(f"{date} {time} {level:<5} {service:>6}  {message}")
```

`split()` gives a list of words. The assignment takes the first three into named variables and collects the rest into `words` with the `*`. `join` puts the message back together, slicing takes the date and the time out of the timestamp, and the f-string lines up the columns.

## Try it

1. In the REPL, assign the log line above to `line`.
2. Print `line[:10]`, `line[-3:]` and `line.split()[1]`.
3. Run the worked example and change `<5` to `>10` to see the alignment move.
4. Try `"  web-01 ".strip()` and `f"{'  web-01 '!r}"` to see stray spaces.
5. Try `"key=a=b".split("=", 1)`.
6. Leave the REPL; nothing to clean up.

## Common mistakes

- Expecting a method to change the string in place. `s.strip()` returns a new string; assign it: `s = s.strip()`.
- Using `split(" ")` on text with repeated spaces and getting empty items. Use `split()`.
- Forgetting that the slice stop is exclusive.
- Building long strings with `+` in a loop. Collect parts in a list and `join` them.
- Treating bytes as text. Decode first.

## Key terms

- **String**: an immutable sequence of characters (`str`).
- **Slice**: a range of a sequence, `s[start:stop:step]`.
- **f-string**: a string literal with `{}` expressions and format specifiers.
- **Raw string**: a string where backslashes are not escapes, `r"..."`.
- **Bytes**: raw binary data; decode it to get text.
