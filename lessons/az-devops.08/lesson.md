# Azure Repos: Git repositories, branch policies and pull requests

On a Friday evening someone pushes straight to `main`, the build breaks, and nobody reviewed the change. Branch policies make that impossible: once `main` has a required policy, every change has to arrive through a pull request that meets your rules.

## Azure Repos Git basics

- A project can hold **many Git repositories**. Create one per deployable service or library.
- **Import repository** copies an existing Git repository, with its history, from another host by URL.
- **Forks** copy a repository inside the same organization, so people without write access can still propose changes by pull request.
- Each repository has a **default branch** (usually `main`), which new pull requests target and which policies usually protect.

## Branch policies

Open **Repos > Branches**, select the branch's menu, and choose **Branch policies**. Policies can protect one branch such as `main` or every branch that matches a pattern such as `release/*`.

| Policy | What it does | Key options |
|---|---|---|
| **Require a minimum number of reviewers** | Blocks completion until enough reviewers approve | Allow requestors to approve their own changes; prohibit the most recent pusher from approving; reset votes when new changes are pushed |
| **Check for linked work items** | Requires a linked work item | Required or optional |
| **Check for comment resolution** | All comments must be resolved | Required or optional |
| **Limit merge types** | Restricts how the pull request merges | Basic merge (no fast-forward), squash merge, rebase and fast-forward, rebase with merge commit (semi-linear) |
| **Build validation** | A pipeline must pass on the pull request | Automatic or manual trigger; required or optional; when the result expires; path filters |
| **Status checks** | Another service must post a passing status | Required or optional |
| **Automatically included reviewers** | Adds reviewers when certain paths change | Required or optional; path filter such as `/docs/*` |

Once a branch has a **required** policy, nobody can push to it directly; changes must come through a pull request.

**Build validation** runs the pipeline against the result of merging the pull request into the target branch, so you test what `main` would look like after the merge.

You can also apply policies to many repositories at once: **Project settings > Repositories > Policies** sets **cross-repository policies** on the default branch of every repository, or on a branch pattern, across the project.

The same policies can be scripted with the Azure DevOps CLI extension:

```bash
az devops configure --defaults organization=https://dev.azure.com/my-org project=octo-app
REPO_ID=$(az repos show --repository octo-app --query id -o tsv)

az repos policy approver-count create --repository-id "$REPO_ID" --branch main \
  --minimum-approver-count 2 --creator-vote-counts false --allow-downvotes false \
  --reset-on-source-push true --blocking true --enabled true
```

## Branch security

Policies control how changes merge; **permissions** control who can do what on the branch. On **Branches > Security** for a branch:

- **Contribute**: push to the branch (still subject to policies).
- **Force push (rewrite history, delete branches and tags)**: deny this on shared branches.
- **Bypass policies when completing pull requests**: complete a pull request that hasn't met every policy.
- **Bypass policies when pushing**: push directly despite policies.

Give the bypass permissions to as few people as possible, ideally a small group for emergencies. You can also **lock** a branch to make it read-only for a while, for example during a release.

## The pull request flow

1. Open the pull request as a **draft** while work is in progress. A draft can't be completed and signals that it isn't ready for review.
2. **Publish** it. Required reviewers are added, build validation runs, and comments start.
3. Set **auto-complete**. The pull request completes by itself as soon as every required policy passes.
4. Choose **completion options**: the merge type, **delete the source branch** after merging, and complete linked work items.

## Azure Repos and GitHub

| Azure Repos branch policy | GitHub equivalent |
|---|---|
| Minimum number of reviewers | Required approvals in a branch protection rule or ruleset |
| Build validation and status checks | Required status checks |
| Comment resolution | Require conversation resolution |
| Limit merge types | Allowed merge methods |
| Bypass policies permissions | Bypass list |

## Worked example

On `main`, a team requires two reviewers, prohibits the most recent pusher from approving, resets votes on new pushes, requires linked work items and resolved comments, and allows only squash merges. Build validation runs the `octo-app-ci` pipeline. Changes under `/infra/*` automatically add the platform team as required reviewers. Only a two-person emergency group can bypass policies.

## Try it

1. In a test repository, open **Repos > Branches**, then **Branch policies** for `main`.
2. Require one reviewer, turn on **Check for comment resolution**, and limit merge types to **Squash merge**.
3. Try `git push origin main` with a new commit and read the rejection.
4. Create a branch, push, and open a pull request. Add a comment, resolve it, approve it (if allowed), and complete it with **Delete source branch** selected.
5. Clean up: remove the policies, or delete the test repository.

## Exam tips

- A required branch policy blocks direct pushes; only **Bypass policies when pushing** gets around it.
- **Build validation** tests the merged result before completion.
- **Limit merge types** is where you enforce squash or linear history.
- **Cross-repository policies** in project settings protect many repositories at once.
- Branch policies in Azure Repos map to branch protection rules and rulesets in GitHub.

## Key terms

- **Branch policy**: a rule a pull request must meet before it can complete.
- **Build validation**: a branch policy that requires a pipeline run to pass.
- **Auto-complete**: completes a pull request once all policies pass.
- **Squash merge**: combines a pull request's commits into one commit on the target branch.
