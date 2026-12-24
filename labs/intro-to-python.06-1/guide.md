# Lab: Build the opsctl command-line tool

**Goal:** turn the code from the earlier labs into one real command-line tool, `opsctl`, with Typer. It gets three subcommands (`inventory`, `logs` and `health`), typed options with help text, `--output table|json`, a `--version` flag and proper exit codes. You wire it up as the project's entry point, install it for your user so it runs from any folder, and write one command again with argparse to compare the two approaches.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. It uses your free Codespaces allowance only; no cloud account is needed.

## Before you start

- You finished the earlier labs: `py-lab` has `src/opsctl/inventory.py`, `src/opsctl/health.py`, `analyse.py`, `config.yaml` and the `logs` folder.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Move the log analyser into the package

1. The tool can only import code that lives in the package, so move the analyser from the last-but-one lab into it:

   ```bash
   git mv analyse.py src/opsctl/logs.py
   ```

   Its functions are now importable as `opsctl.logs.load_config` and `opsctl.logs.analyse`. Its `if __name__ == "__main__":` block still works with `uv run python -m opsctl.logs`.

## Add Typer and write the CLI

2. Add Typer:

   ```bash
   uv add typer
   ```

3. In the editor, create `src/opsctl/cli.py` with this content:

   ```python
   """The opsctl command-line tool."""
   import json
   from enum import StrEnum
   from importlib.metadata import version
   from pathlib import Path
   from typing import Annotated

   import typer
   from rich.console import Console
   from rich.table import Table

   from opsctl import health, logs
   from opsctl.inventory import MONITORED, SAMPLE, load_inventory, summarise, unmonitored

   app = typer.Typer(help="Small operations tools: inventory, logs and health checks.", no_args_is_help=True)
   console = Console()


   class Output(StrEnum):
       table = "table"
       json = "json"


   def show_version(value: bool) -> None:
       if value:
           typer.echo(f"opsctl {version('opsctl')}")
           raise typer.Exit()


   @app.callback()
   def main(
       version_flag: Annotated[
           bool, typer.Option("--version", callback=show_version, is_eager=True, help="Show the version and exit.")
       ] = False,
   ) -> None:
       """Small operations tools: inventory, logs and health checks."""


   @app.command()
   def inventory(
       output: Annotated[Output, typer.Option("--output", "-o", help="Output format.")] = Output.table,
       state: Annotated[str | None, typer.Option(help="Only show servers in this state.")] = None,
   ) -> None:
       """List servers from the inventory."""
       records = load_inventory(SAMPLE)
       if state:
           records = [r for r in records if r["state"] == state]
       if output is Output.json:
           summary = summarise(records)
           typer.echo(json.dumps({
               "servers": records,
               "by_state": summary["by_state"],
               "unmonitored": sorted(unmonitored(records, MONITORED)),
           }, indent=2))
           return
       table = Table("Name", "Region", "State", "CPU", "Memory GB")
       for r in records:
           table.add_row(r["name"], r["region"], r["state"], str(r["cpu"]), str(r["memory"]))
       console.print(table)


   @app.command("logs")
   def logs_command(
       config: Annotated[Path, typer.Option(help="The analyser's YAML config file.")] = Path("config.yaml"),
   ) -> None:
       """Count log entries by level and service, as set in the config file."""
       cfg = logs.load_config(config)
       levels, services, unparsed = logs.analyse(Path(cfg["log_dir"]))
       for level in cfg["levels"]:
           typer.echo(f"{level:<8} {levels.get(level, 0):>3}")
       typer.echo(f"unparsed {unparsed:>3}")


   @app.command("health")
   def health_command() -> None:
       """Run the health checks; exit status 2 if one fails."""
       health.main()
   ```

   What to notice:

   - **Subcommands.** Each function decorated with `@app.command()` becomes a subcommand, and its docstring becomes the help text. `logs_command` and `health_command` are given their command names explicitly, so they don't clash with the `logs` and `health` modules.
   - **Typed options.** `Annotated[Output, typer.Option(...)]` tells Typer the type, the flag names and the help text, and the default after `=` becomes the option's default. Because `Output` is an enum, Typer only accepts `table` or `json`. `state: str | None = None` makes `--state` optional.
   - **The version flag.** `@app.callback()` adds options to the tool itself. `is_eager=True` runs the `--version` callback before anything else, and `typer.Exit()` stops with status 0. The version comes from the installed package's metadata.
   - **Output.** `typer.echo` writes plain text to standard output, which is right for JSON that another program reads. The table view uses Rich for people.

## Wire up the entry point

4. Open `pyproject.toml` and change the `[project.scripts]` table so the `opsctl` command runs the Typer app:

   ```toml
   [project.scripts]
   opsctl = "opsctl.cli:app"
   ```

   Save the file, then sync so uv rewrites the launcher:

   ```bash
   uv sync
   ```

5. Read the help:

   ```bash
   uv run opsctl --help
   uv run opsctl inventory --help
   uv run opsctl --version
   ```

   The main help lists the three commands, `inventory`, `logs` and `health`, each with its description. `inventory --help` shows `--output` with its choices and default, and `--state`. `--version` prints `opsctl 0.1.0`.

## Try the commands

6. Run each subcommand:

   ```bash
   uv run opsctl inventory
   uv run opsctl inventory --state stopped
   uv run opsctl logs
   uv run opsctl health
   ```

   `inventory` draws a table of seven servers, and `--state stopped` leaves two. `logs` prints the WARNING, ERROR and unparsed counts from your config. `health` logs its checks and `all checks passed`.

7. Pipe the JSON output into another tool:

   ```bash
   uv run opsctl inventory --output json | python3 -m json.tool | head -12
   ```

   `json.tool` only succeeds on valid JSON, and it prints the start of the document neatly. No colour codes or table characters get mixed in, because the JSON path uses plain `typer.echo`.

8. Check the exit codes:

   ```bash
   DISK_MAX_PERCENT=1 uv run opsctl health
   echo "exit status: $?"
   uv run opsctl inventory --output yaml
   echo "exit status: $?"
   ```

   The failing health check prints one error line and `exit status: 2`. The bad option value prints a usage error saying `yaml` is not one of `table` or `json`, also with status 2: Typer uses 2 for usage errors, as most command-line tools do.

## Install the tool for your user

9. Install the project as a tool, so `opsctl` works outside `uv run`:

   ```bash
   uv tool install --editable .
   ```

   uv prints `Installed 1 executable: opsctl`. `--editable` means the installed tool uses your source files, so later changes take effect without reinstalling. If uv warns that its tool folder isn't on your `PATH`, run `uv tool update-shell` and open a new terminal.

10. Run it from another folder:

    ```bash
    cd ~
    which opsctl
    opsctl inventory --state stopped
    opsctl logs
    cd /workspaces/py-lab
    ```

    `which` prints a path in `~/.local/bin`. The inventory works anywhere. `logs` prints `config file not found: config.yaml`, because it looks for the config in the current folder; pass `--config /workspaces/py-lab/config.yaml` to use the project's.

## Compare with argparse

11. Create a scratch file with the same `inventory` command written with the standard library's argparse:

    ```python
    """The inventory command again, written with argparse to compare."""
    import argparse
    import json

    from opsctl.inventory import SAMPLE, load_inventory

    parser = argparse.ArgumentParser(prog="inventory", description="List servers from the inventory.")
    parser.add_argument("--output", "-o", choices=["table", "json"], default="table", help="Output format.")
    parser.add_argument("--state", help="Only show servers in this state.")
    args = parser.parse_args()

    records = load_inventory(SAMPLE)
    if args.state:
        records = [r for r in records if r["state"] == args.state]
    if args.output == "json":
        print(json.dumps(records, indent=2))
    else:
        for r in records:
            print(f"{r['name']:<10} {r['region']:<9} {r['state']:<8} {r['cpu']:>3} {r['memory']:>4}")
    ```

    Save it as `argparse_inventory.py` in the repository root, then run:

    ```bash
    uv run argparse_inventory.py --state stopped
    uv run argparse_inventory.py --output yml
    ```

    The first prints the two stopped servers. The second prints `invalid choice: 'yml' (choose from 'table', 'json')` and exits with status 2. argparse needs no extra package, which suits a single script; Typer gets the same result from type hints and scales better to many subcommands.

12. Delete the scratch file:

    ```bash
    rm argparse_inventory.py
    ```

## Commit and push

13. Save your work:

    ```bash
    git add pyproject.toml uv.lock src/opsctl
    git commit -m "Add the opsctl command-line tool"
    git push
    ```

## Check your work

- `opsctl --help` lists the three subcommands, and `opsctl --version` prints the version.
- `opsctl inventory --output json | python3 -m json.tool` prints valid JSON.
- `DISK_MAX_PERCENT=1 opsctl health` exits with status 2.
- `opsctl inventory` works from your home folder, outside the project.

## Clean up

You deleted the argparse scratch file in step 12. Keep the installed tool for the later labs; to remove it at the end of the course, run `uv tool uninstall opsctl`. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
