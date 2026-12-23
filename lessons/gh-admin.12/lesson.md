# Repository roles, base permissions and custom repository roles

A release engineer asks for admin access to a repository, only because she needs to manage its webhooks. A new developer can read every repository in the organization on day one, and nobody remembers deciding that. Both problems have the same cause: repository access was granted without a design. This page shows the pieces GitHub gives you, and how they add up.

## The five built-in repository roles

From least to most access:

| Role | Typical person | What it adds |
|---|---|---|
| Read | Someone who views or discusses the project | Clone, open issues, comment |
| Triage | Someone who manages issues and pull requests without writing code | Label, assign and close issues and pull requests |
| Write | A developer who pushes to the project | Push to branches, merge pull requests |
| Maintain | A project manager | Manage the repository's settings, without sensitive or destructive actions |
| Admin | A repository owner or lead | Everything, including security settings, access and deleting the repository |

GitHub's current documentation also lists a **Moderate** role between triage and write, for people who moderate and edit issues and discussions. Check the current documentation for its exact permissions.

Organization owners always have admin access to every repository in the organization.

## Base permissions

The **base permission** applies to every organization member on every repository the organization owns. Owners set it under **Settings > Member privileges > Base permissions**. The options are:

- **No permission**: members see only public repositories and the repositories they are given.
- **Read**: members can read every repository.
- **Write**: members can push to every repository.
- **Admin**: members are admins of every repository.

The usual choice is **No permission** or **Read**, with teams giving the extra access. Write or admin as a base gives everyone more than most of them need. The base permission applies to members only, not to outside collaborators. In an enterprise, an enterprise policy can set the base permission for every organization.

## Grant access through teams

Giving access person by person does not scale and is hard to review. Instead:

1. Create a team for each group that works together, such as `payments`.
2. Give the team a role on each repository it needs, from the repository's **Settings > Collaborators and teams** page.
3. Add and remove people from the team as they join and leave.

Teams can be nested. A **child team inherits the access of its parent team**, so a child team called `payments-oncall` under `payments` gets everything `payments` has, plus anything given to the child team directly.

## Custom repository roles

Sometimes no built-in role fits. The release engineer needs write access plus the right to manage webhooks, but not admin. On **GitHub Enterprise Cloud** (and GitHub Enterprise Server), organization owners can create a **custom repository role**:

1. Choose an **inherited role**: read, triage, write or maintain.
2. Add **additional permissions** that the inherited role does not already include, such as "Manage webhooks" or "Delete code scanning results".
3. Name it, for example `Release manager`.

Once the role exists, anyone with admin access to a repository can assign it to a person or a team on that repository. An organization can have only a small number of custom repository roles, so check the current documentation for the limit.

| Example role | Inherited role | Additional permission |
|---|---|---|
| Release manager | Write | Manage webhooks |
| Security engineer | Maintain | Delete code scanning results |

A custom repository role applies to the repositories where you assign it. To give the same access on every repository, use a custom organization role instead.

## The highest grant wins

Roles are additive. A person's access to a repository is the sum of every grant: the base permission, each team they belong to, any direct grant and any organization role that covers all repositories. If the base permission is read and the person's team has write, the person has write.

This is why you cannot use a team to take access away. To reduce someone's access, lower the grant that gives it, which is often the base permission.

## Visibility and access

- **Public**: anyone can read the repository; roles decide who can do more.
- **Private**: only people with a grant can see it.
- **Internal**: available in enterprises on GitHub Enterprise Cloud and GitHub Enterprise Server. Every enterprise member can read it, even when the base permission is "No permission".

## Worked example

An organization sets the base permission to **No permission**. The `payments` team gets **write** on `payments-api`, and its child team `payments-oncall` inherits that access. A release engineer gets the custom role `Release manager` on `payments-api`. A product manager gets **triage** to manage issues. Nobody needs admin except two repository leads, and every grant can be explained by a team or a role.

## Try it

Use a free organization you own (custom roles need GitHub Enterprise Cloud, so just look for them).

1. Open **Settings > Member privileges** and note the current base permission.
2. Create a team `docs-team` and give it the **triage** role on a test repository from **Settings > Collaborators and teams**.
3. Open the repository's access page and check the team and role are listed.
4. Look for **Repository roles** in the organization settings and note whether your plan offers custom roles.
5. Clean up: remove the team's access and delete `docs-team`.

## Exam tips

- Access is additive: base permission, team, direct and organization role grants combine, and the highest wins.
- A child team inherits its parent team's repository access.
- Custom repository roles start from read, triage, write or maintain, and need GitHub Enterprise Cloud or Server.
- Use triage for people who manage issues and pull requests but should not push code.
- Internal repositories give every enterprise member read access, whatever the base permission.

## Key terms

- **Repository role**: a set of permissions on one repository.
- **Base permission**: the role every member has on every repository in the organization.
- **Nested team**: a child team that inherits its parent team's access.
- **Custom repository role**: an inherited role plus additional permissions.
- **Internal repository**: a repository visible to all members of an enterprise.
