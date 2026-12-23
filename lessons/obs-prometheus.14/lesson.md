# Time in PromQL: offset, @, the lookback window and staleness

Your request rate looks high this afternoon. Is it actually unusual, or is it always like this on a weekday? To answer, you need the same query for an earlier time, side by side with now. PromQL gives you two modifiers for that, `offset` and `@`. To use them well, it also helps to know how Prometheus picks a value for a given moment, and how it notices that a series has gone away.

## Every query has an evaluation time

Each PromQL expression is evaluated **at a timestamp**. An instant query uses one timestamp, usually "now". A range query, which draws a graph, evaluates the expression at every step between its start and end. Selectors look backwards from that evaluation time.

## The lookback window

Scrapes happen every 15 seconds or every minute, so there is almost never a sample exactly at the evaluation time. For an **instant vector selector**, Prometheus takes the most recent sample of each series within the **lookback window**, which is **5 minutes** by default. A series whose newest sample is older than that is left out of the result.

The window can be changed with the `--query.lookback-delta` flag, or per request with the `lookback_delta` API parameter, but the default suits most setups.

## Staleness markers

If the lookback were the only rule, a series that disappeared would keep returning its last value for 5 more minutes. That is not what happens. When a series that was present in the previous scrape is missing from the next one, or its target disappears from service discovery, Prometheus writes a **staleness marker** for it. From that point, queries return **no value** for the series straight away.

So a stopped container or a removed label combination drops out of graphs at once, not 5 minutes later. If the series comes back, new samples make it visible again. One exception: for samples that carry an explicit timestamp from the exporter, the last value can still be returned for up to the lookback window.

## Range windows are left-open

A range vector selector such as `[5m]` selects the samples from the 5 minutes **before** the evaluation time. In Prometheus 3, the window is **left-open and right-closed**: a sample exactly at the start of the window is excluded, and a sample exactly at the evaluation time is included. Prometheus 2 included both ends.

This rarely matters, except with a window equal to the scrape interval. With a 1-minute scrape interval, `rate(x[1m])` often sees only one sample in Prometheus 3, and `rate` needs two. Use a window of several scrape intervals.

## The offset modifier

`offset` shifts the evaluation time **back** for one selector:

```promql
http_requests_total offset 1h
rate(http_requests_total[5m] offset 1h)
```

The first returns each counter's value one hour ago. The second returns the per-second rate over the 5 minutes that ended one hour ago. Rules to remember:

- `offset` goes **straight after the selector** (after the range, if there is one). `sum(http_requests_total offset 1h)` is valid; `sum(http_requests_total) offset 1h` is not.
- It applies only to the selector it follows, so you can compare two times in one expression.
- A negative offset, such as `offset -1h`, looks forward in time, which is useful only in queries about the past.

## The @ modifier

`@` pins a selector to an **absolute** time, given as a Unix timestamp in seconds:

```promql
http_requests_total @ 1767225600
```

This returns the value at that moment, whatever the evaluation time. In a range query, `@ start()` and `@ end()` pin the selector to the start or end of the graph's range. A common use is ranking: `topk(5, rate(x[5m] @ end()))` picks the top five series as they were at the end of the graph, so the same five lines are drawn across the whole range. In an instant query, `start()` and `end()` both mean the evaluation time.

`@` and `offset` can be combined, in either order, with the same result: `x @ 1767225600 offset 5m` is the value five minutes before that timestamp.

## Worked example: week over week

To compare this week's request rate with the same moment last week:

```promql
sum(rate(http_requests_total[5m]))
/
sum(rate(http_requests_total[5m] offset 1w))
```

The top half is the current rate. The bottom half is the rate exactly one week earlier. A result of `1.25` means traffic is 25% higher than at the same time last week; `0.5` means it has halved. Because both halves are summed, the labels match and the division works. The same pattern with `offset 1d` compares with yesterday; weekends and holidays can make such comparisons misleading, so compare like with like.

## Try it

1. Open the Prometheus Query page and run `prometheus_http_requests_total` in the Table tab. Note one series' value.
2. Run `prometheus_http_requests_total offset 5m` and compare: the counters are lower, because they are five minutes older.
3. In the Graph tab, run `rate(prometheus_http_requests_total[5m])` and the same expression with `offset 10m`. The second line has the same shape, shifted ten minutes to the right.
4. Run `time()` in the Table tab, subtract 3600 from the value, and run `up @ <that number>` to see which targets were up an hour ago.

Nothing is created, so there is nothing to clean up.

## Exam tips

- The default lookback window for instant vector selectors is 5 minutes.
- Staleness markers make a vanished series disappear from results at once, not after 5 minutes.
- `offset` and `@` follow the selector directly; `sum(x) offset 1h` is a syntax error.
- In Prometheus 3, range windows are left-open: a sample exactly at the window's start is excluded.
- `@ start()` and `@ end()` refer to the start and end of a range query.

## Key terms

- **Evaluation time**: the timestamp at which an expression is calculated.
- **Lookback window (lookback delta)**: how far back an instant selector looks for a sample; 5 minutes by default.
- **Staleness marker**: a special sample written when a series disappears, so it stops being returned.
- **offset**: a modifier that shifts a selector's time back by a duration.
- **@ modifier**: a modifier that pins a selector to an absolute Unix timestamp.
- **Left-open window**: a range that excludes its start and includes its end.
