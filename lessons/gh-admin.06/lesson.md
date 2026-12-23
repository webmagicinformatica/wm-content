# Licensing and billing models: seats, metered products and how you pay

The finance team forwards you the GitHub invoice with one question: "Why is it higher than last month?" Part of the bill is licenses for people, part is usage of products such as GitHub Actions and Codespaces, and part may be security products counted in yet another way. To answer, you need to know how each part is measured. This page explains how GitHub Enterprise is licensed and billed.

## Two kinds of cost

Think of a meter board in a building:

- **A seat counter** for people. Each person who needs access uses one **license** (also called a seat).
- **Dials** for consumption. Products such as Actions, Packages and Codespaces are **metered**: you pay for what is used.

Most enterprises pay for both.

## User licenses

A GitHub Enterprise license is used by each **unique person**, not by each membership. On GitHub Enterprise Cloud the following use a license:

| Uses a license | Does not use a license |
|---|---|
| Organization members, including owners | Billing managers |
| Enterprise owners who are members of at least one organization | Enterprise owners who belong to no organization |
| Outside collaborators on **private or internal** repositories | Outside collaborators on **public** repositories |
| Dormant users who still belong to an organization | Suspended managed user accounts |
| Pending invitations, on some billing models (see below) | Failed invitations |

Key rules:

- **One person, one license.** Someone who belongs to five organizations in the enterprise uses one license. An outside collaborator on ten private repositories also uses one.
- **Pending invitations.** On the older volume licensing model, and when the enterprise does not use Enterprise Managed Users, a pending invitation to an organization or to a private repository uses a license until it is accepted or cancelled. Under usage-based billing, pending invitations do not use a license. Check which model your enterprise is on.
- **Dormant users still count.** An inactive person who is still a member uses a license until you remove them.

### Licenses across Cloud and Server

A company may run GitHub Enterprise Cloud and GitHub Enterprise Server together. With **license sync**, part of GitHub Connect, the server uploads its license usage to the Cloud enterprise. GitHub matches people by their email addresses, so a person who uses both is counted **once**. Without license sync, the same person can be counted twice.

### Visual Studio subscriptions

Some Visual Studio subscriptions are sold **with GitHub Enterprise**. Each such subscription includes a GitHub Enterprise license. Once the person's GitHub account is linked to the subscription, that person uses the bundled license instead of a separate seat.

## Metered products

These products are billed by usage, usually after an included amount for the plan:

- **GitHub Actions**: minutes on GitHub-hosted runners, priced by runner type and operating system, and storage for artifacts and caches.
- **GitHub Packages**: storage and data transfer.
- **GitHub Codespaces**: compute time and storage.
- **Git Large File Storage (LFS)**: storage and bandwidth.
- **GitHub Copilot**: seats assigned to people, and premium requests above the included allowance.
- **GitHub Secret Protection** and **GitHub Code Security**: counted per active committer (next section).

Included amounts and prices change, so check the current pricing page rather than memorising numbers.

## Secret Protection and Code Security: active committers

GitHub Advanced Security is sold as two products, GitHub Secret Protection and GitHub Code Security. For private and internal repositories they are licensed per **active committer**:

- A committer is **active** if one of their commits was **pushed** to a repository with the product enabled within the **last 90 days**. The push date counts, not the date the commit was written.
- Each person counts once across all repositories and organizations.
- Bots from GitHub Apps are not counted.
- Someone who stops contributing keeps counting until 90 days after their last push.

On public repositories these features are free and use no license.

## How you pay

GitHub supports several payment methods, depending on the account:

- **Credit card**, for self-serve accounts.
- **Invoice**, usually for enterprises with a sales agreement.
- **An Azure subscription**, so GitHub charges appear on your Azure bill. This is not available to personal accounts.

GitHub has moved enterprises to an **enhanced billing platform**. It shows usage by product, organization and repository, and adds **budgets** (spending limits with alerts) and **cost centers** (a way to charge usage back to business units). Some enterprises still use older volume licenses alongside it, so check the current documentation for your account.

## Worked example

The bill rose this month. You check each part:

1. **Licenses** went up by four. Three new outside collaborators were added to a private repository, and one pending invitation is still open on a volume license.
2. **Actions** minutes doubled after a team added a macOS test job that runs on every push.
3. **Code Security** went up by six active committers after it was enabled on a busy repository.

You cancel the stale invitation, ask the team to run the macOS job only on pull requests, and add a budget alert for Actions.

## Try it

1. In your organization, open **Settings** and find the billing section (**Billing and licensing** or **Billing and plans**).
2. Note your plan and how many seats are in use.
3. Find where Actions, Packages and Codespaces usage is shown.
4. Open the GitHub pricing page and find how Actions minutes are priced for different operating systems.
5. Nothing is created, so there is nothing to clean up.

## Exam tips

- Each unique person uses one license, however many organizations they belong to.
- Outside collaborators on private or internal repositories use a license; on public repositories they do not.
- Billing managers do not use a license.
- License sync through GitHub Connect counts a person who uses Cloud and Server once.
- Secret Protection and Code Security are counted per active committer: a push within 90 days.

## Key terms

- **License (seat)**: the right for one person to use GitHub Enterprise.
- **Metered product**: a product billed by usage, such as Actions minutes.
- **License sync**: uploading Server license usage to Cloud so people are counted once.
- **Active committer**: a person whose commit was pushed in the last 90 days to a repository with a security product enabled.
- **Budget**: a spending limit with alerts on the enhanced billing platform.
- **Cost center**: a group used to charge usage back to a business unit.
