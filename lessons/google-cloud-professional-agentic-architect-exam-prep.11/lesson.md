# Customising coding agents: skills, plugins, hooks, rules and subagents

Your team starts using a coding agent. In the first week it runs the wrong test command and forgets the formatter. Once, it even tries to delete a build folder. You could correct it in every chat. A better option is to fix each problem once, in files the whole team shares.

## What it is and why it matters

Coding agents such as Antigravity, Claude Code and Gemini CLI can be customised with five kinds of building block. Each one solves a different problem.

| Building block | What it does | Typical use |
|---|---|---|
| Rules file | Conventions the agent reads in every session | Test command, naming, code style |
| Skill | Packaged instructions and scripts, loaded when relevant | How we run tests, how we release |
| Plugin | A bundle of skills, hooks, subagents and more | Sharing one set-up across many repositories |
| Hook | A command that runs before or after an agent action | Format, lint, block risky commands |
| Subagent | A focused helper with its own instructions and tools | Security review, writing tests |

File names and folders differ between tools, but the ideas are the same. For exact locations and formats, including in Antigravity, check the current documentation of the agent you use.

## Rules files

A rules file is plain text, usually Markdown, kept in the repository. Examples are `CLAUDE.md` for Claude Code and `GEMINI.md` for Gemini CLI. The agent loads it at the start of every session.

Keep it short and specific:

- the exact test and build commands
- naming and branch conventions
- folders the agent must not edit

Rules are **guidance**. The model reads them, but on a long task it can still slip. Anything that must always happen belongs in a hook.

## Skills and plugins

A **skill** is a folder with a short description, instructions and sometimes scripts. At first the agent sees only the description. It loads the full skill only when a task needs it, so the context stays small even when you have many skills.

```markdown
---
name: run-tests
description: Run the project's unit tests. Use after any code change.
---
Run `python -m pytest -q` from the repository root.
Report the names of failing tests and the first error line.
```

A **plugin** packages several pieces (skills, hooks, subagents and similar) so a team can install one package instead of copying files between repositories.

## Hooks

A **hook** is a command that the agent's harness runs at a set point, such as before a tool call or after a file edit. The harness is the program around the model that runs tools for it. Because the harness runs the hook, not the model, the result is the same every time.

- **Before a tool call:** inspect the proposed command and block it if it is risky.
- **After an edit:** run the formatter or linter.

## Subagents

A **subagent** is a focused helper with its own instructions and its own tool list. It works in its own context and hands a short result back to the main agent. A long security review then doesn't crowd the main conversation, and a read-only reviewer can't change files.

```markdown
---
name: security-reviewer
description: Reviews diffs for security issues. Use before opening a pull request.
tools: Read, Grep, Glob
---
You review code changes for injection bugs, secrets in code and unsafe dependencies.
Report findings only. Do not edit files.
```

## Keep customisations in the repository

Commit rules, skills, hooks and subagents to the repository. Every change then goes through a pull request and is reviewed like code. A new teammate gets the same agent set-up on their first clone, and you can see who changed a rule and why.

## Worked example: block destructive commands

This example uses Claude Code's file names. Other agents use their own.

```text
my-app/
  CLAUDE.md                            # rules
  .claude/settings.json                # hooks config
  .claude/hooks/block-deletes.sh       # hook script
  .claude/skills/run-tests/SKILL.md    # skill
  .claude/agents/security-reviewer.md  # subagent
```

The settings file registers a hook for the shell tool before it runs:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "bash $CLAUDE_PROJECT_DIR/.claude/hooks/block-deletes.sh" }
        ]
      }
    ]
  }
}
```

The hook receives the proposed tool call as JSON on standard input:

```bash
# .claude/hooks/block-deletes.sh
cmd=$(jq -r '.tool_input.command // empty')

if echo "$cmd" | grep -qE 'rm -rf|gcloud .* delete'; then
  echo "Blocked: destructive command. Ask a person." >&2
  exit 2
fi

exit 0
```

Exit code 0 lets the command run. Exit code 2 blocks it, and the message on standard error goes back to the agent, so it can try another way or ask you. A `PostToolUse` hook can run your formatter after every edit in the same way.

## Try it

You can test the hook script without any agent, in Cloud Shell (it includes `jq`).

1. Open Cloud Shell and create a folder:
   ```bash
   mkdir -p ~/hook-demo/.claude/hooks && cd ~/hook-demo
   ```
2. Create the script:
   ```bash
   cat > .claude/hooks/block-deletes.sh <<'EOF'
   cmd=$(jq -r '.tool_input.command // empty')
   if echo "$cmd" | grep -qE 'rm -rf|gcloud .* delete'; then
     echo "Blocked: destructive command. Ask a person." >&2
     exit 2
   fi
   exit 0
   EOF
   ```
3. Send it a risky command:
   ```bash
   echo '{"tool_input":{"command":"rm -rf build"}}' | bash .claude/hooks/block-deletes.sh; echo "exit code: $?"
   ```
   You should see the Blocked message, then `exit code: 2`.
4. Send it a safe command:
   ```bash
   echo '{"tool_input":{"command":"ls -la"}}' | bash .claude/hooks/block-deletes.sh; echo "exit code: $?"
   ```
   You should see only `exit code: 0`.
5. Clean up:
   ```bash
   cd ~ && rm -rf ~/hook-demo
   ```

## Exam tips

- Rules guide the model; hooks enforce. If a scenario says the agent "sometimes ignores" a convention that must never be broken, the answer is a hook, not a stronger rule.
- Skills load only when relevant, which keeps the agent's context small. Plugins are how you share a set of skills, hooks and subagents across teams.
- Use a subagent when a job needs its own instructions, a limited tool list or a separate context, such as a read-only security reviewer.
- Customisations belong in the repository, so they are versioned and reviewed through pull requests.
- Expect questions framed around Antigravity; the concepts match other coding agents.

## Key terms

- **Rules file:** project conventions the agent reads in every session.
- **Skill:** packaged instructions and scripts the agent loads when a task needs them.
- **Plugin:** an installable bundle of skills, hooks, subagents and similar pieces.
- **Hook:** a command the harness runs before or after an agent action.
- **Subagent:** a focused helper with its own instructions, tools and context.
- **Harness:** the program around the model that runs tools and hooks.
