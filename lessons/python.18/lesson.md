# Command-line tools with argparse: arguments, options and subcommands

You wrote a script that checks a service, and it works. Then a colleague asks how to check a different service, or get the result as JSON, or see what the script can do at all. Editing a variable at the top of the file each time does not scale. A **command-line interface** (CLI) lets people pass that information when they run the script, and Python's standard library already has the tool for it: **argparse**.

## From sys.argv to a parser

Every word you type after the script name lands in `sys.argv`, a plain list of strings:

```text
$ python svc.py status web --output json
sys.argv == ['svc.py', 'status', 'web', '--output', 'json']
```

You could read that list yourself, but you would soon be writing your own checks for missing values, wrong types and help text. **argparse** does that work for you. Think of it as a receptionist: it checks that every visitor has the right paperwork before they reach your office, so your code only ever sees valid input.

## Arguments, options and flags

You describe the interface once, then call `parse_args()`:

| Kind | Example | How you declare it |
|---|---|---|
| Positional argument | `svc status web` | `add_argument("name")` |
| Option with a value | `--retries 5` | `add_argument("--retries", type=int, default=3)` |
| Option with fixed choices | `--output json` | `add_argument("--output", choices=["table", "json"], default="table")` |
| Flag (on or off) | `--verbose` | `add_argument("-v", "--verbose", action="store_true")` |

- **Positional arguments** are required and identified by their position.
- **Options** start with `-` or `--`, are optional and can have a **default**.
- `type=int` converts the text to a number, and rejects `--retries x` with a clear error.
- `choices` limits a value to a fixed list.
- `action="store_true"` makes a **flag**: `False` unless the option is present.

The result is a namespace object: `args.name`, `args.retries`, `args.output`, `args.verbose`. Dashes in option names become underscores (`--dry-run` becomes `args.dry_run`).

## Help and usage errors for free

argparse writes `--help` (and `-h`) from your declarations, including the `help=` text of each argument. When input is wrong, it prints a short usage line and an error to standard error and exits with **code 2**, the usual exit code for "you called me wrongly".

Python 3.15 turns on `suggest_on_error` by default, so a mistyped subcommand or choice gets a hint:

```text
$ python svc.py stauts web
svc: error: argument command: invalid choice: 'stauts', maybe you meant 'status'? (choose from 'status', 'count')
```

## Subcommands

Tools such as `git commit` and `kubectl get` group related actions under one command. In argparse you call `add_subparsers()` once, then `add_parser()` for each subcommand, each with its own arguments. `dest="command"` records which one was chosen, and `required=True` makes choosing one mandatory.

## Worked example

```python
import argparse
import json
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="svc", description="Check and report on services.")
    parser.add_argument("-v", "--verbose", action="store_true", help="print more detail")
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="show the status of one service")
    status.add_argument("name", help="service name")
    status.add_argument("--retries", type=int, default=3)
    status.add_argument("--output", choices=["table", "json"], default="table")

    count = sub.add_parser("count", help="count lines from a file or stdin")
    count.add_argument("file", nargs="?", default="-", help="a file, or - for stdin")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "status":
        result = {"name": args.name, "state": "running", "retries": args.retries}
        if args.output == "json":
            print(json.dumps(result))
        else:
            print(f"{result['name']:<10} {result['state']}")
        return 0
    if args.file == "-":
        n = sum(1 for _ in sys.stdin)
    else:
        with open(args.file, encoding="utf-8") as f:
            n = sum(1 for _ in f)
    print(n)
    return 0 if n else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

`main()` returns an exit code instead of calling `sys.exit` all over the place, and `raise SystemExit(main())` hands that code to the shell. Because `main` accepts an optional `argv` list, a test can call `main(["status", "web"])` directly.

## Working in pipes

Good command-line tools read from **standard input** and write to **standard output**, so they combine with other tools:

- By convention, a file name of `-` means "read standard input". The example takes the name as a plain string and opens the file itself after parsing (`argparse.FileType` is deprecated in Python 3.15), so `cat app.log | python svc.py count` and `python svc.py count app.log` both work.
- Print results to standard output and messages and errors to standard error, so `python svc.py status web --output json | jq .state` stays clean.

## Conventions worth following

- **Quiet by default**: print the result, not a running commentary. Add `--verbose` for detail.
- **`--output json`** for machines, a readable table for people.
- **Exit code 0** on success, **non-zero** on failure, so scripts and CI can react.
- Clear `help=` text on every argument; the help screen is your first documentation.

## Try it

1. Save the worked example as `svc.py`.
2. Run `python svc.py --help`, then `python svc.py status --help`.
3. Run `python svc.py status web --output json` and then `echo $?` to see the exit code.
4. Mistype the subcommand (`stauts`) and the choice (`--output jsno`) and read the suggestions and the exit code 2.
5. Pipe a file in: `cat svc.py | python svc.py count`.
6. Clean up: delete `svc.py`.

## Common mistakes

- Parsing `sys.argv` by hand and forgetting the missing-value and wrong-type cases.
- Forgetting `type=int`, then comparing the string `"5"` with a number.
- Printing progress messages to standard output, which breaks anything piped after your tool.
- Exiting with 0 after a failure, so a CI job reports success.
- Calling `sys.exit` deep inside helper functions instead of returning a code from `main()`.

## Key terms

- **CLI**: a command-line interface, the words and options a program accepts in a terminal.
- **Positional argument**: a required value identified by its position.
- **Option**: a named, usually optional value such as `--retries 5`.
- **Flag**: an option with no value that turns something on, such as `--verbose`.
- **Subcommand**: an action under the main command, such as `status` in `svc status`.
- **Exit code**: the number a program returns to the shell; 0 means success.
