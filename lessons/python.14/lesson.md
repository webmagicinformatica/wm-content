# Exceptions: handling errors and failing clearly

A scheduled job fails at 3 a.m. One version of the script prints a forty-line traceback about a dictionary key; the on-call engineer has to read the code to understand it. Another version prints `error: settings.json not found` and exits with code 2, and the pipeline marks the step as failed. Both scripts had the same bug. Only one of them failed **clearly**. Exceptions are how Python reports problems, and handling them well is most of what makes a script trustworthy.

## What an exception is

When something goes wrong, Python **raises** an exception: an object describing the problem, such as `FileNotFoundError`, `KeyError`, `ValueError` or `TimeoutError`. If nothing **handles** it, the exception travels up through every function that called the failing code, and the program stops with a traceback and exit code 1.

Exceptions form a family tree. `FileNotFoundError` is a kind of `OSError`, and almost everything is a kind of `Exception`. Catching a parent catches all of its children.

## try, except, else, finally

```python
try:
    text = path.read_text(encoding="utf-8")
except FileNotFoundError:
    text = "{}"                     # a missing file is fine: use defaults
else:
    print("read", path)             # runs only if nothing was raised
finally:
    print("done")                   # runs whatever happened
```

- **`try`**: the code that might fail. Keep it short, so you know which line you are protecting.
- **`except SomeError`**: what to do for that error. Catch **specific** exceptions you know how to handle.
- **`else`**: code that should run only when the `try` block succeeded.
- **`finally`**: clean-up that must always run, such as removing a temporary file. A `with` block often does this job for you.

Never write a bare `except:`: it swallows everything, including typos in your own code and the user pressing Ctrl+C. `except Exception: pass` is nearly as bad, because it hides every bug in your own code. Either way, the script carries on in a broken state with no trace of why.

## Raising your own exceptions

Raise an exception when your code finds a problem it can't fix:

```python
if threshold > 100:
    raise ValueError(f"threshold must be 0-100, got {threshold}")
```

For a tool of your own, define a small exception class so callers can catch your errors separately from Python's:

```python
class ConfigError(Exception):
    """The tool's settings are missing or invalid."""
```

When you turn one error into another, use **`raise ... from err`**. The traceback then shows both, the original cause and your clearer message:

```python
try:
    text = path.read_text(encoding="utf-8")
except FileNotFoundError as err:
    raise ConfigError(f"{path} not found") from err
```

## Many failures at once

When a script runs several checks or calls in parallel, more than one can fail. Python 3.11 added **exception groups** and the `except*` syntax to handle each kind within a group. You will meet them mainly when using `asyncio` task groups; for everyday scripts, plain `try`/`except` is enough.

## Exit codes

Every program ends with an **exit code**: `0` means success, anything else means failure. Shells, cron, CI pipelines and other scripts read it to decide what happens next.

- An uncaught exception exits with code 1.
- `sys.exit(0)` or reaching the end of the script exits with 0.
- `sys.exit(2)` (or `raise SystemExit(2)`) exits with 2. A common convention: 1 for a general failure, 2 for wrong usage or bad input.
- `raise SystemExit("message")` prints the message to standard error and exits with code 1.

## Where to handle errors

A simple rule keeps scripts clean: **low-level code raises; the top level decides what the user sees.**

```python
def main() -> int:
    try:
        settings = load_settings(Path("settings.json"))
    except ConfigError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    print(f"loaded {len(settings)} settings")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

Expected problems, such as a missing file or a bad setting, become one clear line on **standard error** and a non-zero exit code. Unexpected ones, real bugs, are left uncaught so the full traceback shows where to look.

## Try it

1. Save the `ConfigError`, a `load_settings` function that reads JSON and the `main` above as `ex.py`.
2. Run it with no `settings.json` and check `echo $?` (on Windows PowerShell, `$LASTEXITCODE`). You should see 2.
3. Create `settings.json` containing `{"a": 1,}` (an invalid trailing comma), convert the `JSONDecodeError` into a `ConfigError`, and run again.
4. Fix the file to `{"a": 1}` and confirm the exit code is 0.
5. Clean up: delete `ex.py` and `settings.json`.

## Common mistakes

- A bare `except:` that hides every bug.
- A huge `try` block around fifty lines, so you can't tell what failed.
- Printing an error and carrying on, then failing later with a stranger error.
- Exiting with 0 after a failure, so the pipeline reports success.
- Losing the original cause by raising a new exception without `from err`.

## Key terms

- **Exception**: an object describing an error, raised and handled.
- **Traceback**: the report of an unhandled exception.
- **`raise ... from`**: raise a new exception and keep the original as its cause.
- **Exit code**: the number a program returns; 0 is success.
- **Standard error (stderr)**: the output stream for error messages.
