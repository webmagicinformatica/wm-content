# Analyzing audit logs and API usage

On Monday morning, the security team asks three questions. Who became an organization owner last week? Did anyone bypass push protection? And why did the deployment bot start failing with rate limit errors on Friday? Each answer is in data GitHub already records. You need to know which events to search for, where API activity shows up, and how to turn one-off searches into alerts.

## Useful audit log queries

The audit log records who did what, when and how. These searches answer common operational questions. Use them in the organization or enterprise audit log (**Settings > Logs > Audit log** for an organization; the enterprise's audit log on Enterprise Cloud).

| Question | Search |
|---|---|
| Who became an organization owner? | `action:org.update_member` (role changed between member and owner) |
| Who was made an enterprise owner? | `action:business.add_admin` |
| Who changed a policy? | `action:org.update_member_repository_creation_permission`, `action:org.update_actions_settings`, or the `business.` versions at enterprise level |
| Who bypassed push protection? | `action:secret_scanning_push_protection.bypass` |
| Which fine-grained tokens asked for access? | `action:personal_access_token.request_created` |
| Which repositories changed visibility? | `action:repo.access` |
| What did a leaked token do? | `hashed_token:"<SHA-256 hash of the token, base64-encoded>"` |

To get the hash of a token you hold, run `echo -n TOKEN | openssl dgst -sha256 -binary | base64` on macOS or Linux. Web searches by `hashed_token` do not return Git events; export the log for those.

Combine qualifiers to narrow the result, for example `action:org.update_member created:>=2026-01-01`. SAML single sign-on response events (`org.sso_response` and `business.sso_response`) help with sign-in problems, but they are not shown in the web interface; you get them from the REST API, exports or a stream.

On Enterprise Cloud, the audit log keeps events for 180 days, and Git events for seven days. The search page shows the last three months unless you add a `created:` date range.

## API request events

Normal audit log events describe changes. They do not show every API call. On Enterprise Cloud, an enterprise that streams its audit log can also turn on **API request events** (enterprise **Settings > Audit log > Settings**, then **Enable API Request Events**). Each `api.request` event records an API call to an enterprise or enterprise-owned resource.

- These events are **only available in the stream**, not in the web interface or the audit log API.
- Not every API request is included; GitHub limits them to security-relevant endpoints (check the current documentation).
- Events that came through a token carry token data: `hashed_token`, `programmatic_access_type` (for example a personal access token, an OAuth token or a GitHub App) and `token_scopes`.

With that data in your SIEM (security information and event management system), you can answer "which tokens and apps call our API most, and from where?" by grouping events by token, app and source IP address.

## Spotting a runaway integration

A runaway integration is a script or app that calls the API far more than it should, for example a loop that polls every second. Signs:

- the integration's own logs show `403` or `429` responses with `x-ratelimit-remaining: 0`, or secondary rate limit messages;
- in the stream, one `hashed_token` or one app produces a sudden spike of `api.request` events;
- other automation that shares the same token or user starts failing, because the limit is per user or per installation.

The fix starts with finding the owner: match the hashed token in your credential inventory, or the app in the organization's installed GitHub Apps. Then pause it (revoke the token or suspend the installation), and ask the owner to use webhooks, conditional requests and backoff instead of polling.

## From searches to dashboards and alerts

A search you run once answers one question. For ongoing monitoring:

1. **Save the query** you run often, with a short description of what it detects.
2. **Stream the audit log** to your SIEM, such as Splunk or Azure Event Hubs feeding Microsoft Sentinel.
3. **Build panels**: owner changes per week, push protection bypasses, API calls by token and app, rate limit errors from your integrations.
4. **Alert** on rare, high-risk events, such as a new enterprise owner or a repository made public.

## Keeping evidence for audits

- **Exports**: export searches as JSON or CSV from the audit log page, or pull them with the REST API, and store them with your audit records.
- **Retention**: the 180-day window is not enough for most compliance needs, so the stream to your own storage is the long-term record.
- **Access**: decide who can read the logs. Organization owners read the organization audit log; enterprise owners read the enterprise log. In your SIEM, restrict access to the people who investigate.

## Worked example

This call searches the enterprise audit log on Enterprise Cloud for owner role changes in one organization, and prints who did what to whom:

```bash
gh api "enterprises/my-enterprise/audit-log?phrase=action:org.update_member+org:my-org" \
  --jq '.[] | {actor, user, action, "@timestamp"}'
```

Each result names the actor who changed the role, the user whose role changed, and the time in milliseconds since 1970. If the actor is unexpected, check the same actor's other events next.

## Try it

1. In an organization you own, open **Settings > Logs > Audit log**.
2. Search `action:org.update_member` and then `action:repo.access` and read any results.
3. Select **Export** and download the results as JSON.
4. Clean up: delete the exported file when you have read it.

## Exam tips

- New owners: `org.update_member` in an organization, `business.add_admin` in an enterprise.
- API request events (`api.request`) exist only in the **audit log stream** of an Enterprise Cloud enterprise, after you enable them.
- To trace a leaked token, search by `hashed_token`.
- The audit log keeps 180 days of events and seven days of Git events; streaming keeps evidence longer.

## Key terms

- **SIEM**: a system that collects logs from many sources for search, dashboards and alerts.
- **API request event**: a streamed `api.request` audit event for one API call.
- **Hashed token**: the SHA-256 hash of a token (base64-encoded), used to find its events without exposing it.
- **Runaway integration**: automation that makes far more API calls than it needs.
