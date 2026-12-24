# Typer, entry points and installing your tool

Your script has grown into a real tool. You run it every day with `python path/to/cli.py status web`, and colleagues keep asking where the file lives and which environment to run it in. What you want is a command, `svc status web`, that works from any folder, with a tidy help screen. Two things get you there: a library that builds the interface from your code, and an **entry point** that turns a function into a command.

## Typer: the parser from your type hints

**Typer** is a third-party library for command-line tools. Instead of declaring every argument separately, you write ordinary functions with type hints, and Typer builds the parser from their signatures:

- A parameter **without a default** becomes a required positional argument.
- A parameter **with a default** becomes an option: `retries: int = 3` gives `--retries` with a default of 3.
- The **type hint** decides the conversion: `int` rejects `--retries x` with a clear error.
- A `bool` with a default of `False` becomes a pair of flags, `--force` and `--no-force`.
- The function's **docstring** becomes the command's help text.
- Each function decorated with `@app.command()` becomes a **subcommand**.

For more control, `typer.Option` and `typer.Argument` add help text, short names and other settings, usually with `Annotated`:

```python
from typing import Annotated
retries: Annotated[int, typer.Option("--retries", "-r", help="How many times to retry.")] = 3
```

Typer is built on **Click**, a long-established command-line library, and uses **Rich** to draw coloured, boxed help screens and errors.

## Worked example

`src/svc/cli.py`:

```python
import typer

app = typer.Typer(help="Check and report on services.")


@app.command()
def status(name: str, retries: int = 3, verbose: bool = False) -> None:
    """Show the status of one service."""
    typer.echo(f"{name}: running (retries={retries})")


@app.command()
def restart(name: str, force: bool = False) -> None:
    """Restart a service."""
    if not force:
        typer.echo("Refusing without --force", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Restarted {name}")
```

`svc --help` lists both subcommands with their docstrings, and `svc status --help` shows `name` as required, `--retries` with its default and the `--verbose` flag. `typer.echo(..., err=True)` writes to standard error, and `raise typer.Exit(code=1)` ends the command with a non-zero **exit code**. Usage errors, such as a word where a number belongs, exit with code 2.

## Colour, and when to turn it off

Colour helps a person reading a terminal, and gets in the way everywhere else. Rich and Typer switch colour off when the output is **piped** to another program or a file, and they respect the `NO_COLOR` environment variable. Keep machine output, such as JSON, plain, and never make meaning depend on colour alone.

## Entry points: a function becomes a command

The `[project.scripts]` table in `pyproject.toml` maps a command name to a Python object:

```toml
[project.scripts]
svc = "svc.cli:app"
```

Read it as "the command `svc` calls the object `app` in the module `svc.cli`". When the project is installed, the installer writes a small launcher called `svc` into the environment's `bin` folder (`Scripts` on Windows). A Typer app is callable, so it can be the target directly; for a plain function, the target is the function, such as `svc:main`.

Current uv creates a packaged project by default: `uv init svc` makes a src layout (`src/svc/__init__.py` with a `main()` function), a `[project.scripts]` entry `svc = "svc:main"` and a `uv_build` build backend. To use Typer, add it with `uv add typer` and point the entry at your app.

## Running and installing

| Command | What it does |
|---|---|
| `uv run svc status web` | Runs the command inside the project's environment, syncing it first |
| `uv tool install .` | Installs the tool for your user, in its own isolated environment, and puts `svc` on your PATH |
| `uv tool install --editable .` | The same, but code changes take effect without reinstalling |
| `uv tool install git+https://github.com/my-org/svc` | Installs straight from a Git repository |
| `uv tool uninstall svc` | Removes it again |

`uv run` is for working on the project; `uv tool install` is for using the tool day to day from any folder.

## Testing a Typer app

Typer includes a test runner that calls your app in the same process and captures what it prints:

```python
from typer.testing import CliRunner
from svc.cli import app

def test_restart_needs_force() -> None:
    result = CliRunner().invoke(app, ["restart", "web"])
    assert result.exit_code == 1
```

## argparse or Typer

| argparse | Typer |
|---|---|
| Standard library, no dependency | A dependency (it brings Rich and Pydantic with it) |
| You declare each argument | Built from function signatures |
| More code for subcommands | One decorator per subcommand |
| Good for small scripts you copy around | Good for tools that grow |

Both produce help text, usage errors with exit code 2 and subcommands.

## Try it

1. Create a project with `uv init svc` and add Typer with `uv add typer`.
2. Save the worked example as `src/svc/cli.py`, and set `svc = "svc.cli:app"` under `[project.scripts]`.
3. Run `uv run svc --help`, `uv run svc status web --retries 5` and `uv run svc restart web`; check the exit code with `echo $?`.
4. Install it with `uv tool install --editable .`, open a new terminal in another folder and run `svc status db`.
5. Clean up: `uv tool uninstall svc`, then delete the project folder.

## Common mistakes

- Pointing `[project.scripts]` at the wrong module path, such as `cli:app` instead of `svc.cli:app`.
- Editing `pyproject.toml` and forgetting that the launcher is only rewritten when the project is synced or reinstalled.
- Printing coloured text into JSON output that another tool will parse.
- Using `print` for errors, so they go to standard output instead of standard error.
- Installing a tool with `pip` into some shared environment instead of `uv tool install`.

## Key terms

- **Typer**: a library that builds a command-line interface from functions and type hints.
- **Entry point**: a `[project.scripts]` mapping from a command name to a Python object.
- **Launcher**: the small executable an installer writes for each entry point.
- **`uv tool install`**: installs a Python tool in its own environment and puts its commands on your PATH.
- **`CliRunner`**: Typer's helper for running commands inside tests.
