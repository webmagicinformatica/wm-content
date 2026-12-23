# Rulesets at scale: organization and enterprise rulesets, custom properties and bypass

Your organization has 300 repositories. Forty of them handle card payments, and the compliance team says each of their default branches must require a reviewed pull request. You could open forty repositories and create forty rulesets. Then a forty-first payments repository appears next month, and nobody remembers to protect it. Rulesets at the organization and enterprise level, targeted by custom properties, solve this: you write the rules once and they follow the repositories that need them.

## One ruleset, many repositories

A **ruleset** is a named list of rules, such as "require a pull request" or "block force pushes", with a target and an enforcement status. You have seen repository rulesets. The same rulesets can be created higher up:

| Level | Who creates it | Reaches | Availability |
|---|---|---|---|
| Repository ruleset | Repository admins | One repository | Free (public repositories), Pro, Team and Enterprise plans |
| Organization ruleset | Organization owners | Chosen repositories in the organization | GitHub Team and GitHub Enterprise plans |
| Enterprise ruleset | Enterprise owners | Repositories across organizations | GitHub Enterprise Cloud |

Plan availability changes, so check the current documentation before you depend on a level. Anyone with read access to a repository can see which rulesets apply to it, which helps developers and auditors.

## Targeting repositories and branches

An organization ruleset has two targets:

1. **Which repositories**: all repositories, repositories whose names match a pattern (for example `payments-*`), or repositories with a **custom property** value (for example `compliance` is `pci`). You can also exclude repositories.
2. **Which branches or tags**: the default branch, all branches, or name patterns such as `release/**/*`. Patterns use `fnmatch` syntax.

Targeting by property is what makes rulesets scale. The ruleset says "every repository where `compliance` is `pci`", and any repository that gets that property is covered at once.

## Custom properties

**Custom properties** are metadata that organization owners define for repositories:

- An owner (or someone with the custom properties permission) defines the property and its type, for example a single-select `compliance` with values `pci` and `none`, or `tier` with `critical` and `standard`.
- The value is set per repository, in the repository's settings or by the owner in bulk.
- Properties can be used to target rulesets and to filter the organization's repository list.
- A property on a public repository is visible to anyone; on a private repository, to people with read access.

Custom properties are available on all organization plans, so you can define them even where organization rulesets are not offered.

## Push rulesets

Branch and tag rulesets protect named refs. **Push rulesets** look at the content of every push instead, whatever the branch:

- block changes to certain **file paths** (for example `.github/workflows/**`),
- block certain **file extensions** (for example `.exe`),
- block files over a **size** limit,
- block **file paths** longer than a set length.

Push rules apply to the repository and its entire fork network. They are offered for private and internal repositories on paid plans (GitHub Team, and GitHub Enterprise Cloud); check the current documentation.

## Bypass lists, evaluate mode and rule insights

A **bypass list** names who may skip the rules: repository roles (such as admin), teams, and GitHub Apps. Keep it short. A release automation app or a small break-glass team is reasonable; "all admins" usually is not.

Each ruleset has an **enforcement status**:

- **Active**: rules are enforced.
- **Evaluate**: rules are not enforced, but every action is checked and recorded, so you can see what would have been blocked. Evaluate mode is a GitHub Enterprise feature.
- **Disabled**: nothing is enforced or recorded.

**Rule insights** (repository or organization **Settings > Rules > Insights**) lists actions that passed, failed or were bypassed, with filters for ruleset, branch, actor and time. In evaluate mode it shows what would have failed. The same data is available from the rule suites REST API.

The safe rollout is: create the ruleset in **Evaluate**, read rule insights for a week or two, fix what would break, then switch to **Active**.

## How rules layer

Rulesets have no priority order. When several rulesets, and classic branch protection rules, target the same branch, **all of their rules apply**, and where the same rule appears with different settings, **the most restrictive version wins**. If a repository ruleset asks for one approval, an organization ruleset asks for two and a branch protection rule asks for three, the branch needs three.

So an organization ruleset sets a floor that repository admins can add to but cannot weaken.

## Worked example

1. The organization owner defines a custom property `compliance` with values `pci` and `none`, and sets `pci` on the forty payments repositories.
2. She creates an organization ruleset `pci-main` targeting repositories where `compliance` is `pci`, and their default branch.
3. Rules: require a pull request with two approvals, require status checks, block force pushes and deletions.
4. Bypass list: the release automation GitHub App only.
5. Enforcement: **Evaluate** for two weeks. Rule insights shows that a nightly script pushes straight to `main`; the team moves it to a pull request.
6. She switches the ruleset to **Active**. When a new payments repository gets `compliance: pci`, it is protected immediately.

## Try it

In your free organization:

1. Open **Settings > Repository > Custom properties** (the exact location may differ) and create a single-select property `tier` with values `critical` and `standard`.
2. Set `tier` to `critical` on one public repository.
3. Open **Settings > Rules > Rulesets** in the organization and see whether organization rulesets are offered on your plan. If not, create a repository ruleset on that repository instead, targeting the default branch and blocking force pushes.
4. Clean up: delete the ruleset and the property if you do not need them.

## Exam tips

- Target rulesets by custom property so new repositories are covered automatically.
- Evaluate mode plus rule insights lets you see the effect before enforcing.
- Push rulesets block file paths, extensions and sizes on every push, not on named branches.
- Bypass lists can name roles, teams and GitHub Apps; keep them short.
- Rulesets and branch protection layer: all rules apply and the most restrictive wins.

## Key terms

- **Organization ruleset**: a ruleset that targets many repositories in an organization.
- **Custom property**: repository metadata defined by organization owners.
- **Push ruleset**: rules that check the files in every push.
- **Bypass list**: the roles, teams and apps allowed to skip a ruleset.
- **Evaluate mode**: a status that records rule results without enforcing them.
- **Rule insights**: the page that lists passed, failed and bypassed actions.
