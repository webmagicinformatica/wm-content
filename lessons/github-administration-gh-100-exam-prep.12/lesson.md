# Recommending standards for developer processes

An engineer moves from the payments team to the platform team and spends her first week asking basic questions. Where is the README? Who reviews pull requests? Why does this repository have no security policy? Every team has invented its own way of working. Standards fix this, but standards that block people get worked around. As an administrator, you recommend standards and roll them out so that the easy path is also the right one.

## Why standards matter

- **Onboarding**: a new person finds the same files and the same process in every repository.
- **Security**: every repository has a security policy, code owners and protected branches.
- **Auditability**: when an auditor asks how changes are reviewed, one answer covers the whole organization.
- **Moving between teams**: people can change teams without relearning how to ship.

## What a repository standard covers

| Standard | What it means | GitHub feature |
|---|---|---|
| Naming | A predictable pattern, for example `team-service` | Documented convention, custom properties for team and tier |
| README | What it is, how to run it, who owns it | Repository templates |
| CODEOWNERS | Who must review which paths | `CODEOWNERS` file in each repository |
| SECURITY.md | How to report a vulnerability | Organization default from the `.github` repository |
| Licence | Terms for code that leaves the company | A `LICENSE` file in each repository |
| Classification | Business tier, data sensitivity | Custom properties, used by rulesets |

Custom properties are set by organization owners and attached to each repository. Rulesets and searches can then target repositories by property, for example every repository where `tier` is `critical`.

## Document, default, enforce

Think of standards as a ladder with three rungs. Start at the bottom and climb only as far as each standard needs.

1. **Document.** Write the standard down in one place, with the reason for each line. A standard nobody can find is not a standard.
2. **Default.** Make the right thing happen without anyone thinking about it:
   - **Community health files** in the organization's public `.github` repository, such as `CONTRIBUTING.md`, `SECURITY.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`, and issue and pull request templates. Any repository without its own file uses the organization's default. A `LICENSE` cannot be a default; it must live in each repository.
   - **Repository templates**: a repository marked as a template (Settings > General > Template repository) that new repositories copy, with README, CODEOWNERS and CI already in place.
   - **Workflow templates** in the `.github` repository's `workflow-templates` folder, so teams start from approved workflows.
3. **Enforce.** Use rulesets and policies only for what really matters, such as pull request reviews and required checks on the default branch, or blocking force pushes. Document every exception and the reason for it, for example a bypass for a release bot.

Defaults come first because they cost teams nothing. Enforcement comes last because it can stop work when it is wrong, so test it in evaluate mode (available on GitHub Enterprise Cloud) before you make a ruleset active.

## InnerSource

InnerSource means using open source practices inside the company. Teams publish shared libraries, actions and templates in internal or organization-visible repositories, with a README, a CONTRIBUTING guide and clear code owners. Other teams can then reuse them and send pull requests instead of copying code. Your standards make this possible: when every repository looks the same, contributing to another team's code is easy.

## Getting buy-in

A standard announced by email and enforced the next day causes resentment. A better rollout:

- **Pilot** with one willing team and adjust the standard from their feedback.
- **Document** the standard and the reasons in a handbook repository that everyone can read.
- **Office hours** where teams bring questions and edge cases.
- **Measure adoption**: how many repositories were created from the template, how many have CODEOWNERS, how many pass the ruleset in rule insights.

## Worked example

An organization wants every service to have an owner, a security policy and reviewed changes.

- Document: a one-page standard in the handbook repository.
- Default: `SECURITY.md` and a pull request template in the `.github` repository; a `service-template` repository with a README, CODEOWNERS and a CI workflow.
- Enforce: an organization ruleset targeting repositories with the custom property `tier` set to `critical`, requiring one approval on the default branch.

Teams that create a service from the template meet the standard on day one. The ruleset only adds a check where the risk is highest.

## Try it

1. In an organization you own, create a public repository named `.github` with a `SECURITY.md` file.
2. Open the Security tab of another repository that has no `SECURITY.md` and confirm it shows the organization's policy.
3. Clean up: delete the `.github` repository if you do not want to keep the default.

## Exam tips

- Organization defaults for community health files live in a **public** repository named `.github`; a repository's own file overrides the default.
- `LICENSE` cannot be an organization default; CODEOWNERS belongs in each repository or comes from a repository template.
- Prefer defaults (templates, community health files) before enforcement (rulesets, policies) when a question asks how to roll out a standard with little friction.
- Custom properties let rulesets target classes of repositories instead of lists of names.

## Key terms

- **Community health file**: a file such as `CONTRIBUTING.md` or `SECURITY.md` that explains how to take part in a project.
- **Repository template**: a repository that new repositories can be created from, copying its files.
- **InnerSource**: applying open source collaboration practices inside a company.
- **Custom property**: a labelled value attached to a repository, usable by rulesets and searches.
