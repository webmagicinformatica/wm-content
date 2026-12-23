# Cloud and background agents: from issue to pull request

It's late on a Friday and your backlog holds a dozen small issues: a missing test, an old dependency, a docs page that still mentions a removed flag. Each one is a short job, but together they take a day. A cloud agent lets you hand some of them to an agent that works on its own, in a hosted environment, and comes back with a pull request for you to review.

## What a cloud agent is

A **cloud agent** (also called a **background agent**) is a coding agent that runs in a hosted environment instead of on your own machine. You give it a task, usually an issue. It gets a fresh copy of the repository, creates its own branch, edits code, runs commands and tests, and opens a pull request, often as a draft while it is still working. You don't watch it work. You review what it produced.

Some examples as of late 2026:

| Tool | How it works |
|---|---|
| GitHub Copilot cloud agent (formerly called coding agent) | On paid Copilot plans. You assign an issue to Copilot (issue assignment is in public preview). It works in a cloud environment, with GitHub Actions as one option, and opens one pull request per task. |
| OpenAI Codex cloud | The hosted version of OpenAI Codex: each task runs in its own cloud environment and can end in a pull request. |
| Grok Build (formerly Cursor) cloud agents | Agents started from Grok Build that run remotely; available on higher plans. |
| Claude Code on the web | Claude Code running in a cloud environment against a GitHub repository, working on a branch you can turn into a pull request. |

Which of these you can use depends on your plan, and some are still in preview. Menus and limits change often, so check each tool's official documentation and plans page before you rely on one.

## The issue is the prompt

An agent working in the background can't stop halfway and ask what you meant. Everything it needs has to be in the issue. A good agent-ready issue has four parts:

- **Context**: what's wrong and why it matters.
- **Files involved**: where the change belongs, so the agent doesn't search the whole repository.
- **Acceptance criteria**: checkable statements that are true when the work is done.
- **How to test**: one command the agent can run.

A worked example for the `shoplite` package:

```markdown
Title: Reject negative unit prices in Line

Context: a CSV import created a line priced -2.50.
Files: shoplite/pricing.py, tests/test_pricing.py

Done when:
- Line raises ValueError if unit_price < 0
- a price of 0 is still allowed

Test with: python -m pytest
```

If you would need a conversation to explain the task to a new teammate, the issue isn't ready for an agent either.

## The agent's environment

Each task starts in a fresh environment, so it has to be prepared:

- **A setup file or script installs dependencies.** When GitHub Copilot cloud agent runs on GitHub Actions, this is a workflow file in your repository, `.github/workflows/copilot-setup-steps.yml`, with a single job named `copilot-setup-steps`, on the default branch. Its other environments, such as the cloud sandbox, are set up differently. OpenAI Codex cloud and Claude Code on the web use a setup script in the environment settings. Check each tool's documentation for the current options.
- **Network access is restricted by design.** Outside hosts are blocked or limited unless you allow them.
- **Secrets are restricted too.** The agent sees only the secrets you deliberately give it, not your normal deployment secrets. This limits the damage if the agent is confused or misled by text it reads.
- **Every step is logged.** The session log shows the commands it ran and why.

## Reviewing the pull request

Treat the agent like a new contributor whose work you haven't seen before. Check:

1. **The diff**: does it do what the issue asked, and nothing else?
2. **The tests**: were tests added or changed? An agent that edits a test to make it pass has not fixed anything.
3. **The CI results**: your normal checks run on the pull request. Some tools hold these runs until a person approves them.
4. **The session log**: did it skip a step, hit an error or guess?

If something is wrong, ask for changes in a pull request comment. With GitHub Copilot cloud agent you mention `@copilot` in the comment, and it pushes new commits to the same pull request.

## Branch protections still apply

The agent works on its own branch and opens a pull request; it never merges itself. Your branch protections, rulesets, required status checks and required reviews apply to its pull request exactly as they do to anyone else's. That is the point: the human review step is where you catch a wrong guess before it reaches `main`.

## Good fits and poor fits

| Good fit | Poor fit |
|---|---|
| Small, well-defined issues | Vague or open-ended goals |
| Adding test coverage | Changes across many modules |
| Dependency bumps | Architecture decisions |
| Docs fixes | Work that needs a conversation to understand |

## Try it

1. In your own repository, open **Issues > New issue** and write an issue in the four-part format above for a small, real task.
2. Read it as if you were a new teammate. Could you finish it without asking a question? Add whatever is missing.
3. If your plan includes a cloud agent, assign the issue to it, then review its pull request using the four checks above. If it doesn't, keep the issue as a template for your team.
4. Clean up: close the issue, and close or merge the pull request and delete its branch if you created one.

## Common mistakes

- Assigning a one-line issue such as "fix the totals" and expecting a useful pull request.
- Giving the agent's environment broad network access or production secrets "to make it work".
- Approving because CI is green without reading the diff and the session log.
- Handing over cross-cutting or unclear work, then spending longer reviewing than doing it yourself.

## Key terms

- **Cloud agent / background agent**: a coding agent that runs in a hosted environment and returns its work as a pull request.
- **Acceptance criteria**: checkable statements that define when an issue is done.
- **Setup steps**: the file or script that prepares the agent's environment before it starts.
- **Session log**: the record of the commands an agent ran and the reasons it gave.
- **Branch protection**: repository rules, such as required reviews and status checks, that every pull request must meet before it merges.
