# Projects and dependencies with uv: Python versions, virtual environments and lockfiles

One script needs an older version of a library, another needs the newest one, and a third needs a newer Python than your machine has. If every package lives in one shared place, upgrading for one project quietly breaks another. Projects need their own Python, their own packages and a record of exactly what was installed.

## Virtual environments

A **virtual environment** is a folder, usually `.venv` inside the project, that holds a link to a Python interpreter and the packages installed for that project only. Activate it, or run commands through a tool that uses it, and `import` finds that project's packages and nothing else.

You will meet the classic way everywhere:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install httpx
pip install -r requirements.txt
```

This works, but you must remember to activate the environment, and a plain `requirements.txt` often doesn't pin every package your packages depend on.

## uv: one tool for Python versions and projects

**uv** is a fast Python package and project manager written in Rust. It installs Python itself, creates the virtual environment for you, resolves dependency versions and installs them, usually in a few seconds, because it caches what it has already downloaded.

| Command | What it does |
|---|---|
| `uv python install 3.15` | Downloads and installs Python 3.15 for uv to use |
| `uv init my-tool` | Creates a new project folder with `pyproject.toml` |
| `uv add httpx` | Adds a dependency, updates the lockfile and installs it |
| `uv add --dev pytest` | Adds a development-only dependency (tests, linters) |
| `uv run python app.py` | Runs a command inside the project environment, syncing it first |
| `uv sync` | Makes `.venv` match the lockfile (it re-locks first only if `pyproject.toml` changed; `uv sync --locked` fails instead) |
| `uv remove httpx` | Removes a dependency |

With `uv run` you never activate anything: uv finds the project, makes sure `.venv` is up to date, and runs the command in it.

Current uv releases create a **src layout** by default: `uv init my-tool` writes `src/my_tool/__init__.py` with a `main` function and registers a `my-tool` command, so `uv run my-tool` works straight away. Some older guides show a `main.py` instead.

## The three files to understand

- **`pyproject.toml`**: the project's description. `[project]` holds the name, version, `requires-python` and the `dependencies` you asked for, usually as ranges such as `httpx>=0.29`. Development tools go under `[dependency-groups]`.
- **`uv.lock`**: the exact version of every package that was installed, including the dependencies of your dependencies, with hashes. Anyone who runs `uv sync` gets the identical set.
- **`.python-version`**: the Python version the project uses, for example `3.15`. Set it with `uv python pin 3.15`.

Commit all three. Never commit `.venv`: it is rebuilt from the lockfile in seconds, and it contains paths that only work on your machine. Add it to `.gitignore`.

## Version specifiers

| Specifier | Meaning |
|---|---|
| `httpx>=0.29` | 0.29 or anything newer |
| `httpx~=0.29.0` | 0.29.0 up to, but not including, 0.30 |
| `httpx==0.29.0` | exactly this version |

Loose ranges in `pyproject.toml` plus an exact lockfile give you the best of both: easy upgrades (`uv lock --upgrade-package httpx`) and repeatable installs.

## Tools you run but don't import

Some tools, such as a linter, don't belong in your project at all:

- `uvx ruff check .` downloads and runs a tool in a throwaway environment.
- `uv tool install ruff` installs it once for your user, on your `PATH`.

## Working with pip-based projects

uv speaks pip's language too. `uv pip install -r requirements.txt` installs into the active environment, and `uv export --format requirements-txt` writes a requirements file from your lockfile when another tool needs one.

## A worked example

```bash
uv python install 3.15
uv init log-tool --python 3.15
cd log-tool
uv add httpx pyyaml
uv add --dev pytest
uv run log-tool
```

The first `uv add` creates `.venv` and `uv.lock` and installs the packages. `uv run log-tool` then checks the environment still matches the lockfile and runs the project's command, which prints the starter greeting. A colleague who clones the repository runs `uv sync` and gets the same environment.

## Try it

1. Install uv with the official installer: `curl -LsSf https://astral.sh/uv/install.sh | sh` on Linux and macOS (the uv documentation lists a PowerShell command for Windows). Open a new terminal and run `uv --version`.
2. Run the worked example above.
3. Open `pyproject.toml` and find your dependencies and the dev group. Open `uv.lock` and search for `httpx`.
4. Run `uv run python -c "import httpx; print(httpx.__version__)"`.
5. Delete the `.venv` folder and run `uv sync`. It comes back in seconds.
6. Clean up: `cd ..` and delete the `log-tool` folder.

## Common mistakes

- Committing `.venv` to Git. Commit `pyproject.toml`, `uv.lock` and `.python-version` instead.
- Installing packages with `sudo pip` into the system Python.
- Editing `uv.lock` by hand. Change `pyproject.toml` with `uv add` or `uv remove`, and let uv rewrite the lock.
- Running `python app.py` outside the environment and wondering why imports fail. Use `uv run`.

## Key terms

- **Virtual environment**: a per-project folder of installed packages, usually `.venv`.
- **Dependency**: a package your code needs; a **dev dependency** is needed only to develop or test.
- **Lockfile**: `uv.lock`, the exact versions of everything installed.
- **`pyproject.toml`**: the standard file describing a Python project.
- **`uvx`**: runs a tool in a temporary environment without adding it to the project.
