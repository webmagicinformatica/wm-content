# Organization roles: owners, members, moderators, billing managers, security managers and custom roles

Your finance lead needs to update the company card on GitHub. Your security team wants to see every alert. A contractor needs one repository for three months. The quick answer is often "make them an owner", and that is the answer that causes trouble later. GitHub has a role for each of these jobs, and picking the right one keeps access small and easy to explain.

## Why organization roles matter

An organization role decides what a person can do to the organization itself: its settings, billing, teams, apps and, for some roles, all of its repositories at once. Repository roles, such as read or write on one repository, are a separate layer. Organization roles can be given to a person or to a team, and a person can hold several of them.

The aim is least privilege: give each person the smallest role that lets them do their job, and keep full control in very few hands.

## Owners and members

- **Owner**: complete administrative access to the organization, including admin access to every repository it owns. GitHub's guidance is to limit this role, but to no fewer than two people, so the organization never depends on one account.
- **Member**: the default, non-administrative role. By default, members can create repositories and projects; owners can restrict this with member privileges.

When you invite someone, you choose owner or member (or billing manager). Other roles are added to people who are already in the organization.

## Roles for specific jobs

| Role | What it grants | What it does not grant |
|---|---|---|
| Billing manager | View and manage billing settings such as payment information; receives billing receipts | No access to repositories; not shown in the member list; does not use a paid license |
| Moderator | Block and unblock non-member contributors, set interaction limits, hide comments in public repositories | No extra repository access: a moderator with read stays at read |
| Security manager | View security alerts and manage security feature settings across the organization, plus read access to all repositories | No write or admin access to code |

Billing managers and moderators are features of GitHub.com organizations (Free, Team and Enterprise Cloud). An organization can have up to 10 moderator assignments; if you need more people, put them in a team and assign the team. In an organization that belongs to an enterprise account, billing managers are managed at the enterprise level instead.

The security manager role is the usual answer when a security team must see and act on alerts everywhere without becoming owners.

## Pre-defined organization roles

Beyond these, GitHub offers pre-defined roles on the organization's **Organization roles** page. Some manage parts of the organization:

- **CI/CD admin**: manages Actions policies, runners, runner groups, hosted compute network configurations, secrets, variables and usage metrics.
- **App manager**: manages the GitHub App registrations owned by the organization. It does not let the person install or uninstall apps.

Others grant one repository role on every repository in the organization, current and future:

- **All-repository read**, **triage**, **write**, **maintain** and **admin**.

These are useful for groups such as an internal audit team (all-repository read) or a platform team that must maintain every repository. Which pre-defined roles your organization shows depends on the plan, so check the current documentation.

To see what a role grants, open **Settings**, then in the **Access** section of the sidebar choose **Organization roles > Role management**, and expand the role. To give a role, choose **Role assignments > New role assignment**, pick a user or team, and pick the role. You assign one role at a time.

## Custom organization roles

When no pre-defined role fits, GitHub Enterprise Cloud lets you build a **custom organization role** (also available on GitHub Enterprise Server). You choose:

1. **Organization permissions**, for example "View organization audit log". On their own these grant no repository access.
2. Optionally, a **base repository role** (read, triage, write, maintain or admin) that applies to all current and future repositories.
3. Optionally, extra repository permissions, but only after choosing a base role.

There is a limit on how many custom roles an organization can have, and enterprise owners can also create roles for organizations to use; check the current documentation for the number. If you need access to a few repositories only, a custom repository role is the better tool.

## Outside collaborators

An **outside collaborator** has access to one or more of the organization's repositories without being a member. It suits consultants and temporary staff. An outside collaborator on a private repository uses a license. In an enterprise with Enterprise Managed Users, the same idea is called a repository collaborator.

By default, anyone with admin access to a repository can invite outside collaborators. On GitHub Enterprise Cloud, owners can restrict this to organization owners only under **Settings > Member privileges**, and enterprise owners can enforce the same rule for every organization.

## Worked example

A company has one organization and five requests:

1. The finance lead must update payment details: **billing manager**.
2. The application security team must see and triage alerts in every repository: the **security manager** role, assigned to their team.
3. The platform team runs the runners and Actions settings: **CI/CD admin**.
4. Two community volunteers must hide spam on public repositories: **moderator**.
5. An auditor must read the audit log and nothing else: a **custom organization role** with "View organization audit log" (GitHub Enterprise Cloud).

Only two people stay owners.

## Try it

This works in a free organization you own.

1. Open your organization's **Settings**, then **Organization roles > Role management**, and expand two roles to read their permissions.
2. Create a team called `security-team` (**Teams > New team**) and add yourself.
3. Open **Role assignments > New role assignment**, choose `security-team`, and assign the **Security manager** role if your plan offers it.
4. Open **Settings > Member privileges** and find the outside collaborator setting. Note whether your plan lets you change it.
5. Clean up: remove the role assignment and delete the `security-team` team.

## Exam tips

- Billing manager is the answer for "billing only": no repository access and no paid license.
- Security manager gives read access to all repositories plus security alert and setting management, without making someone an owner.
- Moderators block users, set interaction limits and hide comments; they gain no repository access.
- Custom organization roles need GitHub Enterprise Cloud (or Server); a role can add a base repository role across all repositories.
- Keep at least two owners, but as few as possible.

## Key terms

- **Organization role**: a set of permissions over the organization, given to a person or team.
- **Pre-defined role**: a role GitHub provides, such as CI/CD admin or all-repository read.
- **Custom organization role**: a role you build from organization permissions and an optional base repository role.
- **Outside collaborator**: a person with repository access who is not an organization member.
- **Least privilege**: giving only the access a job needs.
