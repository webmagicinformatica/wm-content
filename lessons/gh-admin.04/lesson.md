# Inside an enterprise account: organizations, enterprise roles and where settings live

You have just been made an enterprise owner. You open the enterprise account expecting to see every repository in the company, and instead you see a list of organizations, a Policies tab and a Billing page. Where is the code? And what exactly can you do from here? This page explains how an enterprise account is built, which enterprise roles exist, how policies flow down to organizations, and where to find the main settings.

This applies to **GitHub Enterprise Cloud**, where an enterprise account groups organizations. GitHub Enterprise Server has a similar idea for its instance, with site administrators and the same kinds of policies.

## The hierarchy

An enterprise is a set of nested containers:

| Level | What it holds | Who manages it |
|---|---|---|
| Enterprise | Organizations, enterprise-wide policies, billing, compliance reports | Enterprise owners |
| Organization | Teams, repositories, organization settings | Organization owners |
| Team | Members, and access to repositories | Team maintainers and organization owners |
| Repository | Code, issues, pull requests, workflows | Repository admins |

Most day-to-day work happens in **organizations**. Repositories, teams, roles, Actions settings and security settings all live there. The enterprise sits above them and sets the rules every organization must follow.

## Enterprise roles

| Role | What it is for |
|---|---|
| **Enterprise owner** | Full control of the enterprise: policies, settings, people, billing |
| **Enterprise member** | Anyone who is a member of at least one organization in the enterprise |
| **Billing manager** | Billing settings only: licenses, usage and payment |
| **Guest collaborator** | Enterprise Managed Users only: limited access for contractors and vendors |

A few details matter:

- **Enterprise owners do not automatically see repository contents.** They control enterprise settings, but they have no access to organization settings or content by default. When they need it, they can join an organization, and an enterprise owner can add themselves to an organization as an owner from the enterprise's organization list. If the organization enforces SAML single sign-on, they must first join through its identity provider. Check the current documentation for the exact steps.
- **Billing managers** see billing, not code. They have no access to organizations or repositories because of the role. Billing managers do not use a license.
- **Guest collaborators** exist only in enterprises with Enterprise Managed Users (EMU). They are provisioned by the identity provider like other managed users, but they can reach internal repositories only in organizations where they are members.
- Members of any organization can see the enterprise's **internal** repositories. That is the point of internal visibility: inner sharing across the company.

GitHub is also adding **custom enterprise roles** (in public preview at the time of writing), so you can give someone a narrower set of enterprise permissions than owner. Check the current documentation.

## How policies flow down

An enterprise **policy** controls a setting for every organization in the enterprise. For each policy, an enterprise owner chooses one of two things:

- **Enforce a value.** For example, "Repository creation: disabled for members". Every organization gets that value, and the setting appears greyed out in organization settings with a note that the enterprise manages it.
- **No policy.** Each organization owner decides for their own organization.

So an enforced enterprise policy always wins over an organization setting. "No policy" hands the decision down. Policies cover areas such as repository management, member privileges, GitHub Actions, Codespaces, Copilot and Advanced Security, each on its own policy page.

## Where settings live

Open your enterprise from your profile menu (**Your enterprises**). The main areas, shown as tabs or sidebar items, are:

- **Organizations**: the list of organizations, and adding or creating new ones.
- **People**: members, administrators, outside collaborators, pending invitations and enterprise teams.
- **Policies**: one page per policy area, each with its enforced values.
- **Settings**: authentication security (for example SAML single sign-on), the audit log, verified domains, hooks and other enterprise settings.
- **Billing and licensing**: license use, metered usage, budgets and payment.
- **Compliance**: compliance reports about GitHub's own services and reports such as the dormant users report.

Menu names change from time to time, so check the current documentation if your screen looks different.

## One organization or many

Most companies are best served by a few organizations, not one per team. Reasons to split:

- **Separate business units** that rarely share code.
- **Compliance boundaries**, for example a regulated product that needs stricter settings and fewer people.
- **Different policies** that cannot be expressed in one organization.

Costs of splitting:

- Teams, settings, secrets and runners must be set up in each organization.
- Sharing code across organizations is harder, although internal repositories help.
- More organization owners to keep track of.

Teams inside one organization handle most access needs. Split only when the reason is real.

## Worked example

A company has three organizations: `my-org-web`, `my-org-payments` and `my-org-research`.

1. The security team asks that members cannot create public repositories anywhere. An enterprise owner opens **Policies > Repositories** and enforces that repository creation for members is limited to private and internal repositories. All three organizations now show the setting greyed out.
2. The research organization wants to allow forking of private repositories, but the others do not. The enterprise owner sets the forking policy to **No policy**, and each organization owner chooses.
3. The finance team needs to download the license report but should not see code. An enterprise owner invites one person as a **billing manager**.
4. An incident needs an enterprise owner to inspect a repository in `my-org-payments`. The owner adds themselves to that organization as an owner, does the work and records why in the incident notes.

## Try it

You need an enterprise account for these steps, for example a GitHub Enterprise Cloud trial. Without one, follow along in the documentation.

1. Open **Your enterprises** and select your enterprise.
2. Open **Policies** and pick **Repositories**. Note which policies are set to **No policy**.
3. Open **People** and find where enterprise owners and billing managers are listed.
4. Open **Compliance** and note which reports are offered.
5. Nothing is changed in these steps, so there is nothing to clean up.

## Exam tips

- Enterprise owners control policies for every organization but do not see repository content by default.
- An enforced enterprise policy overrides organization settings; "No policy" lets each organization owner decide.
- Billing managers manage billing only and do not consume a license.
- Guest collaborators exist only in Enterprise Managed Users enterprises.
- Most access work happens in organizations: teams, repositories and roles live there.

## Key terms

- **Enterprise account**: the top-level account that groups organizations on GitHub Enterprise Cloud.
- **Enterprise owner**: the role with full control of the enterprise's settings and policies.
- **Billing manager**: a role limited to billing settings.
- **Guest collaborator**: a limited managed user role for contractors in EMU enterprises.
- **Policy**: an enterprise rule that enforces a setting, or leaves it to organizations with "No policy".
- **Internal repository**: a repository visible to members of every organization in the enterprise.
