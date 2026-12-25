# Coding agents for builders: using Claude Code and others safely in a real repository

You ask a coding agent to "add a feedback endpoint". Ten minutes later it has changed fourteen files, added a package you've never heard of, and deleted a test that was failing. Some of the work is excellent. Some of it you would never have approved. Coding agents are powerful builders' tools, and they are safe and productive only when you set the rules: what they know, what they may run, and how their work is checked.

## What coding agents are

Terminal and IDE coding agents read your code, run commands and edit files **in a loop**, the same agent loop you build for your own apps, with tools such as "read file", "edit file" and "run command". Examples include **Claude Code**, **OpenAI Codex**, **GitHub Copilot**'s agent mode and coding agent, **Gemini CLI** and **Cursor**, among others. They differ in interface and features, but the habits below apply to all of them.

## Give them context: an instruction file

An agent starts each session knowing nothing about your project's conventions. Give it an **instruction file** in the repository: `CLAUDE.md` for Claude Code, and `AGENTS.md`, a shared convention that several agents read. Put in:

- **build and test commands**: `uv sync`, `uv run pytest`, `uv run python -m evals.run --subset fast`;
- **conventions**: folder layout, naming, how prompts are versioned;
- **rules**: "never commit `.env`", "don't change files under `data/`", "add a test for every fix".

Keep it short and current. The agent reads it at the start of every session, so it is also prompt cost.

```markdown
# AGENTS.md
- Python 3.12 with uv. Install: `uv sync`. Tests: `uv run pytest -q`.
- App code is in `copilot/`; prompts are files in `prompts/`, versioned.
- Never commit `.env` or real customer data. Never delete or skip tests.
- Run the tests before you say a change is done.
```

## Permissions

Coding agents can run any command your account can. Start in a mode that **asks before edits and commands**, and approve each one while you learn how the agent works. Then:

- **allow-list** safe, frequent commands (running tests, formatting, `git status`);
- keep risky commands (deleting files, pushing, installing packages, network calls) on "ask";
- **never** give an agent production credentials, cloud admin keys or access to real customer data.

## Work in small, reviewable steps

- Work on a **branch**, never directly on `main`.
- **Ask for a plan first**: "Read the code and propose a plan; don't edit yet." Correct the plan before any code is written.
- Give one task at a time, small enough to review in one sitting.
- Make the agent **run the tests** and show you the result, and fix failures before moving on.
- Commit in steps, so any step can be undone.

## Review everything

The agent's work is a pull request from a fast, confident colleague who sometimes makes things up. Read the **diff**, and check especially for:

- **hard-coded secrets** or keys;
- **invented packages**: names that look plausible but don't exist, or that an attacker has registered (check every new dependency);
- **deleted or weakened tests**, skipped assertions, or lowered thresholds;
- changes outside the task's scope.

Your CI should run the same tests and evaluation subset on the agent's pull request as on anyone else's.

## Sandboxes limit mistakes

Run agents where a mistake can't touch what matters: a **dev container**, a **GitHub Codespace** or a cloud agent environment. The agent can break the sandbox; it can't break your laptop or production. Cloud coding agents that open pull requests from their own environment follow the same idea.

## A worked session

1. You: "Plan how to add a POST /feedback endpoint that stores a rating. Don't edit yet."
2. Agent: a five-step plan. You remove one step that changes the database schema.
3. Agent edits two files and asks to run `uv run pytest`. You allow it.
4. One test fails. The agent reads the error, fixes its code and runs the tests again: all pass.
5. You read the diff, see no new packages and no changed tests, and the agent opens a pull request.

## Try it

1. Write an `AGENTS.md` (or `CLAUDE.md`) for your repository with build and test commands and three rules.
2. Open a branch and ask a coding agent for a plan for one small change.
3. Approve its commands one at a time and make it run the tests.
4. Review the diff with the checklist above before you merge.

## Common mistakes

- Starting with all permissions allowed.
- Large, vague tasks that produce diffs nobody can review.
- Trusting "all tests pass" without checking whether tests were changed.
- Accepting new dependencies without checking they are real and maintained.
- Running agents on a machine with production credentials.

## Key terms

- **Coding agent**: an agent that reads code, runs commands and edits files in a loop.
- **Instruction file**: CLAUDE.md or AGENTS.md, read by the agent at the start of a session.
- **Allow-list**: commands the agent may run without asking.
- **Sandbox**: an isolated environment that limits what a mistake can affect.
