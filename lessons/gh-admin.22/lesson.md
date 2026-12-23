# Measuring adoption and finding underused features

A finance manager asks a simple question: "We pay for GitHub Enterprise for every engineer. Are we getting value from it?" You know people push code every day. But how many seats are idle, which teams never turned on secret scanning, and whether anyone uses the merge queue you asked for are harder to answer. Measuring adoption means collecting a few signals from pages GitHub already provides, and turning them into a short list of actions.

## Activity signals

Start with whether people and repositories are active at all.

- **Active and dormant users.** On GitHub Enterprise Cloud, enterprise owners can generate the **dormant users** report from the enterprise **Compliance** page, under Reports. A user is dormant when they have had no qualifying activity in the enterprise for 30 days. On GitHub Enterprise Server, the site admin dashboard lists dormant users, and the threshold is a setting. Dormant members still hold a licence.
- **Repositories with recent pushes.** Sort an organization's repository list by last pushed. Repositories with no pushes in months are candidates for archiving.
- **Pull request and review activity.** A repository's **Insights > Pulse** shows pull requests opened and merged and issues closed over a period. Few reviews per pull request can mean the review standard is not followed.

## GitHub Actions usage

Organization **Insights > Actions usage metrics** shows usage by workflow, job, repository, runtime operating system and runner type. **Actions performance metrics** shows run time, queue time and failure rate. Together they show which teams use GitHub Actions heavily, which workflows fail most, and which repositories still build somewhere else.

## Security coverage

**Security overview**, on the organization's or enterprise's **Security** tab, shows for each repository whether secret scanning, push protection, code scanning and Dependabot alerts are enabled. The coverage view answers "which repositories have no secret scanning?" with a filter, not a spreadsheet. Plan availability and exact views vary, so check the current documentation.

## GitHub Copilot, where it is licensed

If your organization or enterprise has GitHub Copilot, the Copilot **usage metrics** dashboards and REST API show adoption (how many licensed developers use it), engagement (how often, and which features) and acceptance rates. For seats, the organization's Copilot access settings and the Copilot user management API show each assigned seat and its last activity date. A seat with no activity for weeks is a seat you can reassign.

## Underused features to look for

Some features are paid for or free, but nobody uses them. Typical gaps:

| Feature | Signal that it is underused |
|---|---|
| Rulesets | Critical repositories with no ruleset on the default branch |
| Discussions | Questions answered again and again in issues or chat |
| Projects | Teams tracking work in spreadsheets |
| Environments | Deployments with no required reviewers |
| Codespaces prebuilds | Long codespace start times on large repositories |
| Merge queue | Busy branches where pull requests often need rebasing before merging |

## An adoption scorecard

Put the signals in one table, one row per organization and one column per feature, with a simple colour: green for used as intended, amber for partly used, red for missing. Review it every quarter.

## Turning findings into action

- **Training** where a feature is enabled but unused, such as a short session on Projects or Discussions.
- **Defaults** where people forget: a security configuration applied to all repositories, a repository template with environments and rulesets already set.
- **Removing unused seats**: dormant users, idle Copilot seats and stale outside collaborators.
- **Archiving** dead repositories, so they stop appearing in reports and need no further security work.

## Worked example

An enterprise with three organizations builds its first scorecard.

- The dormant users report lists a group of accounts with no activity in 30 days. After checking with their managers, most are removed and their licences are freed.
- Security overview shows that one organization has push protection on only half of its repositories. An enforced security configuration closes the gap.
- Actions usage metrics show one team's builds take twice as long as the others'. The platform team helps them add dependency caching.
- Nobody uses the merge queue on the busiest repository, where pull requests often wait for a rebase. The team tries it for a month and measures the waiting time.

The pattern is what matters: signal, decision, action, then measure again.

## Try it

1. In an organization you own, open the **Insights** tab and then **Actions usage metrics** (if your plan shows it).
2. Open the **Security** tab and look for the overview or coverage page; note which repositories lack secret scanning.
3. Open a repository's **Insights > Pulse** and change the period to one month.

## Exam tips

- The dormant users report is on the enterprise **Compliance** page; dormancy on Enterprise Cloud means no qualifying activity for 30 days.
- Security coverage gaps are found in **security overview**, not in each repository's settings.
- Actions usage metrics break usage down by workflow, job, repository, operating system and runner type.
- Idle Copilot seats show up through seat last-activity data; removing them reduces cost.

## Key terms

- **Dormant user**: an account with no qualifying activity in the enterprise for the dormancy period.
- **Security overview**: an organization or enterprise view of security feature coverage and alerts.
- **Adoption scorecard**: a table of features against organizations, rated by how well each is used.
- **Merge queue**: a feature that merges pull requests in order after checking each against the latest base branch.
