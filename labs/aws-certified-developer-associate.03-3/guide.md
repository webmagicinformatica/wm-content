# Lab: Tune Lambda memory and see cold starts, concurrency and throttling

**Goal:** measure how memory changes a CPU-bound Lambda function's duration and cost, read cold start time in the `REPORT` line, find your account's concurrency limit, and cause throttling on purpose so you recognise `TooManyRequestsException` and the `Throttles` metric.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudWatch console (us-east-1). About 25 minutes. About 50 short invocations, even at 1,769 MB, use a few hundred GB-seconds at most, fit within the Lambda always-free allowance; anything beyond is a fraction of a cent, deducted from your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab.

## 1. A CPU-bound function

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
ROLE_ARN=$(aws iam create-role --role-name dva-tune-role --assume-role-policy-document file://lambda-trust.json \
  --query Role.Arn --output text)
aws iam attach-role-policy --role-name dva-tune-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
cat > app.py <<'EOF'
import time


def lambda_handler(event, context):
    if event.get("sleep"):
        time.sleep(event["sleep"])  # used later to hold executions open
        return {"slept": event["sleep"]}
    n, count = 2, 0
    while count < 5000:  # find the first 5,000 primes: pure CPU work
        if all(n % p for p in range(2, int(n ** 0.5) + 1)):
            count += 1
        n += 1
    return {"last_prime": n - 1}
EOF
zip -q fn.zip app.py
sleep 10
aws lambda create-function --function-name dva-tune --runtime python3.13 --handler app.lambda_handler \
  --role $ROLE_ARN --zip-file fileb://fn.zip --timeout 60 --memory-size 128 --query State --output text
aws lambda wait function-active-v2 --function-name dva-tune
```

## 2. Read the REPORT line

`--log-type Tail` returns the last 4 KB of the invocation's log, base64-encoded:

```bash
run() { aws lambda invoke --function-name dva-tune --payload '{}' --cli-binary-format raw-in-base64-out \
  --log-type Tail out.json --query LogResult --output text | base64 -d | grep REPORT; }
run
run
```

Each `REPORT` line shows `Duration`, `Billed Duration`, `Memory Size` and `Max Memory Used`. The **first** call also shows `Init Duration`: that is the **cold start**, the time to create the execution environment and run the code outside the handler. The second call reuses the warm environment, so `Init Duration` is gone.

## 3. More memory, more CPU

Lambda gives CPU in proportion to memory: at 1,769 MB a function gets the equivalent of one full vCPU.

```bash
for mem in 128 512 1024 1769; do
  aws lambda update-function-configuration --function-name dva-tune --memory-size $mem --query MemorySize --output text >/dev/null
  aws lambda wait function-updated-v2 --function-name dva-tune
  run >/dev/null   # first call after a change is a cold start; skip it
  echo "$mem MB: $(run | grep -o 'Billed Duration: [0-9]* ms')"
done
```

Write the four numbers in a table and work out the compute for each: memory in GB × billed seconds. For example, if 128 MB takes 14,000 ms, that is 0.125 × 14 = 1.75 GB-seconds; if 1,769 MB takes 1,000 ms, that is about 1.73 × 1 = 1.73 GB-seconds. Your numbers will differ.

For CPU-bound code, more memory often costs about the same, or even less, and finishes many times faster. Above about 1,769 MB, single-threaded Python stops getting faster, because extra vCPUs only help code that uses several threads or processes. For I/O-bound code (waiting on a database or an API), more memory helps much less. Tools such as AWS Lambda Power Tuning automate this test.

Set the function back to 512 MB for the next steps:

```bash
aws lambda update-function-configuration --function-name dva-tune --memory-size 512 --query MemorySize --output text
aws lambda wait function-updated-v2 --function-name dva-tune
```

## 4. Find your concurrency limit

```bash
aws lambda get-account-settings --query 'AccountLimit.[ConcurrentExecutions,UnreservedConcurrentExecutions]' --output text
```

Two numbers: the Region's concurrency limit and the part not reserved by any function. Many new accounts start at **10**; established accounts usually have **1000**.

## 5. Cause throttling

Each call in this step sleeps 5 seconds, so 15 calls at once need 15 concurrent executions.

**If your limit is 1000**, reserve a concurrency of 2 for this function. Reserved concurrency is both a guarantee and a cap:

```bash
aws lambda put-function-concurrency --function-name dva-tune --reserved-concurrent-executions 2
```

**If your limit is 10**, skip that command: you can't reserve concurrency while the account limit is that low, because Lambda keeps a minimum unreserved pool. The account limit itself will throttle the burst.

Now send 15 calls at once:

```bash
for i in $(seq 1 15); do
  aws lambda invoke --function-name dva-tune --payload '{"sleep": 5}' --cli-binary-format raw-in-base64-out \
    out-$i.json > /dev/null 2> err-$i.txt &
done; wait
echo "succeeded: $(grep -l slept out-*.json 2>/dev/null | wc -l)  throttled: $(grep -l TooManyRequests err-*.txt | wc -l)"
```

Some calls succeed and the rest fail with `TooManyRequestsException` (HTTP 429): Lambda had no execution environment free within the limit. The CLI retries throttled calls a few times, so the numbers vary. Synchronous callers get the error back; asynchronous invocations and event source mappings retry for you.

Open **CloudWatch**, **Metrics**, **All metrics**, **Lambda**, **By Function Name**, and graph `Throttles` and `ConcurrentExecutions` for `dva-tune` with statistic **Sum** and **Maximum**, period **1 minute**.

The fixes, depending on the cause: reserve concurrency for critical functions, raise the account quota in **Service Quotas**, put a queue in front so bursts are absorbed, and for latency-sensitive functions use **provisioned concurrency**, which keeps environments initialised in advance (no cold starts) and is charged while it is configured.

## Check your work

- You saw `Init Duration` on the first call and not on the second.
- Your table shows billed duration falling as memory rises, and you compared the GB-seconds.
- The burst produced `TooManyRequestsException`, and CloudWatch shows `Throttles` for `dva-tune`.

## Clean up

```bash
aws lambda delete-function-concurrency --function-name dva-tune 2>/dev/null
aws lambda delete-function --function-name dva-tune
aws iam detach-role-policy --role-name dva-tune-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-tune-role
aws logs delete-log-group --log-group-name /aws/lambda/dva-tune
rm -f lambda-trust.json app.py fn.zip out*.json err-*.txt
```

## Troubleshooting

- **`InvalidParameterValueException: The role defined for the function cannot be assumed by Lambda`**: wait 10 seconds and run `create-function` again.
- **`ResourceConflictException` on `update-function-configuration`**: the previous update is still in progress; run the `wait function-updated-v2` command and try again.
- **`put-function-concurrency` fails saying unreserved concurrency would fall below its minimum**: your account limit is low; follow the "limit is 10" path.
- **Nothing is throttled**: your limit is higher than 15 and you skipped the reserved concurrency; run `put-function-concurrency` with 2 and repeat the burst.
- **The 128 MB call times out**: raise the timeout with `--timeout 120`, or lower the prime count to 2,000.
