# Terminal agents: Claude Code, Codex CLI, Copilot CLI and others

You are already in a terminal: you ran the tests, you checked `git status`, and you know which file is wrong. Switching to an editor chat panel to ask for help breaks your flow. A terminal agent brings the same agent loop into your shell. This page covers what a terminal agent is, the main ones, what a good session looks like and the ideas they all share.

## What a terminal agent is

A **terminal agent** is a coding agent that runs in your shell. You start it in a repository, describe a task in plain language, and it:

- reads the repository and searches the code;
- proposes and makes edits to files;
- runs commands, such as your test command;
- asks for your approval before it edits or runs anything, unless you have changed that setting.

It is the same loop as an IDE agent (read, plan, edit, run, read the output), without the editor around it. That makes it handy over SSH, in a Codespace terminal, or in scripts.

## The main terminal agents

| Tool | From | Command and notes |
|---|---|---|
| Claude Code | Anthropic | Installed with its native installer; needs a paid Claude plan (Pro, Max, Team, Enterprise) or API billing; there is no free plan |
| Codex CLI | OpenAI | `npm install -g @openai/codex`; sign in with a ChatGPT plan (Plus and above) or an API key |
| GitHub Copilot CLI | GitHub | The `copilot` command; `npm install -g @github/copilot` (needs Node 22 or later); included in every Copilot plan, Free too |
| Gemini CLI | Google | Works with paid licences or API keys; its free individual tier ended on 18 June 2026 |
| Antigravity CLI | Google | The `agy` command; where former free Gemini CLI users moved |

Each one needs its own account or plan, and install steps, plans and limits change. Check each tool's current documentation before you install it.

## A typical session

1. **Start in the repository root**, on a branch, with a clean working tree.
2. **Describe the task**: the goal, how to check it ("the tests pass") and any limits ("don't change the tests").
3. **Read the plan.** Most agents say what they intend to do before they do it. Correct it if it is wrong.
4. **Approve edits and commands** one at a time. Read each command before you allow it.
5. **Review with `git diff`** and run the tests yourself before you commit.

## The ideas they share

Once you know one terminal agent, the others feel familiar:

- **An instruction file.** A Markdown file in the repository tells the agent how your project works: how to run tests, style rules, what not to touch. Codex CLI and Copilot CLI read `AGENTS.md`; Claude Code reads `CLAUDE.md` (and `AGENTS.md` when there is no `CLAUDE.md`); Gemini CLI reads `GEMINI.md`.
- **Slash commands.** Commands that start with `/` control the session rather than ask the model. For example, Copilot CLI uses `/login` to sign in.
- **Approval or permission modes.** They set how much the agent may do without asking. Claude Code has modes such as `default` (labelled Manual in the tool; asks first), `acceptEdits` (edits files without asking, still asks for most commands) and `plan` (reads and plans, changes nothing). Codex CLI has sandbox modes such as `read-only` and `workspace-write`.
- **A non-interactive mode** for scripts and automation: you pass a prompt, it runs once and prints the result. Examples: `claude -p`, `codex exec`, `copilot --prompt`.

## Managing context

Everything in the conversation (files read, command output, your messages) fills the model's context window. A long session gets slower and the agent can lose track of early details. To keep it sharp:

- **clear** the conversation between unrelated tasks;
- **compact** it (replace the history with a summary) when a long task is still going;
- **resume** an earlier session when you come back to the same task;
- **keep tasks small**: one bug or one small feature per session.

The exact commands differ by tool, so check each tool's list of slash commands.

## Always on a branch, with a clean tree

Start every session on a new branch with nothing uncommitted. Then every change the agent makes shows up in `git diff`, and you can undo all of it with one command if you don't want it. If you start with your own uncommitted changes, you can't tell yours from the agent's.

```bash
git switch -c fix/rounding
git status          # expect: nothing to commit, working tree clean
copilot             # or claude, or codex
git diff            # after the session: review every change
python -m pytest
```

## Worked example: one task in Copilot CLI

In a Python repository with a failing test, you create a branch, check that `git status` is clean, and start `copilot` in the repository root. You ask: "Explain why the rounding test fails, then fix the code. Don't change the tests." The agent reads the test and the function, explains the cause, and proposes an edit. You approve the edit. It asks to run `python -m pytest`; you read the command and approve it. The tests pass. You exit, run `git diff` to see the one changed function, run the tests yourself and commit.

## Try it

You need a repository with tests and one terminal agent you have access to (Copilot CLI works with Copilot Free).

1. Create a branch: `git switch -c try/terminal-agent`, and check that `git status` is clean.
2. Start the agent in the repository root.
3. Ask a read-only question first: "Which tests cover the main module? Don't change anything."
4. Ask for one small change, such as a missing test. Approve each edit and command yourself.
5. Exit the agent, then run `git diff` and your tests.
6. Clean up: if you don't want the change, discard it with `git restore .` (and delete any new files the agent created; `git status` lists them), then run `git switch -` and `git branch -D try/terminal-agent`.

## Common mistakes

- Starting the agent with uncommitted work of your own, so you can't tell which changes are whose.
- Running one long session for many unrelated tasks until the context is full.
- Approving commands without reading them.
- Skipping the instruction file, then correcting the same mistakes every session.
- Assuming every tool has a free plan; check the current plans page.

## Key terms

- **Terminal agent**: a coding agent that runs in your shell and reads, edits and runs commands with your approval.
- **Instruction file**: a Markdown file such as `AGENTS.md`, `CLAUDE.md` or `GEMINI.md` that tells the agent how the project works.
- **Slash command**: a command starting with `/` that controls the session.
- **Permission mode**: a setting for how much the agent may do without asking.
- **Non-interactive mode**: running the agent once with a prompt, for scripts.
- **Compact**: replace a long conversation with a summary to free up context.
