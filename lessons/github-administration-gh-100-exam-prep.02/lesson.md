# Your practice environment: a free organization, a trial enterprise and what needs a server

You have read the study guide, and the first objective you want to practise is "configure organization roles". Then you stop: do you need a company enterprise account for that? Usually not. Most of what a GitHub administrator does can be practised in a free organization you create yourself. A few objectives need GitHub Enterprise Cloud, and a few more need a GitHub Enterprise Server instance. This page sorts them into those three places so you know where each skill can be practised.

## A simulator and a real aircraft

Pilots do most of their training in a flight simulator and fly the real aircraft only for what a simulator cannot show. Your practice works the same way:

- **The simulator** is a free organization you own. It is safe, free and always available.
- **The real aircraft** is an Enterprise Cloud trial or a server instance, used only for the objectives that need them.
- **The manual** is the documentation and the screens shown in the lessons, for the few things you cannot reach at all.

## Place 1: a free personal account and a free organization

Create a free organization from your personal account and you are its owner. That alone lets you practise a large part of the exam:

- teams, nested teams, repository roles, base permissions and outside collaborators
- organization member privileges and repository rulesets
- repository security features on **public** repositories: secret scanning, push protection, code scanning with CodeQL, the dependency graph and Dependabot
- security configurations applied across the organization's repositories
- GitHub Actions policies, workflow permissions, retention settings and reusable workflows
- self-hosted runners registered at organization level
- Actions secrets and variables at organization, repository and environment level
- fine-grained personal access token policies, GitHub Apps and OAuth app restrictions
- the organization audit log, its search qualifiers and exports

Why public repositories? GitHub makes most security features free on public repositories. On private and internal repositories the same features need the paid GitHub Secret Protection and GitHub Code Security products. A public practice repository with nothing real in it gives you the full feature set at no cost.

## Place 2: a GitHub Enterprise Cloud trial

Some objectives only exist on an enterprise account. GitHub Enterprise Cloud offers a free trial. At the time of writing it runs for 30 days and needs no payment method, but terms change, so check the current trial terms before you start. A trial is where you can see:

- the enterprise account itself and enterprise policies that apply to every organization
- SAML single sign-on configured at organization or enterprise level
- audit log streaming and the audit log REST API
- custom organization roles
- enterprise teams
- the settings pages for Azure private networking for GitHub-hosted runners. Running it needs larger runners, which a trial does not include, and your own Azure subscription, so learn it from the documentation and the lesson screens

Some products are not part of a trial, for example GitHub Codespaces, Copilot and GitHub Connect. Plan your trial: list the objectives you want to try, then start it, so the trial period is not wasted.

### Enterprise Managed Users and data residency

Enterprise Managed Users (EMU) and GitHub Enterprise Cloud with data residency on GHE.com are separate kinds of enterprise. You choose the type when the enterprise is created, and an EMU enterprise needs an identity provider set up before its members can sign in. You cannot move an existing organization into one. For most learners, the practical way to learn them is from the screens and the documentation, which the lessons walk through.

## Place 3: GitHub Enterprise Server

GitHub Enterprise Server (GHES) is a virtual appliance that a company installs and runs itself. Tasks that only exist there include:

- the Management Console, where an administrator sets authentication, email and other instance settings
- the administrative shell and its `ghe-` command-line utilities
- support bundles that you upload to GitHub Support
- backups, upgrades and high availability replicas

GitHub offers a free 45-day server trial on request, but you need a virtual machine with enough resources to install it on and the time to set it up, so the lessons show these tasks and explain each command instead. Check the current trial terms if you want to try one.

## The three places at a glance

| Objective | Free organization | Enterprise Cloud trial | Enterprise Server |
|---|---|---|---|
| Teams, repository roles, rulesets | Yes | Yes | Yes |
| Security features on public repositories | Yes | Yes | Need GitHub Secret Protection or GitHub Code Security licenses |
| Actions policies, runners, secrets | Yes | Yes | Yes |
| Enterprise policies, SAML SSO | No | Yes | Server has its own settings |
| Audit log streaming and API, custom organization roles, enterprise teams | No | Yes | Yes, on recent releases |
| Management Console, support bundles, `ghe-` commands | No | No | Yes |

## Good habits for a lab organization

- **A clear name**, such as `<your-handle>-admin-lab`, so nobody mistakes it for a real team.
- **Two-factor authentication (2FA)** on your personal account. You will soon require it for the organization, and owners should lead by example.
- **Public practice repositories** with nothing real in them: no customer data, no real secrets, no company code.
- **Notes as you go**: what you changed and why. The audit log will show it too, which is useful practice later.

## Your command-line fallback: `gh` in a Codespace

Every lab gives a GitHub CLI (`gh`) fallback for checking what the web pages show. A Codespace is a cloud development environment that already has `gh` installed and signed in as you. Codespaces use your personal free quota, so always stop a Codespace when you finish.

```bash
gh auth status
gh api orgs/my-org --jq '.plan.name'
```

The first command shows which account you are signed in as. The second reads your organization's plan name from the REST API.

## Try it

1. Sign in to github.com and check that 2FA is on under **Settings > Password and authentication**.
2. Open the GH-100 study guide and copy ten objectives into a list.
3. Next to each, write where you will practise it: free organization, Enterprise Cloud trial, or server (read and watch only).
4. Open the Enterprise Cloud trial page and note the current trial terms, without starting it.
5. Nothing is created in these steps, so there is nothing to clean up.

## Common mistakes

- Starting the Enterprise Cloud trial on day one and letting it expire before reaching the enterprise topics.
- Using private repositories for security practice and finding that features need a paid product.
- Putting real code or real secrets in a practice organization.
- Leaving a Codespace running and using up the free quota.
- Assuming an Enterprise Cloud feature exists on Enterprise Server, or the other way round.

## Key terms

- **Free organization**: an organization on GitHub Free that you own and administer.
- **Enterprise Cloud trial**: a time-limited free enterprise account on GitHub Enterprise Cloud.
- **Enterprise Managed Users (EMU)**: an enterprise whose accounts are created and controlled by the company's identity provider.
- **GHE.com**: the home of GitHub Enterprise Cloud with data residency.
- **Management Console**: the settings interface of a GitHub Enterprise Server instance.
- **Codespace**: a cloud development environment with the GitHub CLI ready to use.
