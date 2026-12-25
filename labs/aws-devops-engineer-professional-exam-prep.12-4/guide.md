# Lab: Who is causing it? CloudWatch Contributor Insights and Logs Insights on API logs

## Goal

When errors spike, the first question is "which path, client or host?". Create a **Contributor Insights** rule that ranks the top contributors to server errors in a log group in near real time, then answer the follow-up questions with **CloudWatch Logs Insights** queries.

## Where and cost

- Your own AWS account: AWS CloudShell and the CloudWatch console in us-east-1.
- About 30 minutes.
- Cost: a few cents. A Contributor Insights rule is charged per rule per month (by the hour while it exists) plus per million log events matched; Logs Insights charges per GB scanned, and you scan a few KB. Delete the rule at the end.

## Before you start

- Watch the lessons "CloudWatch at scale: metric streams, anomaly detection and Contributor Insights" and "CloudWatch Logs: log groups, retention, metric filters, subscriptions and Logs Insights".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A log group with API access logs

```bash
aws logs create-log-group --log-group-name /dop/api
aws logs put-retention-policy --log-group-name /dop/api --retention-in-days 1
aws logs create-log-stream --log-group-name /dop/api --log-stream-name gw-1
gen() {
  for i in $(seq 1 120); do
    P=/orders; [ $((i % 4)) -eq 0 ] && P=/search; [ $((i % 9)) -eq 0 ] && P=/payments
    C=client-$((RANDOM % 5)); S=200
    [ "$P" = "/payments" ] && [ $((RANDOM % 3)) -ne 0 ] && S=503
    [ "$C" = "client-3" ] && [ $((RANDOM % 4)) -eq 0 ] && S=500
    echo "{\"timestamp\":$(date +%s%3N),\"message\":\"{\\\"path\\\":\\\"$P\\\",\\\"client\\\":\\\"$C\\\",\\\"status\\\":$S,\\\"ms\\\":$((RANDOM % 700 + 30))}\"}"
  done | jq -s .
}
gen > batch.json
aws logs put-log-events --log-group-name /dop/api --log-stream-name gw-1 --log-events file://batch.json --query rejectedLogEventsInfo
```

Output: `null`. Each event is a JSON access log line, such as `{"path":"/payments","client":"client-2","status":503,"ms":231}`. Two problems are hidden in the data: `/payments` fails often, and `client-3` gets more 500s than the others.

## Step 2: A Contributor Insights rule for server errors

```bash
cat > rule.json <<'JSON'
{"Schema":{"Name":"CloudWatchLogRule","Version":1},
 "LogGroupNames":["/dop/api"],
 "LogFormat":"JSON",
 "Contribution":{"Keys":["$.path","$.client"],"Filters":[{"Match":"$.status","GreaterThan":499}]},
 "AggregateOn":"Count"}
JSON
aws cloudwatch put-insight-rule --rule-name dop-top-5xx --rule-state ENABLED --rule-definition file://rule.json
```

The rule counts log events with a status of 500 or more, grouped by path and client. It evaluates new events as they arrive, so send a few more batches now:

```bash
for n in 1 2 3; do gen > batch.json; aws logs put-log-events --log-group-name /dop/api --log-stream-name gw-1 \
  --log-events file://batch.json --query rejectedLogEventsInfo --output text; sleep 20; done
sleep 60
aws cloudwatch get-insight-rule-report --rule-name dop-top-5xx \
  --start-time $(date -u -d '-15 minutes' +%Y-%m-%dT%H:%M:%SZ) --end-time $(date -u +%Y-%m-%dT%H:%M:%SZ) \
  --period 60 --max-contributor-count 5 \
  --query 'Contributors[].[Keys[0],Keys[1],ApproximateAggregateValue]' --output text
```

The top row is usually `/orders` with `client-3` (most traffic goes to `/orders`, and `client-3` fails a quarter of its requests everywhere), followed by `/search` with `client-3` and several `/payments` pairs with different clients. Exact numbers vary because the data is random. In the console, **CloudWatch > Insights > Contributor Insights > dop-top-5xx** draws the same ranking over time. A rule like this can also feed an alarm (with the `INSIGHT_RULE_METRIC` metric math function), for example when one contributor causes more than half of all errors.

## Step 3: Follow up with Logs Insights

```bash
li() { local id=$(aws logs start-query --log-group-name /dop/api \
    --start-time $(date -d '-30 minutes' +%s) --end-time $(date +%s) --query-string "$1" --query queryId --output text)
  sleep 5; aws logs get-query-results --query-id $id --query 'results[*][*].value' --output text; }
li 'filter status >= 500 | stats count(*) as errors by path | sort errors desc'
li 'filter path != "/payments" and status >= 500 | stats count(*) as errors by client | sort errors desc'
li 'stats count(*) as total, pct(ms, 99) as p99 by client | sort total desc'
```

- The first query ranks paths by errors, with `/payments` first.
- The second leaves `/payments` out and ranks clients by errors: `client-3` is first.
- The third shows each client's total requests and 99th percentile latency, to check whether `client-3` simply sends more traffic (it does not).

Contributor Insights watches continuously and cheaply for "who"; Logs Insights answers ad-hoc questions across all fields. Together they take you from an alarm to a root cause in minutes.

## Check your work

- `dop-top-5xx` ranked `/payments` and `client-3` among the top contributors to 5xx errors.
- The Logs Insights queries confirmed both with error counts, request totals and latency.

## Clean up

```bash
aws cloudwatch delete-insight-rules --rule-names dop-top-5xx
aws logs delete-log-group --log-group-name /dop/api
rm -f batch.json rule.json
```

## Troubleshooting

- **The report is empty:** the rule only sees events that arrive after it was created; send more batches and wait a minute.
- **`InvalidParameterException` on `put-insight-rule`:** check the JSON in `rule.json`, especially `"Schema"` and `"LogFormat":"JSON"`.
- **Logs Insights returns no rows:** the query was still running; increase `sleep 5` in `li()`.
