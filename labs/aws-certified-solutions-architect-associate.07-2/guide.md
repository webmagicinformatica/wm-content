# Lab: Route events by content with EventBridge rules, and schedule one with EventBridge Scheduler

**Goal:** create a custom **event bus**, write **event patterns** that match on content (a list of values and a numeric range), test a pattern before using it, route matching events to two SQS queues, and send a one-time message later with **EventBridge Scheduler**.

**Where and cost:** your own AWS account, in AWS CloudShell and the EventBridge console, Region us-east-1. About 25 minutes. Custom events cost US$1 per million, SQS costs US$0.40 per million requests, and EventBridge Scheduler includes 14 million free invocations a month; a few dozen events and messages cost a fraction of a cent on your credits.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab.

## Part 1: A bus and two queues

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUS_ARN=$(aws events create-event-bus --name saa-lab-orders --query EventBusArn --output text)
for q in big-eu-orders all-orders; do
  aws sqs create-queue --queue-name saa-lab-$q --query QueueUrl --output text
done
BIG_URL=$(aws sqs get-queue-url --queue-name saa-lab-big-eu-orders --query QueueUrl --output text)
ALL_URL=$(aws sqs get-queue-url --queue-name saa-lab-all-orders --query QueueUrl --output text)
```

## Part 2: Test an event pattern before using it

The pattern for "big orders from Germany or France": source and type must match exactly, `country` must be one of two values, and `total` must be 100 or more.

```bash
cat > big-eu.json <<'EOF'
{
  "source": ["saa.shop"],
  "detail-type": ["OrderPlaced"],
  "detail": {
    "country": ["DE", "FR"],
    "total": [{"numeric": [">=", 100]}]
  }
}
EOF
event() {  # $1 country, $2 total
  printf '{"id":"1","source":"saa.shop","detail-type":"OrderPlaced","account":"%s","time":"2026-12-25T10:00:00Z","region":"us-east-1","resources":[],"detail-version":"0","version":"0","detail":{"country":"%s","total":%s}}' "$ACCOUNT_ID" "$1" "$2"
}
for t in "DE 250" "FR 99" "US 500"; do
  set -- $t
  echo "$1 $2: $(aws events test-event-pattern --event-pattern file://big-eu.json --event "$(event $1 $2)" --query Result)"
done
```

Output: `DE 250: true`, `FR 99: false`, `US 500: false`. `test-event-pattern` checks a pattern against a sample event with no bus, rule or target involved: a cheap way to get patterns right. Patterns can also match prefixes (`{"prefix": "ORD-"}`), "anything but" values, and whether a field exists.

## Part 3: Rules and targets

```bash
for r in big-eu-orders all-orders; do
  QARN=arn:aws:sqs:us-east-1:$ACCOUNT_ID:saa-lab-$r
  RULE_ARN=arn:aws:events:us-east-1:$ACCOUNT_ID:rule/saa-lab-orders/saa-lab-$r
  QURL=$(aws sqs get-queue-url --queue-name saa-lab-$r --query QueueUrl --output text)
  cat > qpolicy.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"events.amazonaws.com\"},\"Action\":\"sqs:SendMessage\",\"Resource\":\"$QARN\",\"Condition\":{\"ArnEquals\":{\"aws:SourceArn\":\"$RULE_ARN\"}}}]}"}
EOF
  aws sqs set-queue-attributes --queue-url $QURL --attributes file://qpolicy.json
done
aws events put-rule --name saa-lab-big-eu-orders --event-bus-name saa-lab-orders \
  --event-pattern file://big-eu.json --query RuleArn --output text
aws events put-rule --name saa-lab-all-orders --event-bus-name saa-lab-orders \
  --event-pattern '{"source": ["saa.shop"]}' --query RuleArn --output text
for r in big-eu-orders all-orders; do
  aws events put-targets --rule saa-lab-$r --event-bus-name saa-lab-orders \
    --targets Id=queue,Arn=arn:aws:sqs:us-east-1:$ACCOUNT_ID:saa-lab-$r --query FailedEntryCount
done
```

Each queue's resource policy lets EventBridge send to it, but only on behalf of its own rule (`aws:SourceArn`). The `put-targets` output `0` means no target failed.

## Part 4: Send events and see where they went

```bash
cat > entries.json <<'EOF'
[
  {"Source": "saa.shop", "DetailType": "OrderPlaced", "EventBusName": "saa-lab-orders", "Detail": "{\"order\": 1, \"country\": \"DE\", \"total\": 250}"},
  {"Source": "saa.shop", "DetailType": "OrderPlaced", "EventBusName": "saa-lab-orders", "Detail": "{\"order\": 2, \"country\": \"FR\", \"total\": 99}"},
  {"Source": "saa.shop", "DetailType": "OrderPlaced", "EventBusName": "saa-lab-orders", "Detail": "{\"order\": 3, \"country\": \"US\", \"total\": 500}"},
  {"Source": "saa.shop", "DetailType": "OrderPlaced", "EventBusName": "saa-lab-orders", "Detail": "{\"order\": 4, \"country\": \"FR\", \"total\": 120}"}
]
EOF
aws events put-events --entries file://entries.json --query FailedEntryCount
sleep 5
for u in $BIG_URL $ALL_URL; do
  echo "$(basename $u): $(aws sqs get-queue-attributes --queue-url $u --attribute-names ApproximateNumberOfMessages --query Attributes.ApproximateNumberOfMessages --output text)"
done
aws sqs receive-message --queue-url $BIG_URL --max-number-of-messages 10 --query 'Messages[].Body' --output text \
  | python3 -c "import sys,json; [print(json.loads(l)['detail']) for l in sys.stdin.read().split('\t') if l.strip()]"
```

Output: `saa-lab-big-eu-orders: 2` and `saa-lab-all-orders: 4`, then the two big EU orders (1 and 4). One event can match several rules; each rule sends it to its own targets. The producer doesn't know who consumes its events: you add consumers by adding rules.

In the console, open **Amazon EventBridge**, **Rules**, choose the bus `saa-lab-orders`, then `saa-lab-big-eu-orders`: the **Event pattern** tab shows the pattern, and the **Monitoring** tab shows the matched events (`MatchedEvents`) after a few minutes.

## Part 5: Send a message later with EventBridge Scheduler

Scheduler runs one-time or recurring schedules (cron or rate), and calls a target directly. It needs a role:

```bash
cat > sched-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "scheduler.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name saa-lab-scheduler --assume-role-policy-document file://sched-trust.json --query Role.Arn --output text
aws iam put-role-policy --role-name saa-lab-scheduler --policy-name send --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"sqs:SendMessage\",\"Resource\":\"arn:aws:sqs:us-east-1:$ACCOUNT_ID:saa-lab-all-orders\"}]}"
sleep 10
AT=$(date -u -d '+2 minutes' +%Y-%m-%dT%H:%M:%S)
aws scheduler create-schedule --name saa-lab-reminder --schedule-expression "at($AT)" \
  --flexible-time-window Mode=OFF --action-after-completion DELETE \
  --target "{\"Arn\": \"arn:aws:sqs:us-east-1:$ACCOUNT_ID:saa-lab-all-orders\", \"RoleArn\": \"arn:aws:iam::$ACCOUNT_ID:role/saa-lab-scheduler\", \"Input\": \"{\\\"reminder\\\": \\\"check abandoned carts\\\"}\"}" \
  --query ScheduleArn --output text
echo "fires at $AT UTC"
```

The next block waits about two and a half minutes for the schedule to fire, then reads the queue:

```bash
sleep 150
aws sqs receive-message --queue-url $ALL_URL --max-number-of-messages 10 --query 'Messages[].Body' --output text | tr '\t' '\n' | grep reminder
aws scheduler get-schedule --name saa-lab-reminder 2>&1 | tail -1
```

You see `{"reminder": "check abandoned carts"}`, and `get-schedule` now fails with `ResourceNotFoundException`: `--action-after-completion DELETE` removed the one-time schedule after it ran. A recurring schedule would use, for example, `cron(0 9 ? * MON-FRI *)` with `--schedule-expression-timezone`.

## Check your work

- `test-event-pattern` returned `true` only for DE 250.
- `saa-lab-big-eu-orders` received 2 events and `saa-lab-all-orders` received 4.
- The scheduled reminder arrived in `saa-lab-all-orders`, and the schedule deleted itself.

## Clean up

```bash
for r in big-eu-orders all-orders; do
  aws events remove-targets --rule saa-lab-$r --event-bus-name saa-lab-orders --ids queue --query FailedEntryCount
  aws events delete-rule --name saa-lab-$r --event-bus-name saa-lab-orders
done
aws events delete-event-bus --name saa-lab-orders
aws sqs delete-queue --queue-url $BIG_URL
aws sqs delete-queue --queue-url $ALL_URL
aws scheduler delete-schedule --name saa-lab-reminder 2>/dev/null
aws iam delete-role-policy --role-name saa-lab-scheduler --policy-name send
aws iam delete-role --role-name saa-lab-scheduler
rm -f big-eu.json qpolicy.json entries.json sched-trust.json
```

## Troubleshooting

- **The queues stay at 0**: check the queue policy names the rule ARN exactly (`aws sqs get-queue-attributes --queue-url $BIG_URL --attribute-names Policy`), and that the events went to the `saa-lab-orders` bus, not `default`.
- **`test-event-pattern` fails with `InvalidEventPatternException`**: check `big-eu.json` is valid JSON; numeric matching needs a number in the event, not a string.
- **`create-schedule` fails with `ValidationException` about the role**: the role is a few seconds old; wait 10 seconds and run it again. If the time has passed, set `AT` again.
- **No reminder after 3 minutes**: the queue may hold it but `receive-message` returns up to 10 random messages; run the command again.
