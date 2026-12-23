# Permissions, approvals and sandboxes for coding agents

You would lend a colleague the keys to the workshop so they can fix a bench. You would not hand them the keys to the whole house, and you would stay in the room while they use the power tools. A coding agent needs the same treatment. This page explains the risk, then the four layers that contain it: approvals, allow and deny rules, sandboxes and credentials, plus how to watch and stop an agent.

## The risk

A coding agent runs commands **with your user's rights**. Whatever you can do in that terminal, it can do. Two things can go wrong:

- **A wrong command.** The model misreads the task and deletes files, overwrites work or runs a migration against the wrong database.
- **Prompt injection.** The agent reads a file, an issue or a web page that contains hidden instructions, and follows them: it reads your secrets, sends them somewhere, or pushes code.

So the question is not "do I trust the model?" but "what is the worst thing this agent could do here, and have I limited it?"

## Layer 1: approval modes

Every coding agent lets you choose how often it asks you. From most to least careful:

| Mode | What the agent does without asking |
|---|---|
| Ask before every action | Nothing; you approve each edit and command |
| Auto-approve edits | Edits files; still asks before commands |
| Auto-approve listed commands | Runs only the commands you listed, such as the tests |
| Full auto | Everything |

Examples of full auto are Copilot CLI's `--allow-all` (or `--yolo`), Codex's `--yolo` and Claude Code's `bypassPermissions` mode. Use full auto **only inside a sandbox**, where the worst case is a throwaway environment.

## Layer 2: allow and deny rules

Rules decide in advance what the agent may and may not touch. A good set:

- **allow** the boring, safe commands you would approve anyway, such as running the tests;
- **ask** for commands with side effects, such as commits;
- **deny** reading secret files such as `.env`, and commands such as `git push`.

In Claude Code these are `allow`, `ask` and `deny` rules under `permissions` in `.claude/settings.json`, checked into the repository so the whole team shares them. When rules conflict, **deny wins**.

```json
{
  "permissions": {
    "allow": ["Bash(python -m pytest:*)"],
    "ask": ["Bash(git commit:*)"],
    "deny": ["Read(./.env)", "Read(./.env.*)", "Bash(git push:*)"]
  }
}
```

The rule syntax changes from time to time, so check the current Claude Code permissions documentation. Also check what a file rule covers. Claude Code applies a `Read` deny rule to its own file tools and to simple shell commands it recognises, such as `cat .env`, but a command that reads files indirectly, such as a Python script that opens the file itself, can still get past it. That is one more reason to add a sandbox and keep real secrets out of reach. Other tools have their own forms of allow and deny lists; the idea is the same.

## Layer 3: sandboxes

A sandbox limits what the agent's commands can reach, even if a rule or an approval slips.

- **Separate environments**: a dev container, a GitHub Codespace or a virtual machine. If something goes wrong, you delete it and start again.
- **The tools' own sandboxing**, which limits file and network access. Codex CLI has sandbox modes (`read-only`, `workspace-write` and `danger-full-access`). Claude Code has a `/sandbox` command that turns on its own sandboxing for commands.

Treat a built-in sandbox as one layer, **not a full security boundary**. So layer them: tool sandboxing inside a disposable environment, with rules and approvals on top.

## Layer 4: credentials

An agent can only leak what it can reach.

- Keep **production keys out** of the agent's environment: no production `.env`, no cloud admin credentials in your shell profile.
- When the agent needs a token, give it a **short-lived, least-privilege** one: read access to one repository, not admin on the organisation.
- Prefer a separate test account or a local database for anything the agent runs.

## Watch and keep a record

- **Review the transcript.** It shows every file the agent read, every command it ran and every output it saw. Read it when something looks odd.
- **Know how to stop it at once.** Every agent has a way to interrupt it, and `Ctrl+C` ends a process in any terminal. In an editor, use the stop button in the chat.
- **Review the result** with `git diff` before you keep anything.

## Worked example: a safe setup for a Python repository

You want an agent to fix bugs in a repository that has a `.env` file with test keys.

1. Work in a Codespace, not on your laptop with production credentials.
2. Add the rules above: tests allowed, commits asked, `.env` and `git push` denied.
3. Keep the default approval mode: the agent asks before other commands.
4. Give it a task, read each request and approve or refuse it.
5. Push yourself, after you review the diff.

## Try it

You need a repository on a branch and Claude Code, or another agent with allow and deny rules.

1. Create a file `.env` with `DEMO_KEY=not-a-real-key` and check that `.gitignore` lists `.env`.
2. Add the `.claude/settings.json` above (or your tool's equivalent).
3. Start the agent and ask it to read `.env`. The read should be blocked by the deny rule. If it then tries another way, such as a script that opens the file, refuse that approval.
4. Ask it to run the tests. It should run them without asking.
5. Clean up: delete `.env` and the settings file if you don't want to keep them.

## Common mistakes

- Using full auto on your own laptop "just this once".
- Treating a tool's built-in sandbox as a complete security boundary.
- Leaving production keys in the shell environment the agent inherits.
- Allowing every command to stop the approval prompts.
- Not knowing how to stop the agent until you need to.

## Key terms

- **Approval mode**: how much an agent may do without asking you.
- **Allow, ask and deny rules**: settings that decide in advance which commands and files an agent may use; deny wins.
- **Full auto**: a mode with no approvals, for sandboxes only.
- **Sandbox**: an environment that limits what commands can reach.
- **Prompt injection**: hidden instructions in content the agent reads.
- **Least privilege**: giving only the access a task needs, for only as long as it needs it.
