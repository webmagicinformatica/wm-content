# Branch rules for GitHub Copilot: cloud agent branches, reviews, workflow approvals and automatic code review

Your team assigns an issue to Copilot cloud agent at five in the evening. By morning there is a pull request with twelve changed files. Who checked that code before it could reach `main`? Which workflows ran on it, and with what permissions? The answer comes from rules that already exist in your repository, plus a few that apply only to Copilot.

Copilot cloud agent was called Copilot coding agent until 2026, so older pages and exam items may still use that name.

## How the agent writes to your repository

Copilot cloud agent works in its own environment on GitHub. When it changes code, it follows fixed limits:

- It pushes only to a **new branch whose name starts with `copilot/`**, or to the existing pull request branch when you ask it to work on a pull request.
- It can't run `git push` to other branches, so it never writes to `main` directly.
- It opens a **draft pull request**. A person must review it, mark it ready and merge it.
- Its commits are authored by Copilot, with the person who asked as co-author, and they are **signed**. Each commit links to the session log.

So the only route from the agent to `main` is a pull request, and every rule you put on pull requests applies to it.

## Your existing rules still apply

Rulesets and branch protection rules treat the agent's pull requests like anyone else's:

- **Required approvals** still need the agreed number of reviews.
- **Required status checks** must pass before merging.
- **Require signed commits** is satisfied, because the agent signs its commits.
- A ruleset or branch protection rule can also **stop Copilot creating or updating pull requests** on chosen branches, for example `release/*`. Check the current GitHub documentation for the exact setting.

One extra rule protects your approvals: **the person who asked Copilot to create the pull request can't approve it**. If you assign the issue, a second person must give the approving review. This keeps "required approvals" meaningful, because the requester and the reviewer can't be the same person.

## Workflows wait for a person

A pull request from the agent could change a workflow file or add a script that a workflow runs. To stop untrusted code running with your secrets, **GitHub Actions workflows on the agent's pull requests don't run until someone with write access selects "Approve and run workflows"**.

Read the diff first, especially anything under `.github/workflows/`, then approve the run. A repository setting can let these workflows run automatically; only choose that when you accept the risk.

## Automatic Copilot code review

Rulesets have a branch rule called **Automatically request Copilot code review**. You can set it at repository level, at organization level (Settings > Repository > Rulesets) or for an enterprise. It has two options:

- **Review new pushes**: Copilot reviews again when new commits arrive.
- **Review draft pull requests**: Copilot reviews drafts too, which suits agent pull requests because they start as drafts.

Copilot leaves a **Comment** review. It never approves and never requests changes, so it **doesn't count toward required approvals**. Treat it as a second opinion before a human review. Reviews use AI Credits and Actions minutes, so check the current billing documentation.

## Who can use the agent

- An organization owner turns on the **Copilot in the cloud** policy (Settings > Copilot > Cloud) and chooses repository access: all repositories or selected ones. An enterprise policy can override it.
- Only people with a Copilot seat **and write access** can assign work to the agent.

## Worked example: three gates into main

Asha's team protects `main` in octo-app with one ruleset:

| Rule | Setting |
|---|---|
| Target | Default branch |
| Require a pull request | 1 approval |
| Require status checks | `build` and `test` |
| Automatically request Copilot code review | Review new pushes, Review draft pull requests |

Asha assigns an issue to Copilot. The agent pushes `copilot/fix-cart-total` and opens a draft pull request. Copilot code review comments on a missing null check. The pull request then passes three gates:

1. **Workflow approval**: Ravi, who has write access, reads the diff and selects "Approve and run workflows". `build` and `test` run.
2. **Human review**: Asha can't approve, because she asked for the pull request. Ravi approves.
3. **Checks**: both checks pass, so the pull request can merge.

## Try it

1. In a test repository you own, open Settings > Rules > Rulesets > New ruleset > New branch ruleset.
2. Name it `main-protection`, set Enforcement status to Active and add the target "Include default branch".
3. Turn on "Require a pull request before merging" with 1 required approval, and "Automatically request Copilot code review" with "Review draft pull requests".
4. If you have a Copilot plan with the cloud agent, assign a small issue to Copilot and watch the draft pull request, the review comment and the "Approve and run workflows" button.
5. Clean up: delete the ruleset, close the pull request and delete the `copilot/` branch.

## Exam tips

- The agent pushes only to `copilot/` branches and opens draft pull requests; a person merges.
- The requester can't approve the agent's pull request, so a second reviewer is needed.
- Workflows on its pull requests wait for "Approve and run workflows" by someone with write access.
- Copilot code review is a comment review and never satisfies required approvals.
- Access needs the "Copilot in the cloud" policy plus write access to the repository.

## Key terms

- **Copilot cloud agent**: the GitHub Copilot agent that works on issues in its own environment and opens pull requests.
- **Ruleset**: a named set of rules that targets branches or tags by pattern.
- **Comment review**: a review that adds feedback without approving or requesting changes.
- **Approve and run workflows**: the button that lets workflows run on a pull request from an untrusted source.
