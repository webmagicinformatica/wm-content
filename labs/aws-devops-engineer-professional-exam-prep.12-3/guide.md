# Lab: Central log archive: a subscription filter to Amazon Data Firehose, S3 and Athena

## Goal

Stream application logs out of CloudWatch Logs in near real time with a **subscription filter**, deliver them through **Amazon Data Firehose** (decompressed, one message per line) to S3, and query them with **Amazon Athena**. This is the building block of a central logging account: cheap long-term storage and SQL over every log.

## Where and cost

- Your own AWS account: the Firehose console and AWS CloudShell in us-east-1.
- About 40 minutes.
- Cost: a few cents at most. Firehose charges per GB ingested (plus a small charge for decompression), Athena charges per data scanned with a 10 MB minimum per query (a tiny fraction of a cent here), and the bucket holds a few KB. Delete the stream, the subscription and the bucket at the end.

## Before you start

- Watch the lessons "Real-time log processing: subscription filters, Kinesis, Firehose, Lambda, OpenSearch and central logging" and "Storing and analysing logs: KMS encryption, retention, S3 lifecycle, Athena and Amazon Quick Sight".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A bucket and a log group

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
B=dop-log-archive-$ACCOUNT
aws s3 mb s3://$B
aws logs create-log-group --log-group-name /dop/app
aws logs create-log-stream --log-group-name /dop/app --log-stream-name web-1
```

## Step 2: Create the Firehose stream (console)

1. Open **Amazon Data Firehose > Create Firehose stream**.
2. Source: **Direct PUT**. Destination: **Amazon S3**. Name: `dop-logs`.
3. Under **Transform records** (or **Decompress source records from Amazon CloudWatch Logs**): turn on **decompression**, and turn on **message extraction** so each record is the original log message instead of the CloudWatch Logs envelope.
4. Destination settings: bucket `dop-log-archive-...`. Turn on **New line delimiter**. S3 bucket prefix: `logs/`. S3 bucket error output prefix: `errors/`.
5. Buffer hints: **Buffer interval** `60` seconds, size as it is. (Zero buffering is possible too, but it writes many more small objects and S3 PUT requests.)
6. Keep **Create or update IAM role**, and choose **Create Firehose stream**. It becomes **Active** in a minute.

Console labels change from time to time; if yours differ, follow **Send CloudWatch Logs to Firehose** in the Amazon Data Firehose Developer Guide.

## Step 3: The subscription filter

CloudWatch Logs needs a role that lets it write to the stream:

```bash
FH=arn:aws:firehose:us-east-1:$ACCOUNT:deliverystream/dop-logs
aws iam create-role --role-name dop-logs-to-firehose --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"logs.amazonaws.com\"},\"Action\":\"sts:AssumeRole\",\"Condition\":{\"StringLike\":{\"aws:SourceArn\":\"arn:aws:logs:us-east-1:$ACCOUNT:*\"}}}]}" >/dev/null
aws iam put-role-policy --role-name dop-logs-to-firehose --policy-name put --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"firehose:PutRecord\",\"firehose:PutRecordBatch\"],\"Resource\":\"$FH\"}]}"
sleep 10
aws logs put-subscription-filter --log-group-name /dop/app --filter-name to-archive \
  --filter-pattern "" --destination-arn $FH --role-arn arn:aws:iam::$ACCOUNT:role/dop-logs-to-firehose
```

The last command prints nothing on success. An empty filter pattern sends every event; a pattern such as `{ $.level = "ERROR" }` would send only errors.

## Step 4: Write some logs

```bash
for i in $(seq 1 30); do
  L=INFO; [ $((i % 7)) -eq 0 ] && L=ERROR
  P=/checkout; [ $((i % 3)) -eq 0 ] && P=/search
  echo "{\"timestamp\":$(date +%s%3N),\"message\":\"{\\\"level\\\":\\\"$L\\\",\\\"path\\\":\\\"$P\\\",\\\"ms\\\":$((RANDOM % 900 + 50))}\"}"
done | jq -s . > events.json
aws logs put-log-events --log-group-name /dop/app --log-stream-name web-1 --log-events file://events.json \
  --query rejectedLogEventsInfo
```

Output: `null` (nothing rejected). Each message is a JSON line such as `{"level":"INFO","path":"/checkout","ms":412}`. Wait about two minutes for Firehose to flush its buffer, then:

```bash
aws s3 ls s3://$B/logs/ --recursive
aws s3 cp s3://$B/$(aws s3 ls s3://$B/logs/ --recursive | head -1 | awk '{print $4}') - | head -3
```

You see one or more objects under `logs/YYYY/MM/DD/HH/`, and their content is plain JSON lines: decompressed and unwrapped by Firehose.

## Step 5: Query with Athena

```bash
q() { local id=$(aws athena start-query-execution --query-string "$1" \
    --result-configuration OutputLocation=s3://$B/athena-results/ --query QueryExecutionId --output text)
  sleep 4; aws athena get-query-results --query-execution-id $id --query 'ResultSet.Rows[].Data[].VarCharValue' --output text; }
q "CREATE DATABASE IF NOT EXISTS dop_logs"
q "CREATE EXTERNAL TABLE IF NOT EXISTS dop_logs.app (level string, path string, ms int) ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe' LOCATION 's3://$B/logs/'"
q "SELECT path, count(*) AS requests, sum(CASE WHEN level='ERROR' THEN 1 ELSE 0 END) AS errors, max(ms) AS worst_ms FROM dop_logs.app GROUP BY path"
```

The last query prints a header and a row for `/checkout` and `/search` with request counts, errors and the slowest request. In a real archive you would add partitions (or partition projection) on the date folders so queries scan only the days they need, and an S3 lifecycle rule to move old logs to cheaper storage.

## Check your work

- Log events written to `/dop/app` arrived in S3 as plain JSON lines within a few minutes.
- Athena returned per-path counts, errors and worst latency.

## Clean up

```bash
aws logs delete-subscription-filter --log-group-name /dop/app --filter-name to-archive
aws logs delete-log-group --log-group-name /dop/app
aws firehose delete-delivery-stream --delivery-stream-name dop-logs
aws logs delete-log-group --log-group-name /aws/kinesisfirehose/dop-logs 2>/dev/null
q "DROP TABLE dop_logs.app"; q "DROP DATABASE dop_logs"
aws iam delete-role-policy --role-name dop-logs-to-firehose --policy-name put
aws iam delete-role --role-name dop-logs-to-firehose
aws s3 rb s3://$B --force
```

Then in **IAM > Roles**, delete the role the Firehose console created (its name starts with `KinesisFirehoseServiceRole-dop-logs`).

## Troubleshooting

- **`put-subscription-filter` fails with `Could not deliver test message`:** the role is not ready or its trust policy is wrong; wait 30 seconds and retry.
- **Nothing in S3 after five minutes:** look under `errors/` in the bucket and at the stream's **Monitoring** tab; a missing decompression setting sends unreadable gzip records.
- **Athena returns only a header:** the table location must end in `logs/`; check with `q "SHOW CREATE TABLE dop_logs.app"`.
- **Athena results are empty because the query was still running:** increase `sleep 4` in `q()`.
