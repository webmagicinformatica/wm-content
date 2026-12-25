# Lab: A metric math alarm, missing data and a composite alarm that cuts noise

**Goal:** publish custom application metrics. Alarm on an **error rate** computed with **metric math** rather than on a raw count, and choose how the alarm treats **missing data**. Then combine two alarms into a **composite alarm** that only goes off when errors **and** latency are both bad, and read the alarm history to see why each state changed.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudWatch console, Region us-east-1. About 25 minutes. Custom metrics are charged per metric per month, prorated by the hour; standard alarms, metric math alarms and composite alarms are charged per alarm per month, also prorated. The three metrics and three alarms in this lab, kept for under an hour, cost about a cent on your credits. Delete them at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: Publish application metrics

A small loop publishes one data point a minute for three metrics in the namespace `SOA/Shop`: requests, errors and p90 latency. You control the values with a file, `mode`:

```bash
echo normal > mode
states() {
  aws cloudwatch describe-alarms --alarm-name-prefix soa-shop- --alarm-types MetricAlarm CompositeAlarm \
    --query '[MetricAlarms[].[AlarmName, StateValue], CompositeAlarms[].[AlarmName, StateValue]][]' --output text
}
waitfor() {  # waitfor <alarm> <state>: check every 30 seconds, for up to 10 minutes
  for i in $(seq 20); do
    s=$(aws cloudwatch describe-alarms --alarm-names $1 --alarm-types MetricAlarm CompositeAlarm \
      --query '[MetricAlarms[0].StateValue, CompositeAlarms[0].StateValue] | [0]' --output text)
    echo "$(date +%T) $1 $s"; [ "$s" = "$2" ] && return; sleep 30
  done
}
cat > publish.sh <<'EOF'
#!/bin/bash
while true; do
  case $(cat mode) in
    normal)   R=1000; E=5;   L=180 ;;
    errors)   R=1000; E=120; L=190 ;;
    bad)      R=1000; E=120; L=900 ;;
    silent)   sleep 60; continue ;;
  esac
  aws cloudwatch put-metric-data --namespace SOA/Shop --metric-data \
    "MetricName=Requests,Value=$R,Unit=Count" "MetricName=Errors,Value=$E,Unit=Count" \
    "MetricName=LatencyP90,Value=$L,Unit=Milliseconds"
  echo "$(date +%T) $(cat mode) requests=$R errors=$E latency=$L"
  sleep 60
done
EOF
chmod +x publish.sh
nohup ./publish.sh > publish.log 2>&1 &
echo $! > publish.pid
sleep 5; cat publish.log
```

You see one line such as `10:02:11 normal requests=1000 errors=5 latency=180`. The two small functions, `states` and `waitfor`, show the alarms' states and wait for a state change; you use them below. The loop keeps running in the background. Change its behaviour at any time with `echo errors > mode` and similar commands.

## Part 2: An error-rate alarm with metric math

An alarm on the raw `Errors` count would go off whenever traffic grows. An alarm on the **rate** (errors as a percentage of requests) doesn't:

```bash
cat > error-rate.json <<'EOF'
[
  {"Id": "e", "MetricStat": {"Metric": {"Namespace": "SOA/Shop", "MetricName": "Errors"}, "Period": 60, "Stat": "Sum"}, "ReturnData": false},
  {"Id": "r", "MetricStat": {"Metric": {"Namespace": "SOA/Shop", "MetricName": "Requests"}, "Period": 60, "Stat": "Sum"}, "ReturnData": false},
  {"Id": "rate", "Expression": "100 * e / r", "Label": "Error rate (%)", "ReturnData": true}
]
EOF
aws cloudwatch put-metric-alarm --alarm-name soa-shop-error-rate \
  --metrics file://error-rate.json --comparison-operator GreaterThanThreshold --threshold 5 \
  --evaluation-periods 2 --datapoints-to-alarm 2 --treat-missing-data missing
aws cloudwatch put-metric-alarm --alarm-name soa-shop-latency \
  --namespace SOA/Shop --metric-name LatencyP90 --statistic Maximum --period 60 \
  --comparison-operator GreaterThanThreshold --threshold 500 \
  --evaluation-periods 2 --datapoints-to-alarm 2 --treat-missing-data missing
```

Both alarms need **2 out of 2** one-minute periods above the threshold, so a single spike doesn't wake anyone. `ReturnData: true` marks the expression the alarm watches; the two raw metrics only feed it.

## Part 3: A composite alarm

```bash
aws cloudwatch put-composite-alarm --alarm-name soa-shop-customer-impact \
  --alarm-rule 'ALARM("soa-shop-error-rate") AND ALARM("soa-shop-latency")' \
  --alarm-description "Errors and slow responses together: customers are affected"
```

In a real setup, only the composite alarm would have an **action** (for example an SNS topic that pages the on-call engineer). The two child alarms would have no actions. Elevated errors on their own, or slow responses on their own, become dashboard signals rather than pages. Rules can use `AND`, `OR`, `NOT` and the states `ALARM`, `OK` and `INSUFFICIENT_DATA`.

Wait about 3 minutes, then check all three:

```bash
sleep 180
states
```

All three are `OK`. If one still says `INSUFFICIENT_DATA`, wait another minute: the alarms need two data points first.

## Part 4: Errors alone, then errors and latency

```bash
echo errors > mode
waitfor soa-shop-error-rate ALARM
states
```

It takes 3 to 5 minutes: the loop's next data point can be up to a minute away, the alarm needs two breaching minutes, and CloudWatch evaluates a little after each minute ends.

`soa-shop-error-rate` is now `ALARM` (12% errors), but latency is fine, so `soa-shop-customer-impact` stays `OK`: no page. Now make latency bad too:

```bash
echo bad > mode
waitfor soa-shop-customer-impact ALARM
states
```

All three are `ALARM`. The composite alarm went off only when both conditions were true.

## Part 5: Missing data

Stop sending data, as if the application had crashed and stopped reporting:

```bash
echo silent > mode
waitfor soa-shop-error-rate INSUFFICIENT_DATA
states
```

This takes several minutes, up to about 10. With `--treat-missing-data missing`, the alarm doesn't count missing points as good or bad, and it only leaves `ALARM` when **every** point in its evaluation range is missing. CloudWatch looks back over more points than the 2 evaluation periods, and keeps re-evaluating the last data for a while after a metric stops. The error-rate and latency alarms end in `INSUFFICIENT_DATA`, and the composite alarm returns to `OK`, because its rule needs both children in `ALARM`. Nobody gets paged, and most people never look at `INSUFFICIENT_DATA`. A crashed app goes **quiet**. Choose the setting on purpose:

| `--treat-missing-data` | Missing points are treated as | Good for |
|---|---|---|
| `missing` (default) | neither; the alarm can go to INSUFFICIENT_DATA | metrics that always report |
| `notBreaching` | good | metrics that only report problems (an error count that's absent when there are none) |
| `breaching` | bad | heartbeat metrics: silence means trouble |
| `ignore` | the alarm keeps its current state | sparse metrics |

## Part 6: Read the history

```bash
aws cloudwatch describe-alarm-history --alarm-name soa-shop-customer-impact --history-item-type StateUpdate \
  --query 'AlarmHistoryItems[].[Timestamp, HistorySummary]' --output text
```

Each line shows when the state changed and why. In the console, open **CloudWatch**, **Alarms**, **All alarms**, choose `soa-shop-customer-impact`: the page shows the rule and the state of each child alarm. Open `soa-shop-error-rate` to see the graph of the error-rate expression against the threshold.

## Check your work

- `soa-shop-error-rate` went to `ALARM` on its own, while the composite stayed `OK`.
- With errors and latency both high, all three alarms were in `ALARM`.
- After the data stopped, the error-rate alarm moved to `INSUFFICIENT_DATA` and the composite alarm to `OK`.

## Clean up

```bash
kill $(cat publish.pid)
aws cloudwatch delete-alarms --alarm-names soa-shop-customer-impact
aws cloudwatch delete-alarms --alarm-names soa-shop-error-rate soa-shop-latency
rm -f mode publish.sh publish.log publish.pid error-rate.json
```

Delete the composite alarm first: CloudWatch won't delete an alarm that a composite alarm's rule still uses. Custom metrics can't be deleted. They stop being charged once no new data arrives, and CloudWatch expires them after 15 months.

## Troubleshooting

- **The loop stopped, or `publish.log` shows errors**: CloudShell ends the session, and its background jobs, after about 20 to 30 minutes without keyboard input. Run `nohup ./publish.sh > publish.log 2>&1 &` and `echo $! > publish.pid` again.
- **`put-composite-alarm` fails saying an alarm doesn't exist**: create the two metric alarms first; the names in the rule must match exactly, in double quotes.
- **`delete-alarms` fails for the child alarms**: delete `soa-shop-customer-impact` first.
- **`states: command not found`**: the functions are lost when CloudShell restarts; paste them from Part 1 again.
- **The error-rate alarm stays `INSUFFICIENT_DATA`**: check the metric names in `error-rate.json`, and that `publish.log` shows new lines every minute.
