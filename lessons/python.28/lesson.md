# Code quality: Ruff, type checking and pre-commit

A colleague's pull request adds a useful feature, and also an unused import, a different indentation style, a mutable default argument and a function that can return `None` where the caller expects text. None of it fails a test today. Each one is the kind of problem that costs an hour next month. Tools can catch all of them in seconds, before the code is even committed.

## Two kinds of checks

- A **linter** is a spell checker for code: it flags unused imports, likely bugs, risky patterns and outdated syntax. A **formatter** rewrites layout (spacing, quotes, line breaks) so everyone's code looks the same.
- A **type checker** is a proofreader who also checks that the facts add up: it reads your type hints and reports where a value of one type is used as another, before the code runs.

## Ruff: linter and formatter

**Ruff** is a very fast Python linter and formatter. For most projects it replaces several older tools: flake8 (linting), isort (import sorting) and Black (formatting). Add it as a development dependency with `uv add --dev ruff`, or run it without installing using `uvx ruff`.

| Command | What it does |
|---|---|
| `ruff check` | Reports problems |
| `ruff check --fix` | Fixes the ones that are safe to fix automatically |
| `ruff format` | Rewrites the layout consistently |
| `ruff format --check` | Reports files that would change (for CI) |

Configure it in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]
```

| Rule set | Source | Catches |
|---|---|---|
| `E` | pycodestyle | Style errors |
| `F` | Pyflakes | Unused imports and variables, undefined names |
| `I` | isort | Import order |
| `B` | flake8-bugbear | Likely bugs, such as mutable default arguments |
| `UP` | pyupgrade | Old syntax, such as `Optional[str]` instead of `str \| None` |
| `S` | flake8-bandit | Security risks, such as `shell=True` in subprocess |

Some findings need a person: Ruff reports a mutable default argument (`B006`) or `subprocess` with `shell=True` (`S602`) but doesn't silently rewrite them, because a change could alter behaviour.

## Type checking

**mypy** is the long-established type checker; **pyright** and other newer checkers do the same job, often faster. Add one with `uv add --dev mypy` and run `uv run mypy src`.

```python
def find_owner(tags: dict[str, str]) -> str | None:
    return tags.get("owner")

def shout(name: str) -> str:
    return name.upper()

print(shout(find_owner({"env": "prod"})))
```

```text
error: Argument 1 to "shout" has incompatible type "str | None"; expected "str"  [arg-type]
```

The code would crash at run time with `AttributeError: 'NoneType' object has no attribute 'upper'`, but only on the day a server has no owner tag. The type checker finds it now. The fix is to handle `None` explicitly (`if owner is None: ...`).

**Start lenient, tighten over time.** Type-check new code first, fix what the checker finds, then turn on stricter options (such as `disallow_untyped_defs` or `strict = true` under `[tool.mypy]`) as the code base improves. Libraries without type information can be silenced per module rather than switching checks off everywhere.

## pre-commit: checks on every commit

**pre-commit** is a tool that runs checks automatically when you run `git commit`, and blocks the commit if any fail. A configuration with local hooks runs the exact tool versions pinned in your project's lockfile:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: uv run ruff check --fix
        language: system
        types: [python]
      - id: ruff-format
        name: ruff format
        entry: uv run ruff format
        language: system
        types: [python]
      - id: mypy
        name: mypy
        entry: uv run mypy
        language: system
        types: [python]
```

Install the Git hook once per clone with `uvx pre-commit install`. Run the **same commands in CI** too, because hooks only run on machines where someone installed them.

## Pin your tool versions

A new release of a linter can add rules and fail a build that passed yesterday. Keep Ruff and mypy as development dependencies so `uv.lock` pins them, and upgrade on purpose, in its own commit.

## What matters more than style

Tools settle the arguments about commas and quotes. Spend review time on what they can't judge: clear **names**, **small functions** with one job, no dead or commented-out code, and errors handled where they should be.

For dependencies, `pip-audit` checks installed packages against a database of known vulnerabilities; GitHub's Dependabot alerts do the same for repositories.

## Try it

1. In a project, run `uv add --dev ruff mypy`.
2. Save the type-checking example above as `owner.py`, add `import os, sys` at the top, and run `uv run ruff check owner.py`, then `uv run ruff check --fix owner.py` and `uv run ruff format owner.py`.
3. Run `uv run mypy owner.py` and read the error. Fix it by handling `None`, and run it again.
4. Add the pre-commit configuration, run `uvx pre-commit install`, and try to commit a file with an unused variable.
5. Clean up: delete `owner.py` and run `uvx pre-commit uninstall` if you don't want to keep the hook.

## Common mistakes

- Turning on every rule at once on an old code base, then ignoring hundreds of warnings.
- Running `--fix` without reading what changed.
- Silencing a type error with `# type: ignore` instead of handling `None`.
- Running checks only in pre-commit, so anyone without the hook skips them; run them in CI as well.
- Unpinned tool versions that change the rules under you.

## Key terms

- **Linter**: a tool that reports likely bugs and style problems without running the code.
- **Formatter**: a tool that rewrites code layout consistently.
- **Ruff**: a fast linter and formatter for Python.
- **Type checker**: a tool such as mypy or pyright that verifies type hints before run time.
- **pre-commit**: a tool that runs checks automatically before each Git commit.
- **Rule set**: a group of related lint rules, selected by a code such as `B` or `UP`.
