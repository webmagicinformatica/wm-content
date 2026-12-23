# Setting rules for agents: AGENTS.md, custom agents, skills and loops

You assign an issue to an AI agent on Friday afternoon. On Monday there is a pull request that changes the database schema, adds three new packages and edits a file nobody was supposed to touch. The agent did what it was asked. Nobody told it the rules. Agentic development needs requirements and restrictions written down where the agent will read them.

## Repository instructions

Instructions are Markdown files that the agent reads with every task:

- **`.github/copilot-instructions.md`** applies to the whole repository: how to build and test, the coding style, what to avoid.
- **`.github/instructions/NAME.instructions.md`** applies only to matching paths. Its front matter has an `applyTo` glob:

```markdown
---
applyTo: "src/api/**/*.ts"
---
Use the shared error handler in src/api/errors.ts. Every new endpoint needs a test in tests/api.
```

- **`AGENTS.md`** can sit anywhere in the folder tree. The **nearest one** to the file being changed wins, so a service folder can have its own rules.

All the relevant instruction files are sent to the agent together, so keep them short and don't let them contradict each other.

## Custom agents

A **custom agent** is a specialist with its own instructions and tools, defined in `.github/agents/NAME.agent.md`:

```markdown
---
name: docs-writer
description: Updates Markdown documentation in the docs folder. Never changes application code.
tools: ["read", "search", "edit"]
---
You update files in docs/ only. Keep headings in sentence case.
If a change needs code, stop and explain what is needed instead.
```

- `description` is **required**; it tells people and Copilot what the agent is for.
- `tools` lists what it may use, with aliases such as `read`, `edit`, `search` and `execute`. Leaving out `execute` means it can't run shell commands.
- Optional fields include `model` and `mcp-servers`, for MCP servers only this agent uses.

## Agent skills

An **agent skill** is a folder of instructions, scripts and files for one kind of task, in `.github/skills/<skill>/SKILL.md`. The front matter needs a `name` and a `description`. The agent reads the description and loads the skill only when the task needs it, along with the scripts and files in its folder. That keeps everyday context small, while specialised knowledge, such as "how we write a database migration", is there when needed.

## The agent loop

Agents work in a loop:

1. **Plan**: read the task, the instructions and the code.
2. **Act**: use a tool, such as editing a file or running the tests.
3. **Observe**: read the result, for example a failing test.
4. **Repeat** until the task is done or it gets stuck.

The loop is powerful because the agent corrects itself. It is also why limits matter: an agent in a loop will keep trying things. Draw a fence around it by limiting what it may **change** (files and branches), **run** (tools and commands) and **reach** (network and services).

## Restrictions for Copilot cloud agent

**Copilot cloud agent** (formerly Copilot coding agent) runs in its own environment on GitHub. Its restrictions are set in several places:

- **Firewall**: on by default, with a recommended allowlist of package registries and similar hosts. Add other domains under the repository's **Settings > Copilot > Internet access**. The firewall covers commands the agent runs; it does **not** cover MCP servers or setup steps.
- **Environment**: `.github/workflows/copilot-setup-steps.yml` installs tools before the agent starts. It must be on the **default branch** and contain a single job named **`copilot-setup-steps`**:

```yaml
name: Copilot Setup Steps
on: workflow_dispatch
jobs:
  copilot-setup-steps:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
      - run: npm ci
```

- **Branch rules**: the agent pushes only to `copilot/` branches and opens draft pull requests. The person who asked for the pull request can't approve it, and workflows on its pull requests wait until someone with write access chooses **Approve and run workflows**.
- **Human review**: branch protection or rulesets on `main` still apply, so required reviews and checks stay in force.

## Writing good requirements

Good agent instructions read like a brief for a new colleague:

- **Definition of done**: tests pass, lint is clean, docs updated.
- **Build and test commands**: exactly what to run, such as `npm ci` and `npm test`.
- **Style rules**: naming, error handling, logging.
- **Files never to touch**: for example migrations, `infra/` or licence files.
- **When unsure**: stop and ask in the pull request rather than guess.

## Try it

1. In a test repository, create `.github/copilot-instructions.md` with your build and test commands and one "never touch" rule.
2. Add `.github/agents/docs-writer.agent.md` from the example above.
3. In Copilot Chat or on the repository's Agents tab, pick the docs-writer agent and ask for a small docs change. Check that it changes only `docs/`.
4. Clean up: close the pull request and delete its branch.

## Exam tips

- `applyTo` scopes path-specific instructions; the nearest `AGENTS.md` wins.
- Custom agents live in `.github/agents/*.agent.md` and need a `description`.
- Skills live in `.github/skills/<skill>/SKILL.md` and load only when relevant.
- `copilot-setup-steps.yml`: one job named `copilot-setup-steps`, on the default branch.
- The cloud agent's firewall doesn't cover MCP servers.

## Key terms

- **Agent loop**: plan, act, observe, repeat until done.
- **Custom agent**: a named agent with its own instructions, tools and optional MCP servers.
- **Agent skill**: a folder of instructions and files that an agent loads when a task needs it.
- **Allowlist**: the hosts an agent may reach through its firewall.
