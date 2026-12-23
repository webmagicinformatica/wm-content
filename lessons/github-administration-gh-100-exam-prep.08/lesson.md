# API rate limits for personal access tokens, GitHub Apps and GITHUB_TOKEN

A nightly script that reports on every repository in your organization worked for months. Then the organization grew, and one morning the report is half empty. The log shows `403` responses with the message "API rate limit exceeded". Nothing is broken; the script asked for more than its credential is allowed in an hour. Knowing the limits for each kind of credential, and how to read them, lets you design automation that does not hit this wall.

## Two kinds of limit

- **Primary rate limits**: how many requests a credential may make **per hour**.
- **Secondary rate limits**: guards against bursts, such as too many requests at the same time or per minute, whatever your hourly budget.

## Primary REST API limits on GitHub.com

| Credential | Requests per hour |
|---|---|
| Unauthenticated | 60, counted per IP address |
| A user, including a personal access token | 5,000 |
| A GitHub App or OAuth app acting for a user, owned by a GitHub Enterprise Cloud organization, for members of that organization | 15,000 |
| GitHub App installation token | 5,000, plus 50 per repository above 20 and, for an organization installation, 50 per user above 20, up to 12,500 |
| GitHub App installation on a GitHub Enterprise Cloud organization | 15,000 |
| `GITHUB_TOKEN` in GitHub Actions | 1,000 per repository |
| `GITHUB_TOKEN` for resources of a GitHub Enterprise Cloud account | 15,000 per repository |

Points to notice:

- All your personal access tokens share **one** 5,000 budget, because the limit belongs to you, not to the token.
- A GitHub App's installation budget **grows** with the installation and is separate from any person's budget. That is why heavy automation belongs in a GitHub App.
- These numbers are documented and stable, but they can change. Check the current "Rate limits for the REST API" page before you plan around them.

## GraphQL uses points

The GraphQL API counts **points**, not requests. Each query has a cost based on how many objects it might return. A user gets 5,000 points per hour, with a budget separate from REST. A query can report its own cost through the `rateLimit` field (`limit`, `remaining`, `used`, `resetAt`).

## Secondary rate limits

Secondary limits stop a client from overloading GitHub, even with hourly budget left. On GitHub.com they include:

- no more than **100 concurrent requests**, shared between REST and GraphQL;
- no more than **900 points per minute** for one REST endpoint (a `GET` costs 1 point; a `POST`, `PATCH`, `PUT` or `DELETE` costs 5);
- limits on **CPU time** and on **content creation**, such as creating many issues or comments in a short time.

When you hit one, the response is `403` or `429` with a message naming the secondary limit. Then:

1. If there is a `retry-after` header, wait that many seconds.
2. If `x-ratelimit-remaining` is `0`, wait until the time in `x-ratelimit-reset`.
3. Otherwise wait at least one minute, then retry with **exponential backoff**, and give up after a set number of attempts.

Retrying straight away makes it worse; GitHub may ban an integration that keeps making requests while rate limited.

## Reading the headers

| Header | Meaning |
|---|---|
| `x-ratelimit-limit` | Your maximum requests per hour |
| `x-ratelimit-remaining` | Requests left in this window |
| `x-ratelimit-used` | Requests made in this window |
| `x-ratelimit-reset` | When the window resets, in UTC epoch seconds |
| `x-ratelimit-resource` | Which budget the request counted against, such as `core` or `graphql` |

You can also call `GET /rate_limit`. It does not count against your primary limit and shows every budget at once. In code, prefer the headers, because they describe the request you just made.

## Worked example

```bash
# Headers of one call (look for the x-ratelimit lines)
gh api -i /repos/my-org/docs-site --jq '.full_name'

# All budgets for the current credential
gh api rate_limit --jq '.resources.core'
```

The second command prints something like `{"limit":5000,"remaining":4987,"reset":1767225600,"used":13,"resource":"core"}`. With a GitHub App installation token on a large installation, `limit` is higher. Inside a workflow with `GITHUB_TOKEN`, it shows that token's per-repository budget.

## Staying within the limits

- **Conditional requests**: send the `ETag` from last time in `If-None-Match`. A `304 Not Modified` answer does not count against your primary limit when you are authenticated.
- **Webhooks instead of polling**: let GitHub tell you about changes.
- **GitHub Apps for heavy automation**: their budget grows with the installation.
- **Pagination**: ask for 100 items per page where the endpoint allows it.
- **Backoff and spacing**: make requests one after another rather than in parallel, and pause between write requests.

## GitHub Enterprise Server

On **GitHub Enterprise Server**, rate limits are **disabled by default**. The site administrator can turn them on in the Management Console, under **Rate Limiting** (**Enable HTTP API Rate Limiting**), and set limits for authenticated and unauthenticated requests. A script that runs fine on your server can still hit limits when it moves to GitHub.com.

## Try it

1. Open a Codespace or a terminal where `gh` is signed in.
2. Run `gh api rate_limit --jq '.resources | {core, graphql}'` and read both budgets.
3. Run `gh api -i /user --jq '.login'` and find the five `x-ratelimit` headers.
4. Run the `rate_limit` command again and note that `used` did not grow because of it.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- A personal access token gets **5,000** REST requests per hour; unauthenticated calls get **60**.
- `GITHUB_TOKEN` gets **1,000** requests per hour per repository (15,000 for GitHub Enterprise Cloud resources).
- GitHub App installation limits **grow** with repositories and users; that is the answer for heavy automation.
- For a secondary limit, honour **`retry-after`**, otherwise wait at least a minute and back off exponentially.
- On GHES, rate limits are **off by default** and set by the site administrator.

## Key terms

- **Primary rate limit**: the hourly request budget of a credential.
- **Secondary rate limit**: a limit on bursts, concurrency and expensive requests.
- **Points**: the cost unit for GraphQL and for some secondary limits.
- **Conditional request**: a request with `If-None-Match` or `If-Modified-Since` that can return `304 Not Modified`.
- **Exponential backoff**: waiting longer after each failed retry.
