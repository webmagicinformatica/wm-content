# Lab: Set up your Python lab in a Codespace and run your first project

**Goal:** create your own private lab repository, `py-lab`, open it in a GitHub Codespace, install uv and Python 3.15, try the REPL, and create the `opsctl` project that every later lab builds on. By the end, `uv run opsctl` prints a coloured greeting and the project is committed and pushed.

**Where and cost:** a GitHub Codespace in your browser, on your own private repository. About 25 minutes. Personal GitHub accounts get a monthly free allowance of Codespaces usage; a 2-core Codespace is enough for every lab in this course. Check the current GitHub billing documentation for what the allowance includes, and stop the Codespace when you take a break. No step needs a credit card or a cloud account.

## Before you start

- A GitHub account, signed in at github.com.
- A desktop browser. Nothing needs to be installed on your computer.
- Basic Git: you know what a commit and a push are.

## Create the repository

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `py-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page this is a check box, **Add a README file**).
3. Select **Create repository**. You land on the repository page, which shows `README.md`.

## Open a Codespace

4. Select the green **Code** button, open the **Codespaces** tab, and select **Create codespace on main**. The default machine type, 2-core, is enough.
5. Wait for VS Code to open in the browser. If no terminal is open at the bottom, open one from the menu (the three-line icon at the top left): **Terminal > New Terminal**.
6. Check where you are:

   ```bash
   pwd
   ```

   It prints `/workspaces/py-lab`, the repository root. Run every command in these labs from here unless a step says otherwise.

## Install uv and Python 3.15

7. Install uv with its official installer:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   The installer downloads uv into `~/.local/bin` and ends with a line such as `everything's installed`.

8. Make the new command available in this terminal, then check the version:

   ```bash
   source $HOME/.local/bin/env
   uv --version
   ```

   You see `uv 0.14.0` or a later version. New terminals pick uv up on their own.

9. Install Python 3.15 with uv:

   ```bash
   uv python install 3.15
   ```

   uv downloads a ready-built interpreter and prints `Installed Python 3.15.x`. It doesn't touch the Python that came with the Codespace.

## Explore the REPL

10. Start an interactive Python 3.15 session:

    ```bash
    uv run --python 3.15 python
    ```

    The prompt changes to `>>>`.

11. Type these lines one at a time and read each result:

    ```python
    2 ** 10
    "web-01".upper()
    servers = ["web-01", "web-02", "db-01"]
    len(servers)
    help(len)
    ```

    You see `1024`, `'WEB-01'` and `3`. `help(len)` opens a short description of the function; press `q` to leave it.

12. Cause an error on purpose:

    ```python
    servers[5]
    ```

    Python prints a traceback. Read it from the bottom: the last line, `IndexError: list index out of range`, names the problem. Type `exit()` to leave the REPL.

## Create the opsctl project

13. Create a uv project in the repository root:

    ```bash
    uv init --name opsctl --python 3.15
    ```

    uv prints `Initialized project opsctl`. Current uv versions create a **src layout**: the code lives in a package folder rather than a loose script.

14. Look at what it created:

    ```bash
    ls -A
    cat pyproject.toml
    cat .python-version
    cat src/opsctl/__init__.py
    ```

    - `pyproject.toml` names the project, requires Python 3.15 or later, and has a `[project.scripts]` table with `opsctl = "opsctl:main"`: a command called `opsctl` that runs the `main` function.
    - `.python-version` contains `3.15`.
    - `src/opsctl/__init__.py` contains a `main` function that prints a greeting.

15. Run the command:

    ```bash
    uv run opsctl
    ```

    The first run creates the `.venv` folder, installs the project into it and prints `Hello from opsctl!`.

## Add dependencies

16. Add the rich library, which prints coloured text, and pytest as a development-only dependency:

    ```bash
    uv add rich
    uv add --dev pytest
    ```

    Each command updates `pyproject.toml`, writes `uv.lock` and installs the packages into `.venv`.

17. Inspect the result:

    ```bash
    cat pyproject.toml
    grep -c '^\[\[package\]\]' uv.lock
    ```

    `rich` appears under `dependencies` and `pytest` under `[dependency-groups]`, in a `dev` list. The count from `uv.lock` is around ten: the lockfile pins every package, including the dependencies of your dependencies.

18. Open `src/opsctl/__init__.py` in the editor and replace its contents with:

    ```python
    from rich.console import Console

    console = Console()


    def main() -> None:
        console.print("[bold green]opsctl[/] is ready on Python 3.15")
    ```

    Save the file.

19. Run it again:

    ```bash
    uv run opsctl
    ```

    You see `opsctl is ready on Python 3.15`, with `opsctl` in bold green.

## Commit and push

20. Create a `.gitignore` so generated files stay out of Git:

    ```bash
    printf '.venv/\n__pycache__/\n*.pyc\n.env\n' > .gitignore
    ```

21. Check what Git will commit, then commit and push:

    ```bash
    git status --short
    git add .
    git commit -m "Create the opsctl project with uv"
    git push
    ```

    `git status` lists `.gitignore`, `.python-version`, `pyproject.toml`, `src/` and `uv.lock`, but not `.venv`.

## Check your work

- `uv run python --version` prints `Python 3.15.x`.
- `uv run opsctl` prints the coloured greeting.
- On github.com, your `py-lab` repository shows `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore` and `src/opsctl/__init__.py`, and no `.venv` folder.

## Clean up

Commit your work and stop the Codespace when you take a break: on github.com, open **Code > Codespaces**, select the **...** menu next to your Codespace and choose **Stop codespace**. Stopping keeps your files; the next lab continues in the same repository. Don't delete the repository or the Codespace.
