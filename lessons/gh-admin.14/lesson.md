# Enterprise and organization policies: what you can enforce and where

A developer messages you: "Why can't I fork our private repository? My colleague in the other organization can." Both organizations belong to the same enterprise. One of them has forking turned off, and the developer cannot see why. Policies are how GitHub administrators decide what people may do, and knowing which level sets each one is how you answer "why can't I".

## Two levels of policy

GitHub settings that govern behaviour live at two levels:

- **Enterprise policies**, set by enterprise owners on the enterprise account's **Policies** pages. They apply to every organization in the enterprise. Enterprise accounts exist on GitHub Enterprise Cloud and GitHub Enterprise Server.
- **Organization settings**, set by organization owners, mostly on **Settings > Member privileges**. They apply to one organization.

For most policies, an enterprise owner has two kinds of choice:

| Enterprise choice | What happens in each organization |
|---|---|
| Enforce a value (for example "Disabled") | The setting is fixed. Organization owners see it greyed out, with a note that the enterprise manages it |
| **No policy** | Organization owners choose the setting for their own organization |

So the enterprise wins whenever it enforces something. Where it chooses "No policy", the organization decides. For some settings, such as forking, the enterprise can also set limits that an organization can tighten but not loosen.

## Repository and member policy areas

These appear as enterprise policies and as organization member privileges:

| Area | What you control |
|---|---|
| Base permissions | The role every member gets on every repository: none, read, write or admin |
| Repository creation | Whether members can create repositories, and which visibilities |
| Repository forking | Whether private (and, in enterprises, internal) repositories can be forked, and where to |
| Visibility changes | Whether repository admins can change a repository between private and public |
| Deletion and transfer | Whether repository admins can delete or transfer repositories, or only owners |
| Outside collaborator invitations | Whether repository admins can invite outside collaborators, or only owners |
| Deploy keys | Whether deploy keys can be created; new organizations disallow them by default, and disabling them also disables existing keys |

Organizations also have member privileges such as **team creation** (whether members can create teams).

Some details worth knowing:

- **Organization owners can always create repositories.** Creation policies limit members.
- Restricting creation to private repositories does **not** stop an admin from changing an existing repository to public. You need the **visibility changes** policy for that.
- New organizations **disallow forking of private repositories** by default.
- On a free organization, members can be limited to public repositories only, or to none; limiting them to private only needs GitHub Enterprise Cloud. Restricting outside collaborator invitations to owners also needs GitHub Enterprise Cloud.
- In an enterprise, internal repositories give every enterprise member read access, even when the base permission is "No permission".

GitHub is also adding more flexible **repository policies** that target chosen organizations, repositories and people; check the current documentation for their status.

## Feature policies

Beyond repositories, the enterprise **Policies** area has a page for many features, each with the same enforce or "No policy" idea. Examples:

- **GitHub Actions**: whether Actions is enabled and which actions may run.
- **GitHub Codespaces**: which organizations can use them and who pays.
- **GitHub Copilot**: whether organizations can enable it and which features are on.
- **Projects**, **GitHub Advanced Security**, personal access tokens and others.

Menu names change, so check the current documentation for the exact list.

## Documenting and testing policies

Policies that nobody understands create support tickets. Two habits help:

1. **Write each policy down with its reason.** For example: "Forking of private repositories is disabled at the enterprise, to keep code inside the company. Exceptions: none." Put this somewhere every owner can read, such as an internal handbook repository. When someone asks "why can't I", the answer is one link.
2. **Test changes in one organization first.** If the enterprise is set to "No policy", change the setting in a pilot organization, watch for problems for a while, then enforce it at the enterprise.

Every policy change is recorded in the audit log, so you can always show who changed what and when.

## Worked example

An enterprise with three organizations wants to stop code leaking out.

1. The enterprise owner enforces **Repository forking: Disabled** for private and internal repositories. In every organization the forking option is now greyed out.
2. The enterprise enforces **Repository visibility change**: only organization owners can change visibility.
3. **Repository creation** stays at **No policy**, because one organization runs public open source projects and needs public repositories. Each organization sets its own.
4. The owner writes the three decisions and their reasons in the handbook.

## Try it

In a free organization you own:

1. Open **Settings > Member privileges**.
2. Under **Repository forking**, check that **Allow forking of private and internal repositories** is off.
3. Under **Repository deletion and transfer**, clear **Allow members to delete or transfer repositories for this organization** and save.
4. Open the audit log and find the event for your change.
5. Clean up: if this is not your practice organization, put the setting back the way it was.

## Exam tips

- An enforced enterprise policy overrides the organization setting; "No policy" lets each organization decide.
- An enforced setting appears greyed out in organization settings.
- Restricting repository creation does not stop visibility changes on existing repositories.
- Forking of private repositories is disabled by default in new organizations.
- Restricting outside collaborator invitations to owners needs GitHub Enterprise Cloud.

## Key terms

- **Enterprise policy**: a rule set by enterprise owners for every organization in the enterprise.
- **No policy**: the enterprise choice that leaves a setting to each organization.
- **Member privileges**: the organization settings page for what members may do.
- **Internal repository**: a repository every enterprise member can read.
