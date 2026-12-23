# Selectors and label matchers: =, !=, =~ and !~

A web service has a request counter with labels for method, path and status code, across six instances. Typing just the metric name returns dozens of series. You only want the server errors from `GET` and `POST` requests. Label matchers are how you ask for exactly that, and a few of their rules surprise people the first time.

## What a selector is

An **instant vector selector** is a metric name, optionally followed by a list of **label matchers** in curly braces:

```promql
http_requests_total{job="api", method="GET"}
```

Each matcher tests one label. A series is selected only when **every** matcher is true for it, so adding matchers always narrows the result. The same selector with `[5m]` after it becomes a range vector selector; the matchers work the same way.

## The four matchers

| Matcher | Meaning | Example |
|---|---|---|
| `=` | label equals the string exactly | `method="GET"` |
| `!=` | label does not equal the string | `method!="GET"` |
| `=~` | label matches the regular expression | `code=~"5.."` |
| `!~` | label does not match the regular expression | `path!~"/health.*"` |

Equality matchers compare whole strings and are case-sensitive: `method="get"` does not match `GET`.

## Regular expressions are fully anchored

Regex matchers use Google's **RE2** syntax, and they are **fully anchored**. Prometheus treats `code=~"5.."` as `code=~"^5..$"`. The pattern must match the whole label value, not just part of it.

- `code=~"5.."` matches `500` and `503`, but not `1500` or `5000`.
- `path=~"/api"` matches only the exact value `/api`. To match everything under it, write `path=~"/api.*"`.
- Alternatives use `|`: `method=~"GET|POST"` matches either method.
- A dot matches any character. To match a literal dot, escape it with a backslash; inside a PromQL string you write two: `instance=~"web\\.example\\.com:.*"`.
- RE2 supports the `(?i)` flag for a case-insensitive match: `method=~"(?i)get"`.

Learners used to `grep` often expect a partial match. In PromQL, add `.*` on the side you want to leave open.

## Selecting by metric name

The metric name is stored in the special label `__name__`, so you can match it like any other label:

```promql
{__name__=~"node_network_.*_bytes_total"}
```

This returns every node exporter network byte counter. There is one safety rule: a selector must contain a metric name **or at least one matcher that does not match the empty string**. That stops a query from selecting every series in the database by accident.

- `{job=~".*"}` is rejected, because `.*` also matches an empty value.
- `{job=~".+"}` is accepted, because `.+` needs at least one character.
- `{__name__=~"node_.*"}` is accepted, because no series has an empty name.

## Matching a missing label

In Prometheus, a label with an empty value and a missing label are the same thing. So a matcher that accepts the empty string also selects series that **do not have** the label at all.

- `http_requests_total{route=""}` returns the series with no `route` label.
- `http_requests_total{route!=""}` returns only the series that have one.

This is useful for finding series that a relabeling rule or an older version of an app forgot to label.

## UTF-8 metric and label names

Prometheus 3 accepts metric and label names with characters outside the traditional set, such as the dots common in OpenTelemetry names. Put such a name in double quotes inside the braces:

```promql
{"http.server.request.duration", "service.name"="checkout"}
```

The first quoted string without a matcher is the metric name. Names that follow the traditional rules (letters, digits, underscores and colons, not starting with a digit) still work without quotes.

## Worked example

Start with every request counter series, then narrow it step by step:

```promql
http_requests_total{job="api"}
http_requests_total{job="api", code=~"5.."}
http_requests_total{job="api", code=~"5..", method=~"GET|POST"}
http_requests_total{job="api", code=~"5..", method=~"GET|POST", path!~"/health.*"}
```

1. The first line returns every series of the `api` job.
2. The second keeps only server errors: `500`, `502`, `503` and so on.
3. The third keeps only `GET` and `POST` among those.
4. The fourth removes the health-check paths.

Each line returns a subset of the one before it.

## Try it

1. Open the Prometheus Query page and run `prometheus_http_requests_total` in the Table tab. Count the series.
2. Run `prometheus_http_requests_total{code="200"}`, then `{code!="200"}` with the same metric name. The two counts add up to the first one.
3. Run `prometheus_http_requests_total{handler=~"/api.*"}`, then `{handler=~"/api"}`. The second returns nothing, because the regex is anchored.
4. Run `{__name__=~"prometheus_http_.*"}` to list the series of several metrics at once.
5. Run `{job=~".*"}` and read the error about matchers that match the empty string.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Regex matchers are fully anchored: `=~"5.."` does not match `1500`, and `=~"api"` does not match `api-v2`.
- `label=""` selects series without that label; `label!=""` selects series that have it.
- A selector needs a metric name or one matcher that cannot match the empty string; `{job=~".*"}` is invalid.
- `{__name__="x"}` is the same as writing the name `x` in front of the braces.
- All matchers in a selector must be true for a series to be selected.

## Key terms

- **Selector**: a metric name and label matchers that choose series.
- **Label matcher**: one test on one label, using `=`, `!=`, `=~` or `!~`.
- **Fully anchored**: the regular expression must match the whole label value.
- **RE2**: the regular expression syntax Prometheus uses.
- **`__name__`**: the internal label that holds the metric name.
