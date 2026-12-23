# Project instruction files: AGENTS.md, CLAUDE.md, Copilot instructions and rules

You open a new chat and the assistant suggests `unittest` when your project uses pytest. Later it adds a library nobody approved. You correct it, and the next day it does the same again. The assistant is not forgetting on purpose: every session starts knowing nothing about your project's commands and conventions. A **project instruction file** fixes that.

## Why instruction files exist

An instruction file is a Markdown file that the tool loads into the context automatically, at the start of every session or request. Think of it as the onboarding page you would give a new contractor on day one: how to set up, how to run the tests, how the team writes code and what not to touch. You write it once, commit it, and every session and every teammate's assistant starts from the same facts.

## Which file each tool reads

| Tool | Files it reads |
|---|---|
| GitHub Copilot | `.github/copilot-instructions.md` for the whole repository; path-specific `.github/instructions/*.instructions.md` files, each with an `applyTo` glob such as `**/*.py`; and `AGENTS.md` (when there are several, the nearest one in the directory tree wins) |
| Claude Code | `CLAUDE.md` at user scope (`~/.claude/CLAUDE.md`), project scope (`CLAUDE.md` in the repository, committed) and local scope (personal notes for one project, not committed); a `CLAUDE.md` can import other files with `@path/to/file`. Recent versions also read `AGENTS.md` when there is no `CLAUDE.md` |
| OpenAI Codex CLI | `AGENTS.md` |
| Grok Build (formerly Cursor) | rules in `.cursor/rules/*.mdc`, and `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |

**AGENTS.md** is an open format, stewarded by the Agentic AI Foundation under the Linux Foundation, and many other tools read it too. That makes it the best home for facts every tool should know. Support changes often, so check each tool's documentation for exactly which files it reads and in what order.

## What to put in

Write down what a new engineer would need, and only that:

- **Setup:** how to install dependencies, as exact commands.
- **Build, test and lint:** the real commands, including how to run one test file.
- **Project layout:** where the code and the tests live.
- **Conventions:** the rules that are specific to this project, such as type hints or how money is stored.
- **What not to touch:** generated files, migrations, dependencies, tests that must not be weakened.
- **How to verify a change:** what must pass before the assistant says it is done.

## Worked example: AGENTS.md for a small Python project

A small package called `invoices`, tested with pytest and linted with Ruff:

```markdown
# AGENTS.md

## Setup
- Python 3.12. Create a virtual environment: `python -m venv .venv && source .venv/bin/activate`
- Install with dev tools: `pip install -e ".[dev]"`

## Test
- All tests: `python -m pytest`
- One file: `python -m pytest tests/test_totals.py -q`
- Lint: `ruff check .`

## Layout
- `invoices/`: package code. `tests/`: pytest tests, one file per module.

## Style
- Type hints on every function; keep functions small.
- Money is `Decimal`, never `float`.

## Don't
- Don't add dependencies without asking.
- Never edit or delete tests to make them pass.
- Don't change files in `migrations/`.

## Before you finish
- Run the tests and the lint; both must pass.
```

Notice what is not there: no history of the project, no general advice such as "write clean code", and no secrets. Each line is a fact the assistant could not guess and would get wrong without it.

## Keep it short, specific and true

The file is loaded into the context every time, so every line costs tokens in every request and competes for the model's attention with your actual question. A long file of vague advice makes answers worse, not better.

A wrong line is worse than a missing one. If the file says `make test` and the project now uses `python -m pytest`, every session starts with a mistake. Update the instruction file in the same pull request that changes a command or a folder, and when an agent repeats a mistake, add one clear line that prevents it.

## One source of truth

If you keep the same rules in four files, they will drift apart. Keep the facts in `AGENTS.md` and point the tool-specific files at it where the tool allows:

- **Claude Code:** a `CLAUDE.md` can contain a line `@AGENTS.md` to import it, plus anything only Claude Code needs.
- **Copilot:** Copilot reads `AGENTS.md` itself; a short `.github/copilot-instructions.md` can say "Follow AGENTS.md" and repeat only the few key rules, which helps in modes or tools where `AGENTS.md` is not picked up.
- **Grok Build:** it reads `AGENTS.md`; use `.cursor/rules` only for rules that apply to some paths or that only it needs.

## Personal, project and organisation instructions

Instructions come in layers:

- **Personal:** your own preferences, such as "answer briefly" or "explain in simple English". They live in your user settings or home folder (for example `~/.claude/CLAUDE.md`) and are not shared.
- **Project:** committed in the repository, so every teammate and every agent gets the same rules.
- **Organisation:** set by admins for many repositories, on plans that support it, for company-wide rules.

Keep personal taste out of the project file and project facts out of your personal file.

**Never put secrets in any instruction file.** Project files are committed and shared, and every instruction file is sent to the model provider with each request. Write "the API key is in the `PAYMENTS_KEY` environment variable", never the key itself.

## Try it

1. In a small repository, create `AGENTS.md` with Setup, Test, Style and Don't sections, using your real commands.
2. Open a new chat in your assistant and ask "How do I run the tests here?"
3. Check that the answer uses your command, and look for the instruction file in the response's references, if the tool shows them.
4. Change one command in the file to something wrong on purpose, ask again in a new chat, and see the answer follow the wrong line.
5. Clean up: restore the correct command, and commit the file if you want to keep it.

## Common mistakes

- Writing a long essay of general advice instead of short, project-specific facts.
- Letting commands in the file go out of date.
- Copying the same rules into several tool files that then drift apart.
- Assuming every tool reads every file; check the documentation.
- Pasting tokens, passwords or connection strings into the file.

## Key terms

- **Instruction file:** a Markdown file a tool loads into the context automatically for every session or request.
- **AGENTS.md:** an open, tool-neutral instruction file format read by many coding assistants.
- **CLAUDE.md:** Claude Code's instruction file, with user, project and local scopes and `@` imports.
- **Path-specific instructions:** Copilot files in `.github/instructions/` that apply only to files matching their `applyTo` glob.
- **Scope:** who an instruction applies to: you, the project or the organisation.
