# The GitHub audit log: events, search qualifiers, Git events and the API

A repository called `payments-api` has disappeared, and the team lead asks three questions: who deleted it, when, and from where? On GitHub, the place to answer is the **audit log**. This page explains what the audit log records, how to search it with qualifiers, how Git events and retention work, how to trace an action back to a token, and how to export the log or read it through the API on GitHub Enterprise Cloud and GitHub Enterprise Server.

## What the audit log records

The audit log is a record of actions taken in an organization or an enterprise. It covers, for example:

- **settings** changes, such as a policy or a security setting
- **membership** changes, such as a member added, an owner removed or a team changed
- **repository** events, such as a repository created, deleted, renamed or made public
- **GitHub Actions** events, such as a workflow changed or a secret updated
- **security** events, such as a secret scanning alert bypassed
- **token and app** events, such as a GitHub App installed or a personal access token request approved

Each event has an **actor** (who did it), an **action** (what, written as `category.operation`, for example `repo.destroy`), a **time** and **context** such as the repository, organization and, where enabled, the source IP address.

## Where to find it

| Level | Path | Who can see it |
|---|---|---|
| Organization | **Settings > Logs > Audit log** (in the Archive section of the sidebar) | Organization owners |
| Enterprise (GitHub Enterprise Cloud) | Enterprise **Settings > Audit log** | Enterprise owners |
| GitHub Enterprise Server | The **site admin dashboard**, plus the enterprise audit log | Site administrators |

The enterprise audit log combines events from every organization in the enterprise, plus enterprise-level events such as policy changes.

## Search qualifiers

The audit log does not support free-text search. You filter with qualifiers:

| Qualifier | Example | Finds |
|---|---|---|
| `action:` | `action:repo.destroy` | One action, or a whole category with `action:repo` |
| `actor:` | `actor:mona` | Events performed by one user |
| `repo:` | `repo:my-org/payments-api` | Events on one repository (include the owner) |
| `created:` | `created:>=2026-12-01` | Events on or after a date; ranges use `2026-12-01..2026-12-07` |
| `operation:` | `operation:remove` | A type of change: `access`, `authentication`, `create`, `modify`, `remove`, `restore`, `transfer` |
| `-` (negation) | `-actor:octo-app[bot]` | Excludes matches |

Qualifiers combine. To answer "who deleted `payments-api` this month":

```text
action:repo.destroy repo:my-org/payments-api created:>=2026-12-01
```

By default the page shows recent months only, so add `created:` to reach older events.

## Retention and Git events

- Audit log events are kept for **180 days** on GitHub Enterprise Cloud. For longer, stream them to your own storage. On GitHub Enterprise Server they are kept indefinitely unless an enterprise owner sets a retention period.
- **Git events** (`git.clone`, `git.fetch`, `git.push`) are kept for only **seven days** and do not appear in the web search. On Enterprise Cloud you read them through the REST API or a Git events export. On Enterprise Server they must be enabled in the audit log configuration.

Retention rules change, so check the current documentation before relying on a number.

## Source IP addresses

By default GitHub does not show actors' IP addresses. On GitHub Enterprise Cloud an enterprise owner can turn on **Disclose actor IP addresses in audit logs** (enterprise **Settings > Audit log > Settings**, then **Enable source IP disclosure**). IP addresses then appear for events in the enterprise's organizations, including existing events. Some events never show an IP, for example actions by automation. Showing IP addresses is personal data, so agree it with your privacy team first.

## Tracing a leaked token: the hashed token

If a personal access token leaks, you want every action it performed. GitHub records a **hashed token** with token-authenticated events. You hash the token yourself and search for it:

```bash
echo -n "$LEAKED_TOKEN" | openssl dgst -sha256 -binary | base64
```

Then search with the result in quotes:

```text
hashed_token:"EH4L8o6PfCqipALbL+QT62lyqUtnI7ql0SPbkaQnjv8="
```

The hash is a one-way SHA-256 digest, so it identifies the token without exposing it. If you no longer have the token value, enterprise owners can find its hash in the enterprise credential inventory export. Revoke the token first, then investigate.

## Exporting and the API

- **Export:** the **Export** menu on the audit log page downloads the current search as **JSON** or **CSV**. Narrow the search first; very large exports are capped.
- **REST API:** on GitHub.com it needs **GitHub Enterprise Cloud**: `GET /orgs/{org}/audit-log` and `GET /enterprises/{enterprise}/audit-log` return events. GitHub Enterprise Server offers the enterprise endpoint too. Free and Team organizations have no audit log API. The `phrase` parameter takes the same qualifiers.

```bash
gh api "orgs/my-org/audit-log?phrase=action:repo.destroy&per_page=50"
```

## GitHub Enterprise Server

On GHES the enterprise settings and the site admin dashboard show the instance's audit log, and you can search it the same way. Recent releases can also stream the audit log to the same kinds of destinations as Enterprise Cloud. To send the appliance's system and application logs to an existing syslog server or SIEM, enable **log forwarding** in the Management Console. Check the current documentation for protocol and TLS options.

## Worked example

The team lead's question again:

1. Search `action:repo.destroy repo:my-org/payments-api`. One event: actor `mona`, yesterday at 17:42 UTC.
2. Expand it: the event shows the actor's IP address, because source IP disclosure is on, and that the action came from the web interface.
3. Search `actor:mona created:>=2026-12-21` to see what else happened in that session.
4. Export the results as JSON and attach them to the incident ticket.

A deleted repository can often be restored by an owner within a limited time, so the next step is the restore.

## Try it

1. Open your organization's **Settings > Logs > Audit log**.
2. Search `actor:` followed by your username.
3. Narrow it to repository events with `action:repo`.
4. Expand one event and find the actor, action and time.
5. Export the results as JSON, open the file, then delete it, because it contains account details.

## Exam tips

- Use `action:`, `actor:`, `repo:` and `created:` together to answer who, what, where and when.
- Git events are kept for seven days and are read through the API or an export, not the web search.
- The audit log REST API needs GitHub Enterprise Cloud (or the enterprise endpoint on GitHub Enterprise Server); free and Team organizations do not have it.
- Search by `hashed_token:` to find every action a leaked token performed.
- Source IP disclosure is an enterprise (or organization) setting on GitHub Enterprise Cloud; it is off by default.

## Key terms

- **Audit log**: the record of actions in an organization or enterprise.
- **Actor**: the user or app that performed an action.
- **Qualifier**: a filter such as `action:` or `created:` used to search the log.
- **Git events**: clone, fetch and push events, kept for a short time.
- **Hashed token**: a SHA-256 digest that identifies the token used for an action.
- **Log forwarding**: sending GitHub Enterprise Server logs to an external syslog server.
