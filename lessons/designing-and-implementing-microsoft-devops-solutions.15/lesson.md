# GitHub Agentic Workflows: designing and running AI agents in GitHub Actions

Every morning someone on your team reads the new issues, labels them and asks reporters for missing details. It is useful work, but it follows the same judgement every day. A normal GitHub Actions workflow can't do it, because the decision needs reading and reasoning. GitHub Agentic Workflows let you describe that job in plain English and have an AI agent run it inside GitHub Actions, with guardrails that stop the agent from writing anything you didn't allow.

## What an agentic workflow is

An agentic workflow is a Markdown file in `.github/workflows`. It has two parts:

- **YAML frontmatter** between `---` lines: the trigger, permissions, engine, tools, network access and allowed outputs.
- **A Markdown body**: natural-language instructions for the agent, such as "Read the new issue and add one label".

The `gh aw` extension for the GitHub CLI compiles the Markdown file into a standard GitHub Actions workflow with the extension `.lock.yml`. Actions runs the lock file. It contains the resolved settings and actions pinned to commit SHAs, and a coding agent runs your instructions inside one of its jobs.

GitHub Agentic Workflows became generally available on github.com in October 2026. The project is open source, from GitHub Next.

## The frontmatter

| Field | What it sets |
|---|---|
| `on` | Triggers: `issues`, `schedule` (for example `daily`), `workflow_dispatch`, slash commands and more |
| `permissions` | The agent job's token scopes; read-only by default |
| `engine` | The coding agent, for example `copilot` (the default) |
| `tools` | What the agent may use, such as the GitHub tools, bash or MCP servers |
| `network` | An allowlist of domains the agent may reach |
| `safe-outputs` | The only writes the workflow may make |

Engines other than Copilot, such as Claude and Codex, read their own API key from a repository secret.

## Safe outputs

The agent job can't write to GitHub. It can only propose outputs that you declared in `safe-outputs`, for example:

- `create-issue` and `add-comment`
- `add-labels`, limited to a list you allow
- `create-pull-request`

A separate job with its own narrow permissions reads the proposals and applies them. Pull requests that the agent proposes are never merged automatically, so a person still reviews code changes.

## Guardrails

- **Sandbox**: the agent runs read-only in a container inside the Actions runner.
- **Agent Workflow Firewall**: blocks outbound traffic except to the domains in `network`.
- **Threat detection**: a job between the agent and the safe-output jobs checks the proposals for prompt injection, leaked secrets and malicious changes before anything is written.
- **Strict mode**: on by default; it enforces safer settings when you compile.
- **Secrets** are not passed to the agent automatically.

## The loop

1. Install the extension: `gh extension install github/gh-aw`.
2. Write `.github/workflows/issue-triage.md`.
3. Run `gh aw compile` to create `issue-triage.lock.yml`.
4. Commit both files to the default branch.
5. Trigger it: open an issue, wait for the schedule, or use `gh aw run` for a manually triggered workflow.
6. Read the results with `gh aw logs` and `gh aw audit`.

When you change the frontmatter, compile again. Edits to the Markdown body take effect on the next run.

## Worked example: issue triage

```markdown
---
on:
  issues:
    types: [opened]
permissions:
  contents: read
  issues: read
engine: copilot
tools:
  github:
    toolsets: [issues]
safe-outputs:
  add-labels:
    allowed: [bug, question, enhancement]
  add-comment:
timeout-minutes: 10
---

# Triage new issues

Read the new issue. Add one label: bug, question or enhancement.
Then post a short comment that summarises the issue and asks for
any missing steps to reproduce.
```

When someone opens an issue, the agent job reads it with read-only access and proposes a label and a comment. Threat detection checks the proposals. Then the safe-output jobs, which have write permission for issues, add the label and post the comment. If the agent proposed a label outside the allowed list, it would not be applied.

## Good uses

- Issue triage and labelling
- Daily status reports as an issue or discussion
- Investigating CI failures and proposing a fix as a pull request
- Keeping documentation in step with code changes

Keep deterministic jobs, such as builds, tests and deployments, in ordinary workflows. Use an agent where the task needs judgement.

## Cost and limits

GitHub Agentic Workflows themselves are free. You pay for Actions minutes plus inference: AI Credits for the Copilot engine, or your provider's bill for other engines. The Copilot engine needs a Copilot licence. Bound each run with `timeout-minutes` and `max-ai-credits`; check the current documentation for the defaults and for `gh aw forecast`, which estimates cost.

## Try it

1. In a test repository, run `gh extension install github/gh-aw`.
2. Save the example above as `.github/workflows/issue-triage.md` and run `gh aw compile`. If the Copilot engine needs a token, run `gh aw secrets bootstrap` or follow the setup documentation.
3. Commit both files to the default branch, then open a test issue.
4. Watch the run in the Actions tab and check the label and comment.
5. Clean up: close the test issue, and delete both workflow files if you don't want to keep them.

## Exam tips

- You edit the `.md` file; Actions runs the compiled `.lock.yml`. Recompile after frontmatter changes.
- The agent job is read-only; writes happen only through declared safe outputs in separate jobs.
- The firewall and `network` allowlist control egress; threat detection checks outputs before writes.
- The default engine is Copilot; other engines need their own API key secrets.
- `timeout-minutes` and `max-ai-credits` bound runtime and cost.

## Key terms

- **Agentic workflow**: a Markdown workflow that an AI agent runs in GitHub Actions.
- **Lock file**: the compiled `.lock.yml` workflow that Actions runs.
- **Safe output**: a declared write, such as a comment, applied by a separate permissioned job.
- **Agent Workflow Firewall**: the egress filter around the agent.
- **Engine**: the coding agent that runs the instructions.
