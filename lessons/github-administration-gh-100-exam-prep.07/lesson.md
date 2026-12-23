# Defining and running a security response plan on GitHub

On Monday morning your organization's Security tab shows 40 new Dependabot alerts, a secret scanning alert for a cloud key, and a private vulnerability report from a researcher. Who looks at which one? How fast must each be fixed? Who tells customers if your own project is affected? Without a written plan, people answer those questions differently every time, and the urgent alert waits behind the noisy ones. A **security response plan** answers them once, before the next Monday.

## The parts of a plan

Keep the plan to one or two pages, stored where everyone can find it, for example in your organization's handbook repository.

- **Scope**: which organizations and repositories it covers, and which alert types.
- **Roles**:
  - **Security managers**: the organization role that can see and manage alerts in every repository. They triage and track.
  - **Repository owners**: the team that maintains each repository. They fix.
  - **On-call**: who responds out of hours to a leaked credential or a critical report.
- **Severity levels and fix targets**: how fast each severity must be fixed.
- **Communication**: who is told, through which channel, and when customers or users are informed.

### Fix targets by severity

Your organization chooses the numbers. An example:

| Severity | Example fix target | Who is paged |
|---|---|---|
| Critical, or any leaked secret | Revoke secrets at once; fix within 2 days | On-call |
| High | 7 days | Repository owner |
| Medium | 30 days | Repository owner |
| Low | Next planned maintenance | Repository owner |

These values are illustrative. What matters is that each severity has a target, someone owns it, and you measure against it.

## Intake: where findings come from

| Source | What arrives |
|---|---|
| Secret scanning | Leaked tokens and keys in code, with push protection blocking many before they land |
| Code scanning (CodeQL) | Weaknesses in your own code, on pull requests and the default branch |
| Dependabot | Known vulnerabilities in dependencies |
| Private vulnerability reporting | A researcher's report, arriving as a draft repository security advisory |
| `SECURITY.md` | The policy that tells outsiders how to report, and what to expect |

A `SECURITY.md` in a repository's root, `docs` or `.github` folder is shown as its security policy. A `SECURITY.md` in the organization's public `.github` repository is used for every repository that has none of its own.

## Triage and ownership

**Security overview**, on the organization's **Security** tab, is the triage desk. Organization owners and security managers see every repository.

- **Filter** by repository, team, severity and age to build each team's queue.
- **Assign** alerts to the person who will fix them. Code scanning alerts have an **Assignees** control; check the current documentation for other alert types.
- **Campaigns** group a class of alerts, such as SQL injection, across many repositories, with a due date and a campaign manager.
- **Dismiss with a reason** when an alert does not need a fix, for example a code scanning alert dismissed as **Used in tests** or **False positive**. The reason is recorded, so auditors can see why.

## The incident path for a leaked credential or compromised account

A secret in a repository, or an account taken over, skips the normal queue.

1. **Revoke** the credential first, at the service that issued it. Deleting the commit does not help: the secret may already be copied.
2. **Rotate**: issue a new credential and update every system that used the old one.
3. **Search the audit log** for what the credential or account did, filtering by actor, action and time. For a GitHub token, you can search for its hashed token value.
4. **Notify** the owners of affected systems and, if data was exposed, the people your policy names.
5. **Review**: close the secret scanning alert as **Revoked**, record what happened, and fix the cause, such as turning on push protection where it was missing.

## When your own project is affected

If the vulnerability is in code you publish, use a **repository security advisory**:

- Start it from the private vulnerability report, or from **Security > Advisories > New draft security advisory**.
- Fix the problem privately, in a temporary private fork if needed.
- **Request a CVE** from the advisory; GitHub is a CVE Numbering Authority.
- **Publish** the advisory when the fix is released. Reviewed advisories reach the GitHub Advisory Database, and Dependabot then alerts the projects that depend on yours.

## Measuring and reporting

Report a few numbers to stakeholders every month:

- **Alert age**: how many open alerts are past their fix target.
- **Mean time to remediate**: the average time from an alert opening to its fix, per severity.
- **Coverage**: the share of repositories with secret scanning, push protection, code scanning and Dependabot turned on, from security overview.
- **Campaign progress**: alerts fixed against the due date.

Security overview shows several of these for you; check the current documentation for the metrics your plan includes.

## Worked example

At `my-org`, the plan says: security managers triage every weekday morning, repository owners fix, critical findings and leaked secrets page the on-call engineer.

- The leaked cloud key from the opening is **revoked** within an hour, rotated, and the audit log is searched for its use. The alert is closed as **Revoked**.
- The 40 Dependabot alerts are filtered by severity: two critical ones are assigned to the `payments` team with a 2-day target.
- The researcher's private report becomes a draft advisory. The team fixes it, requests a CVE and publishes the advisory with the release.

## Try it

1. Open your organization's **Security** tab. If your plan does not include security overview, open one public repository's **Security** tab instead.
2. Filter open alerts by severity and note the oldest critical or high alert.
3. Write a five-line plan: roles, fix targets, the leaked-secret path, the advisory path and one metric.
4. Store it as a Markdown file in a practice repository.

Clean up: delete the practice file if you do not want to keep it.

## Exam tips

- For a leaked secret, **revoke first**, then rotate, search the audit log, notify and review.
- Private vulnerability reports arrive as **draft repository security advisories**; request a CVE from the advisory before publishing.
- The **security manager** role is the least-privilege way to triage alerts across all repositories.
- Use **campaigns** for one class of alert across many repositories, with a due date.
- A `SECURITY.md` in the organization's `.github` repository applies to repositories without their own.

## Key terms

- **Security response plan**: a written agreement on who handles which security finding, how fast and how it is reported.
- **Fix target**: the maximum time allowed to remediate a finding of a given severity.
- **Mean time to remediate (MTTR)**: the average time from detection to fix.
- **Revoke**: make a credential stop working at its issuer.
- **Rotate**: replace a credential with a new one everywhere it is used.
