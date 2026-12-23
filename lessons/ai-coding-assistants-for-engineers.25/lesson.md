# Agents in CI: headless runs and GitHub Actions

Your team wants a first review comment on every pull request before a person looks at it, and draft release notes every time you tag a release. Nobody wants to open a terminal and type a prompt for each one. That's a job for a coding agent running **headless**: started by a script or a CI workflow, with no one watching. The hard part isn't starting it. It's giving it just enough permission and no more.

## Non-interactive modes

Most terminal agents have a non-interactive mode: a prompt goes in, the agent works, prints a result and exits.

```bash
claude -p "Summarise the changes on this branch as release notes" --allowedTools "Read,Grep,Glob" --max-turns 5
codex exec "Explain what the failing test in tests/test_pricing.py checks"
copilot --prompt "List the TODO comments in this repository"
```

- **Claude Code**: `claude -p` (print mode). `--allowedTools` limits the tools it may use, and `--max-turns` caps how long it can run.
- **OpenAI Codex CLI**: `codex exec`. It runs in a sandbox (read-only, workspace-write or danger-full-access); choose the narrowest one that does the job.
- **GitHub Copilot CLI**: `copilot --prompt`. Its options for allowing or denying tools are listed in `copilot --help`. Use `--allow-all` or `--yolo` only inside a throwaway sandbox.

Because nobody is there to answer approval prompts, you decide **up front** which tools the agent may use. That list is your main safety control, so keep it as short as the job allows. Flags change between versions: check each tool's documentation before you script against it.

## Where headless agents help

- First-pass **review comments** on pull requests: likely bugs, missing tests, unclear names.
- **Triage**: suggesting labels for new issues.
- **Release notes** drafted from merged pull requests.
- **Lint fixes** on a branch, proposed as a commit for review.
- A **first draft** of anything a person will finish, such as a docs update.

The pattern is the same each time: the agent produces something a person reads before it matters.

## A least-privilege workflow

Some tools publish an official GitHub Action. Here is a workflow that runs Anthropic's `anthropics/claude-code-action` when a pull request is opened, and asks for review comments only:

```yaml
name: AI review
on:
  pull_request:
    types: [opened]

permissions:
  contents: read
  pull-requests: read
  id-token: write

jobs:
  review:
    if: github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 1
      - uses: anthropics/claude-code-action@v1
        with:
          prompt: "Review this pull request for bugs and missing tests. Post your findings as inline comments. Don't change any files."
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          claude_args: '--allowedTools "mcp__github_inline_comment__create_inline_comment" --max-turns 10'
```

What each part does:

- **`on: pull_request` with `types: [opened]`** limits when it runs: once per new pull request, not on every push.
- **`permissions`** sets what the workflow's `GITHUB_TOKEN` can do: here, only read. Anything not listed is not granted. `id-token: write` lets the action request a short-lived identity token, which it exchanges for a token of the **Claude GitHub App**; the comments are posted as that app. So the app must be installed on the repository first. If an agent posts comments with the workflow's own `GITHUB_TOKEN` instead, that token needs `pull-requests: write`, and nothing more.
- **`secrets.ANTHROPIC_API_KEY`** is an encrypted repository secret (**Settings > Secrets and variables > Actions**), referenced by name. Never paste a key into the file.
- **The `if:` line** skips pull requests from forks.
- **`timeout-minutes`** stops a run that goes on too long.
- **`claude_args`** passes command-line options to Claude Code. `--allowedTools` names the only extra tool the agent may use, the one that posts inline review comments, and `--max-turns` caps the run.
- **`@v1`** pins the action to a major version. Many teams pin to a full commit SHA instead, so the code can't change under them. Either way, read what an action does before you add it, and check its documentation for its current inputs and permissions.

To reproduce it, install the Claude GitHub App on the repository and add the secret (running `/install-github-app` inside Claude Code does both), then copy the YAML into `.github/workflows/ai-review.yml`. An API key is billed separately from any chat plan; check the current pricing page.

## Untrusted input: the rule that matters most

Never run an agent with write access on input you don't trust. A pull request from a fork, or an issue written by a stranger, can contain text designed to steer the agent: hidden in a code comment, a README or the issue body. This is **prompt injection**. An agent holding a write token, or a secret, could be tricked into pushing code, changing a workflow or leaking the secret.

| Trusted input | Untrusted input |
|---|---|
| Branches pushed by your team | Pull requests from forks |
| Issues opened by members | Issue text from strangers |
| Write access can be acceptable | Read-only, or don't run the agent |

Practical rules:

- Skip forks, as the `if:` line above does, or run with read-only permissions and no secrets.
- Be very careful with the `pull_request_target` trigger: it runs with the base repository's token and secrets, so it must never check out and act on a fork's code with an agent.
- Require a maintainer to trigger agent runs on outside contributions, for example with a label or a comment.

## Cost and noise

Every run uses credits or API spend, and every comment takes someone's attention.

- Limit **when** it runs: on opened pull requests, on a label, or on a schedule, not on every push.
- Cap **turns** and spend where the tool supports it, and set a timeout.
- **Measure** whether people use the output. A bot comment everyone scrolls past is noise; turn it off or change the prompt.

## Try it

1. In a test repository you own, add the workflow above as `.github/workflows/ai-review.yml`, if you have an Anthropic API key. Otherwise, run `claude -p`, `codex exec` or `copilot --prompt` locally with a read-only prompt such as "list the TODO comments".
2. Install the Claude GitHub App on the test repository and add the key as a repository secret named `ANTHROPIC_API_KEY`.
3. Open a small pull request from a branch in the same repository and read the comment it posts.
4. Clean up: delete the workflow file and the secret when you are done, uninstall the app if you don't need it, and close the pull request.

## Common mistakes

- Leaving out the `permissions` block, so the token gets the repository's default permissions.
- Pasting a key into the workflow file or a plain-text env file.
- Running an agent with write access on every pull request, forks included.
- Using an unpinned action, or one you haven't read.
- Running on every push and paying for comments nobody reads.

## Key terms

- **Headless (non-interactive) run**: an agent started with a prompt that works without approval prompts and exits with a result.
- **`GITHUB_TOKEN`**: the token GitHub Actions creates for each workflow run; its access is set by the `permissions` block.
- **Least privilege**: granting only the permissions a job needs.
- **Prompt injection**: text in the agent's input written to make it ignore its instructions.
- **Pinning**: referring to a fixed version or commit of an action.
