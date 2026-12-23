# Monitoring license usage: consumed licenses, pending invitations and license reports

Your enterprise bought 500 GitHub Enterprise licenses, and the licensing page says 512 are in use. Nobody remembers adding twelve people. Before you buy more seats, you need to find out who is using them and why. This page shows where license usage is reported on GitHub Enterprise Cloud, how to read the license report, and the usual reasons the count is higher than expected.

## The licensing page

As an enterprise owner or billing manager, open your enterprise and go to **Billing and licensing > Licensing**. Menu names change from time to time, so check the current documentation if yours looks different. The page shows:

- **Purchased** licenses, if your enterprise buys a fixed number on a volume agreement.
- **Consumed** licenses: how many unique people are using a GitHub Enterprise license right now.
- Separate figures for GitHub Secret Protection and GitHub Code Security, if you use them.
- Buttons to download reports.

On usage-based billing there is no fixed purchased number: you pay for the licenses consumed each month. The consumed count is still the number to watch.

## The license usage report

From the licensing page you can download a **CSV report** with one row per person. The columns change over time, but the useful ones include:

| Column | What it tells you |
|---|---|
| GitHub com login and name | Who the person is |
| License type | Which kind of license the row represents |
| GitHub com member roles | Each organization the person belongs to and their role there, such as member, owner or outside collaborator |
| GitHub com enterprise roles | Enterprise roles such as owner |
| GitHub com orgs with pending invites | Organizations where the person has an invitation not yet accepted |
| Enterprise server user | Whether the person also appears in synced GitHub Enterprise Server usage |
| Visual studio subscription user | Whether the license comes from a linked Visual Studio subscription |
| GitHub com two factor auth | Whether two-factor authentication is on |

Open it in a spreadsheet and filter. Filtering the roles column for outside collaborators, or the pending invites column for non-empty values, usually explains most surprises within minutes.

## Why the count is higher than expected

The usual causes:

1. **Outside collaborators on private or internal repositories.** A contractor added to one private repository uses a full license, even though they are not an organization member.
2. **Pending invitations.** On volume licensing, and when the enterprise does not use Enterprise Managed Users, an unaccepted invitation to an organization or a private repository uses a license. Under usage-based billing it does not.
3. **People in several organizations** are counted once. This makes the total **lower** than the sum of each organization's member count, which confuses people who add those counts up.
4. **GitHub Enterprise Server users** synced through license sync are included in the enterprise's total. Someone who uses only the server still consumes a license.
5. **Dormant users** who are still members keep their license until you remove them.

## Dormant users

A **dormant user** has not been active in the enterprise for a period of time; on GitHub Enterprise Cloud the documentation currently gives 30 days. Activity means things such as signing in through SAML single sign-on, creating or commenting on pull requests, or pushing to an internal repository. Some actions do not count. Check the current documentation for the full list.

To get the report, open the enterprise's **Compliance** tab, find **Reports**, select **New report** next to **Dormant Users**, then download it when it is ready. Use it to start a review: confirm with each manager, then remove people who no longer need access.

## Active committers before you enable security products

GitHub Secret Protection and GitHub Code Security are counted per **active committer**: someone whose commit was pushed in the last 90 days to a repository with the product enabled. Before you enable them on more repositories, check the active committer figures on the licensing page. They show how many committers each repository would add, and people who already count elsewhere add nothing new.

## The REST API

For scripts and dashboards, the enterprise licensing endpoints include:

```bash
gh api enterprises/my-enterprise/consumed-licenses --jq '.total_seats_consumed, .total_seats_purchased'
gh api enterprises/my-enterprise/license-sync-status
```

The first returns totals and a per-user list, page by page. The second shows when each connected server last synced its license usage, and any error. Both need an enterprise owner (enterprise admin) account; a classic token needs the `read:enterprise` scope.

## Worked example

The licensing page shows 512 consumed against 500 purchased.

1. You download the license CSV and filter **GitHub com orgs with pending invites**: seven people have invitations older than a month. You cancel them.
2. You filter **GitHub com member roles** for outside collaborators: four contractors whose project ended. You remove them from the repositories.
3. You run the dormant users report and find three former interns. Their managers confirm, and you remove them.

The consumed count drops to 498. You schedule the same check every month.

## Try it

You need an enterprise account for these steps, for example a GitHub Enterprise Cloud trial.

1. Open your enterprise, then **Billing and licensing > Licensing**, and note consumed licenses.
2. Download the license usage report and open it in a spreadsheet.
3. Filter for outside collaborators and for pending invitations.
4. In **Compliance**, generate the dormant users report.
5. Clean up: delete the downloaded files when you are done, because they contain personal details.

## Exam tips

- An outside collaborator on a private or internal repository consumes a license; one on a public repository does not.
- Pending invitations can consume licenses on volume licensing; check the billing model in the question.
- A person in several organizations uses one license.
- License sync adds Server users to the enterprise count and removes duplicates by email.
- The dormant users report lives under the enterprise's Compliance tab.

## Key terms

- **Consumed license**: a license in use by one unique person.
- **License usage report**: a CSV with one row per licensed person.
- **Pending invitation**: an invitation that has not been accepted yet.
- **Dormant user**: a member with no qualifying activity for a set period.
- **Active committer**: a person counted for GitHub Secret Protection or GitHub Code Security.
