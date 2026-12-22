# Reusable workflows: skills, custom commands, custom agents and hooks

You have typed the same long prompt a dozen times: "Write pytest tests for this function, cover the edge cases, follow our style, run them and tell me what failed." Your teammates type their own versions, and each gets slightly different results. A prompt you repeat is a workflow waiting to be saved and shared. Coding agents give you four ways to do that, and each fits a different job.

## Custom commands and prompt files

A custom command is a saved prompt you run by name. Examples:

- **Copilot prompt files**: older `.prompt.md` files you run from chat by name.
- **Gemini CLI custom commands**: saved prompts you run as slash commands.

They are simple and predictable: you choose when to run one. Several tools now fold custom commands into skills. Claude Code, for example, merged its custom slash commands into skills.

## Skills

A skill is a folder with a `SKILL.md` file and, optionally, scripts or reference files next to it. `SKILL.md` starts with YAML frontmatter that gives a **name** and a **description**, followed by plain instructions. Agent Skills is an open format, so the same folder can work in several tools.

The important difference from a command is **when it loads**. The agent sees only the names and descriptions of available skills. When a task matches a description, it loads the full instructions. This keeps the context small until the skill is needed. In some tools you can also run a skill by name.

Where tools look for skills:

| Tool | Skill folders |
|---|---|
| GitHub Copilot (VS Code agent mode, Copilot CLI, cloud agent) | `.github/skills`, `.claude/skills` or `.agents/skills` |
| Claude Code | `.claude/skills` |

For other tools, check your tool's docs.

## Custom agents (subagents)

A custom agent is a focused helper with **its own instructions, its own model and its own tool list**. A "reviewer" agent might be allowed to read files and run tests but not edit anything. A "test writer" agent might edit only files under `tests/`. Claude Code keeps these in `.claude/agents`; GitHub Copilot calls them custom agents. A skill adds instructions to the agent you are already using. A custom agent is a different role, with different tools and limits.

## Hooks

A hook is a command the tool runs at a set point, for example before or after a tool call. Typical uses:

- run the formatter after every edit;
- block edits to protected files, such as a lock file or a migration that has shipped;
- run a quick check before a commit.

Instructions are requests that the model may skip or forget in a long session. A hook is not part of the model's decision: the tool runs it every time the event happens.

## Choosing the right one

| You want | Use | When it runs |
|---|---|---|
| Facts that are always true ("money is Decimal") | Instruction file (AGENTS.md) | Every request |
| A repeated task ("write tests") | Skill or custom command | When the task needs it, or when you call it |
| A role with its own tools ("reviewer") | Custom agent | When you or the main agent hand it work |
| Something that must always happen ("format after edits") | Hook | Every time the event fires |

## Worked example

A team writes tests the same way every time, so it turns the prompt into a skill at `.github/skills/write-tests/SKILL.md`:

```markdown
---
name: write-tests
description: Write pytest tests for a named function, covering normal, boundary and error cases. Use when asked to write or add tests.
---

1. Read the function and the code it calls.
2. Write one test per behaviour in tests/, named test_<function>_<behaviour>.
3. Cover normal, boundary and error cases.
4. Never change the code under test to make a test pass.
5. Run python -m pytest and report what failed.
```

Because the description says when to use it, a request such as "add tests for `apply_discount`" can pick it up. Naming it in the prompt ("use the write-tests skill") makes it more likely.

The same team also wants formatting to happen every time, not only when the model remembers. In Claude Code, a hook in `.claude/settings.json` does that:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [{ "type": "command", "command": "ruff format ." }]
      }
    ]
  }
}
```

After every edit or write, the tool runs the formatter. Other tools have similar hook features; check your tool's docs.

## Review shared commands and hooks like code

Skills can include scripts, and hooks are shell commands. Both run **with your rights** on your machine. A hook added by someone else's pull request runs the next time you use the agent. Review these files in pull requests the way you review code, and be careful with ones copied from the internet.

## Try it

1. Pick a prompt you have typed at least three times.
2. Create `.github/skills/<name>/SKILL.md` with a `name` that matches the folder, a description that says when to use it, and numbered instructions.
3. Ask your agent for that task and name the skill in the prompt. Check that it read the file.
4. Decide whether any step must happen every time. If so, note it as a candidate for a hook.
5. Clean up: delete the skill folder if you don't want to keep it.

## Common mistakes

- Putting task steps in the instruction file, so they load on every request.
- Writing a vague skill description, so the agent never picks the skill up.
- Using an instruction for something that must always happen, such as formatting.
- Merging a hook or a skill script without reading what it runs.

## Key terms

- **Custom command / prompt file**: a saved prompt you run by name.
- **Skill**: a folder with `SKILL.md` (name, description, instructions) and optional scripts, loaded when a task needs it.
- **Custom agent (subagent)**: a helper with its own instructions, model and tool list.
- **Hook**: a command the tool runs at a set point, such as after a tool call.
