# Values, variables and types: numbers, strings, booleans and None

A monitoring script reads a disk threshold of `80` from a config file and compares it with the current usage, `91`. The threshold arrived as the text `"80"`, not the number 80, so Python refuses to compare it with a number: the script stops with a TypeError and the alert never fires. Knowing what type a value has, and converting it on purpose, prevents a whole class of bugs.

## Variables are names for objects

Everything in Python is an **object**: a number, a piece of text, a list. A **variable** is a name that points at an object.

```python
region = "eu-west"
port = 8080
```

- Assignment (`=`) binds a name to an object. It never copies the object.
- Names are case-sensitive (`Port` and `port` are different) and, by convention, written in `snake_case`.
- Values that should never change are written in `UPPER_CASE` by convention, such as `MAX_RETRIES = 3`. Python does not enforce it.

## The basic types

| Type | Example | Notes |
|---|---|---|
| `int` | `8080`, `-3`, `1_000_000` | Whole numbers of any size |
| `float` | `0.75`, `2.5e3` | Decimal numbers stored in binary |
| `str` | `"web-01"`, `'eu-west'` | Text; single or double quotes |
| `bool` | `True`, `False` | The result of comparisons |
| `NoneType` | `None` | "No value here" |

Arithmetic works as you expect, with three operators worth knowing: `//` divides and rounds down (`7 // 2` is `3`), `%` gives the remainder (`7 % 2` is `1`) and `**` raises to a power (`2 ** 10` is `1024`). Dividing with `/` always gives a float: `10 / 2` is `5.0`.

Floats are stored in binary, so some decimals can't be represented exactly: `0.1 + 0.2` prints `0.30000000000000004`. For money, use the `decimal` module or whole numbers of the smallest unit; for comparisons of measurements, round or use `math.isclose`.

## Dynamic typing

In Python the **object** has a type; the **name** does not. The same name can point at a number now and text later. Check a type with `type(x)` or, better in real code, `isinstance(x, int)`.

## Converting between types

Data from files, command-line arguments, environment variables and `input()` always arrives as **text**. Convert it before you use it:

```python
threshold = int("80")        # 80
ratio = float("0.75")        # 0.75
label = str(8080)            # "8080"
```

A bad conversion raises an error rather than guessing: `int("eighty")` raises `ValueError: invalid literal for int() with base 10: 'eighty'`.

`bool()` follows simple rules: `0`, `0.0`, the empty string `""`, empty collections and `None` are **falsy**; almost everything else is **truthy**. Careful: `bool("False")` is `True`, because the string is not empty. Compare text explicitly instead: `value.lower() in ("1", "true", "yes")`.

## None

`None` means "no value". Functions that return nothing return `None`, and settings that were never set are often `None`. Test for it with `is`: `if limit is None:`.

## Type hints

You can annotate variables and functions with the types you expect:

```python
port: int = 8080
owner: str | None = None
```

**Type hints** document intent and let tools such as mypy and your editor catch mistakes before the code runs. Python itself does not enforce them: `port: int = "eighty"` runs without complaint. Treat hints as checked documentation.

## A worked example

```python
raw_threshold = "80"          # from a config file: text
usage = 91                    # from a measurement: a number

threshold = int(raw_threshold)
if usage > threshold:
    print(f"Disk at {usage}%, above {threshold}%")
```

Without the `int()` call, `usage > raw_threshold` raises `TypeError: '>' not supported between instances of 'int' and 'str'`.

## Try it

1. Start the Python REPL.
2. Type `0.1 + 0.2`, then `round(0.1 + 0.2, 2)`.
3. Type `7 // 2`, `7 % 2`, `2 ** 10` and `10 / 2`.
4. Type `int("42") + 1`, then `int("forty")` and read the last line of the error.
5. Type `bool("")`, `bool("False")` and `bool(0)`, and explain each result.
6. Assign `x = 5`, then `x = "five"`, and check `type(x)` after each.
7. Leave the REPL with `exit`.

## Common mistakes

- Comparing text from a config or environment variable with a number without converting it first.
- Expecting `bool("False")` to be `False`.
- Testing floats with `==` after arithmetic; use `round` or `math.isclose`.
- Writing `if x == None` instead of `if x is None`.
- Believing type hints are checked when the program runs.

## Key terms

- **Object**: a value in memory with a type.
- **Variable**: a name bound to an object.
- **Truthy and falsy**: whether a value counts as true or false in a condition.
- **`None`**: the object that means "no value".
- **Type hint**: an annotation of the expected type, checked by tools, not at run time.
