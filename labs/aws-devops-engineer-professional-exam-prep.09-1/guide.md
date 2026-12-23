# Lab: Create a DynamoDB global table and test writes and reads in two Regions

**Goal:** Turn a DynamoDB table into a global table with replicas in two Regions, measure how quickly a write appears in the other Region, see how a write conflict resolves, and sketch the Route 53 failover records that would send users to the second Region.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, starting in US East (N. Virginia) `us-east-1` and adding US West (Oregon) `us-west-2`. About 25 minutes. Cents: on-demand requests and storage for a few items, with replicated writes billed in each Region. Check the current DynamoDB pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Open **CloudShell**. Commands below name the Region explicitly.

## Step 1: Create the table

1. Open **DynamoDB > Tables > Create table**.
2. Table name `dop-orders`, Partition key `orderId` (String).
3. Table settings **Customize settings**, Capacity mode **On-demand**. **Create table**.

CLI fallback:

```bash
aws dynamodb create-table --region us-east-1 --table-name dop-orders \
  --attribute-definitions AttributeName=orderId,AttributeType=S --key-schema AttributeName=orderId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --stream-specification StreamEnabled=true,StreamViewType=NEW_AND_OLD_IMAGES
aws dynamodb wait table-exists --region us-east-1 --table-name dop-orders
```

Global tables replicate through DynamoDB Streams. The console turns the stream on for you when you add a replica.

## Step 2: Add a replica in us-west-2

1. Open `dop-orders` and choose the **Global tables** tab, then **Create replica**.
2. Region **US West (Oregon)**. If the console asks for a consistency mode, keep the default, multi-Region eventual consistency. **Create replica**.
3. Wait until the replica status is **Active**. This takes a few minutes.

CLI fallback:

```bash
aws dynamodb update-table --region us-east-1 --table-name dop-orders --replica-updates '[{"Create":{"RegionName":"us-west-2"}}]'
aws dynamodb describe-table --region us-east-1 --table-name dop-orders --query 'Table.[GlobalTableVersion,Replicas]'
```

The output shows `2019.11.21`, the current global tables version, and the `us-west-2` replica with `ReplicaStatus` `ACTIVE` when it is ready.

## Step 3: Write in one Region, read in the other

```bash
aws dynamodb put-item --region us-east-1 --table-name dop-orders \
  --item '{"orderId":{"S":"o-1001"},"status":{"S":"NEW"}}'
start=$(date +%s%3N)
until [ "$(aws dynamodb get-item --region us-west-2 --table-name dop-orders --key '{"orderId":{"S":"o-1001"}}' --query Item.status.S --output text)" = "NEW" ]; do sleep 0.2; done
echo "Visible in us-west-2 after $(( $(date +%s%3N) - start )) ms"
```

The item usually appears within a second or two. Most of the measured time is the CLI call itself, so treat it as an upper bound: replication is asynchronous and typically fast.

## Step 4: Write the same item in both Regions at once

```bash
upd() { aws dynamodb update-item --region "$1" --table-name dop-orders --key '{"orderId":{"S":"o-1001"}}' \
  --update-expression "SET #s = :v" --expression-attribute-names '{"#s":"status"}' \
  --expression-attribute-values "{\":v\":{\"S\":\"$2\"}}"; }
upd us-east-1 SET-IN-EAST & upd us-west-2 SET-IN-WEST & wait
sleep 5
for r in us-east-1 us-west-2; do echo "$r: $(aws dynamodb get-item --region $r --table-name dop-orders --key '{"orderId":{"S":"o-1001"}}' --query Item.status.S --output text)"; done
```

Both Regions print the same value. With eventual consistency, DynamoDB resolves concurrent writes with last writer wins: the write with the later timestamp replaces the other everywhere. One update is silently lost, which is why designs often route all writes for one item to one Region.

## Step 5: Look at ReplicationLatency

1. Open **CloudWatch > Metrics > All metrics** in us-east-1.
2. Choose **DynamoDB**, then **ReceivingRegion, TableName**.
3. Select `ReplicationLatency` for `dop-orders` with ReceivingRegion `us-west-2`.
4. On **Graphed metrics** set Statistic **Average** and Period **1 minute**.

You see data points in milliseconds for the minutes when you wrote items. Add an alarm on this metric in production to catch replication delays.

## Step 6: Write the Route 53 failover records

Write this change batch to a file. Do not apply it: `example.com` is not your zone.

```bash
cat > failover.json <<'JSON'
{
  "Comment": "Example only: primary in us-east-1, secondary in us-west-2",
  "Changes": [
    { "Action": "CREATE",
      "ResourceRecordSet": { "Name": "api.example.com", "Type": "CNAME", "TTL": 60,
        "SetIdentifier": "primary-us-east-1", "Failover": "PRIMARY",
        "HealthCheckId": "11111111-2222-3333-4444-555555555555",
        "ResourceRecords": [ { "Value": "api-east.example.com" } ] } },
    { "Action": "CREATE",
      "ResourceRecordSet": { "Name": "api.example.com", "Type": "CNAME", "TTL": 60,
        "SetIdentifier": "secondary-us-west-2", "Failover": "SECONDARY",
        "ResourceRecords": [ { "Value": "api-west.example.com" } ] } }
  ]
}
JSON
```

How it works: Route 53 answers with the PRIMARY record while its health check passes. When the health check on the us-east-1 endpoint fails, Route 53 answers with the SECONDARY record, and clients reach us-west-2, where the global table already holds the data. You would apply it with `aws route53 change-resource-record-sets --hosted-zone-id <zone-id> --change-batch file://failover.json`.

## Check your work

- The item written in us-east-1 was readable in us-west-2 within seconds.
- After the concurrent updates, both Regions show the same single value.
- CloudWatch shows `ReplicationLatency` data points for `dop-orders`.

## Clean up

Delete the replica first, then the table:

```bash
aws dynamodb update-table --region us-east-1 --table-name dop-orders --replica-updates '[{"Delete":{"RegionName":"us-west-2"}}]'
aws dynamodb wait table-not-exists --region us-west-2 --table-name dop-orders
aws dynamodb wait table-exists --region us-east-1 --table-name dop-orders   # waits until it is ACTIVE again
aws dynamodb delete-table --region us-east-1 --table-name dop-orders
```

In the console, the same is **Global tables > select the replica > Delete replica**, then **Actions > Delete table**.
