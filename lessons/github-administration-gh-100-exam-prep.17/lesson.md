# Rapid review: security, compliance and API access

A question says a developer pushed a personal access token to a public repository an hour ago. The options are: search the audit log, rotate the token, open a security advisory, or enable push protection. All four are sensible things to do at some point. Only one is the first step. This review collects the facts that decide questions about policies, rulesets, audit logs, repository security and API access, arranged as pairs that are easy to mix up.

## Policies and rulesets

- **Enforced vs No policy.** An enterprise policy that is enforced applies to every organization, and the setting appears greyed out in each organization. "No policy" leaves the decision to organization owners.
- **Organization member privileges** cover the same areas when there is no enterprise, or no enforced policy: repository creation, forking of private repositories, visibility changes, deletion and transfer, outside collaborator invitations.
- **Rulesets** can target repositories by name pattern or by **custom property** (for example `tier: critical`), and branches or tags by pattern. Organization-wide rulesets depend on your plan, so check the current documentation.
- **Evaluate mode** (GitHub Enterprise Cloud) runs a ruleset without enforcing it. Rule insights shows what it would have blocked.
- **Bypass lists** name the roles, teams or apps that may skip a ruleset.
- **Layering.** Rulesets have no priority order. When several rulesets and a classic branch protection rule apply to the same branch, all of them are enforced and the most restrictive version of a rule wins.
- **Push rulesets** block file paths, file extensions or file sizes in private and internal repositories and their forks.

## Security posture

| Requirement | Feature |
|---|---|
| Only the office network may reach company resources | IP allow list (Enterprise Cloud); allow installed GitHub Apps' own addresses too |
| Only company-issued SSH keys may reach repositories | SSH certificate authorities |
| Email notifications only to company addresses | Verified or approved domains, with notifications restricted to them |
| Code must not leave through forks | Disable forking of private and internal repositories |
| Conditional access in an EMU enterprise | OIDC with Microsoft Entra ID |

## Audit log

- The audit log records who did what, when and where: actor, action, time and context.
- Search qualifiers include `action:`, `actor:`, `repo:`, `created:` and `operation:`, and a leading `-` negates a qualifier.
- On Enterprise Cloud, events are kept for 180 days, but **Git events** (clone, fetch, push) are kept for only seven days. Stream the log if you need more.
- To investigate a leaked credential, search for every event made with that token by its **hashed token** value.
- Showing source IP addresses is an enterprise setting that is off until an owner turns it on.
- The audit log REST API is an Enterprise Cloud feature. On GHES you use the site admin audit log and forward logs to a syslog server.
- **Streaming** is an enterprise feature. Destinations include Splunk, Azure Event Hubs, Azure Blob Storage, Amazon S3, Google Cloud Storage and Datadog (check the current list).
- SOC reports and other attestations for GitHub's own services are on the enterprise's **Compliance** page.

```text
action:repo.destroy created:>=2026-12-01
actor:mona action:repository_ruleset -repo:my-org/sandbox
hashed_token:"<hash shown in the token's event>"
```

## Repository security features

| | GitHub Secret Protection | GitHub Code Security |
|---|---|---|
| Main features | Secret scanning and push protection | Code scanning with CodeQL and dependency review |
| On public repositories | Free | Free |
| On private and internal repositories | Licensed per active committer | Licensed per active committer |

- **Security configurations** apply one baseline to many repositories. You can enforce a configuration so repository admins cannot change it, and set it as the default for new repositories.
- **Push protection bypass**: an organization can limit who may bypass and require bypass requests to be reviewed.
- **Dependabot**: alerts and security updates fix vulnerable dependencies; version updates in `dependabot.yml` keep everything current.
- **CodeQL**: default setup needs no workflow file; advanced setup adds a workflow you customize.

## Response plan

1. **Revoke or rotate a leaked credential first.** Cleaning history comes later.
2. Search the audit log for what the credential did.
3. Notify the people who need to know, then review what failed.
4. For a vulnerability in your own project, draft a repository security advisory, fix it in a temporary private fork, request a CVE and publish.
5. Use **security overview** to find repositories without coverage, and **security campaigns** to fix a group of alerts across many repositories.

## API access

| | Personal access token (classic) | Fine-grained personal access token |
|---|---|---|
| Reach | Broad scopes across every repository the user can reach | One resource owner, selected repositories |
| Permissions | Scopes | Specific permissions, read or write |
| Organization control | Can be restricted from the organization | Can require owner approval |

Owners can also set a maximum token lifetime where offered. A token never does more than its owner can.

| | OAuth app | GitHub App |
|---|---|---|
| Acts as | The user who authorized it | Itself, or on behalf of a user |
| Access | The user's scopes | Fine-grained permissions on chosen repositories |
| Token | Lasts until revoked | Installation tokens expire after one hour |

- With OAuth app access restrictions on, members request an app and owners approve or deny it.
- Use a GitHub App, not a person's token, for automation.

**Rate limits per hour (REST):** unauthenticated 60; a personal access token 5,000; a GitHub App installation at least 5,000, growing with repositories and users up to 12,500 (15,000 on Enterprise Cloud); `GITHUB_TOKEN` 1,000 per repository (15,000 on Enterprise Cloud). On a secondary rate limit, wait for the time in the `retry-after` header. GraphQL counts points instead of requests.

## Worked example

A developer leaks a token. You revoke it, search the audit log by its hashed token, see that it cloned two repositories, and tell their owners. You then require approval for fine-grained tokens, restrict classic tokens, and move the developer's script to a GitHub App.

## Try it

1. Cover the right column of the posture table and name each feature.
2. In your practice organization's audit log, search `action:repository_ruleset` and read one event.
3. Write the response steps for a leaked token from memory, then check them against this page.

## Exam tips

- A leaked secret: revoke or rotate first, everything else after.
- Git events stay in the audit log for only seven days; streaming keeps them longer.
- An enforced enterprise policy beats any organization setting.
- Fine-grained tokens can need owner approval; classic tokens can be restricted.
- GitHub App installation tokens expire after one hour; OAuth app tokens act as the user.

## Key terms

- **Custom property**: a value set on each repository that rulesets can target.
- **Evaluate mode**: running a ruleset without enforcing it.
- **Hashed token**: the value that links audit log events to one token.
- **Security configuration**: a set of security settings applied to many repositories.
- **Installation token**: the short-lived token a GitHub App uses.
