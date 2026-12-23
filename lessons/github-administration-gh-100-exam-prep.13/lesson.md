# Standards for workflows, reviews and releases

A bug reaches production. The post-mortem finds that the change was approved, then three more commits were pushed after the approval, a failing check was ignored, and the release tag was moved by hand. Each team had a review process. None of them had the same one. A written standard for reviews, workflows and releases, implemented with GitHub settings, closes those gaps for every repository at once.

## Review standards

Reviews are enforced with a ruleset on the default branch (or classic branch protection). The rule **Require a pull request before merging** has the options a review standard needs:

- **Required approvals**: the number of approving reviews, for example one, or two for critical services.
- **Require review from Code Owners**: someone listed in `CODEOWNERS` for the changed paths must approve.
- **Dismiss stale pull request approvals when new commits are pushed**: an approval applies to the code that was reviewed, not to what came after.
- **Require conversation resolution before merging**: every review comment thread must be resolved.

## Workflow standards

- **Required status checks**: named checks, such as tests and linting, must pass before merging. At organization level, a ruleset can also require a workflow from a central repository to pass, so a shared check is mandatory everywhere.
- **Shared reusable workflows**: teams call one maintained CI workflow with `workflow_call` instead of copying YAML.
- **Pinned actions**: refer to third-party actions by full commit SHA, so a moved tag cannot change the code you run. An Actions policy can require SHA pinning.
- **Least-privilege permissions**: set the default `GITHUB_TOKEN` permissions to read-only, and give each workflow or job only the `permissions` it needs.

## Release standards

- **Semantic version tags** such as `v2.4.1`: major for breaking changes, minor for new features, patch for fixes.
- **Tag rulesets**: a ruleset that targets tags such as `v*` and restricts who can create, update or delete them, so a release tag cannot be moved or removed.
- **GitHub Releases** with release notes, which GitHub can generate from merged pull requests.
- **Protected environments** for deployment, such as `production`, with required reviewers and rules on which branches or tags can deploy.

## Merge methods

A repository can allow merge commits, squash merging and rebase merging (Settings > General > Pull Requests), and rulesets can restrict the allowed methods. Choose one consistent method per repository, or across the organization. Squash merging, for example, gives one commit per pull request on the default branch, which makes history easy to read and changes easy to revert. Mixing methods makes history harder to follow and to audit.

## Worked example: a release workflow

This workflow runs when a version tag is pushed, has only the permission it needs, waits for the `production` environment's reviewers, then creates a release with generated notes.

```yaml
on:
  push:
    tags: ['v*']

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - run: gh release create "$GITHUB_REF_NAME" --repo "$GITHUB_REPOSITORY" --generate-notes
        env:
          GH_TOKEN: ${{ github.token }}
```

`contents: write` is the permission that creating a release needs; nothing else is granted. The tag ruleset decides who can push the `v*` tag that starts it.

## Measuring compliance

- **Rule insights** show each ruleset's results: which pushes and merges passed, failed or bypassed the rules, and who bypassed them.
- **Security overview** shows which repositories have security features on and how many alerts are open.
- **The audit log** records ruleset changes, bypasses and changes to Actions settings, so you can prove when a rule was in force.

## A sample one-page standard

| Standard | Implemented by |
|---|---|
| Every change to the default branch goes through a pull request with one approval | Ruleset: Require a pull request, 1 approval |
| Code owners approve changes to their paths; new pushes need a fresh review | Ruleset: Code Owners review, dismiss stale approvals |
| CI must pass and all review threads are resolved | Ruleset: required status checks, conversation resolution |
| Workflows use read-only tokens and SHA-pinned actions | Actions settings: workflow permissions, SHA pinning policy |
| Releases use `vMAJOR.MINOR.PATCH` tags that nobody can move | Tag ruleset on `v*` |
| Production deploys need approval | `production` environment with required reviewers |

Each line names the setting that enforces it, so an auditor can check the setting rather than ask people.

## Try it

1. In a repository you own, open **Settings > Rules > Rulesets > New ruleset > New tag ruleset**.
2. Name it `release-tags`, set enforcement to **Active**, add the target `v*`, and select **Restrict updates** and **Restrict deletions**.
3. Create a tag `v0.1.0`, then try to delete it with `git push origin :refs/tags/v0.1.0` and read the refusal.
4. Clean up: delete the ruleset, then the tag.

## Exam tips

- "Dismiss stale approvals" plus "Require review from Code Owners" is the answer when approvals must cover the final code and the right owners.
- Protect release tags with a **tag ruleset**, not with branch protection.
- Required workflows across many repositories come from an **organization ruleset** that requires a workflow to pass.
- Rule insights, security overview and the audit log are how you measure compliance with a standard.

## Key terms

- **Tag ruleset**: a ruleset that targets tags and controls who can create, update or delete them.
- **Stale approval**: an approval given before newer commits were pushed.
- **Protected environment**: a deployment target with required reviewers or branch and tag rules.
- **Rule insights**: the view of ruleset outcomes for pushes and merges.
