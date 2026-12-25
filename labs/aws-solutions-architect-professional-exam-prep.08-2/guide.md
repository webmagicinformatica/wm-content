# Lab: A DynamoDB global table: replication lag, last-writer-wins conflicts and point-in-time recovery

## Goal

Turn a DynamoDB table into a **global table** across two Regions, measure how fast a write appears in the other Region, force a write conflict and see **last writer wins**, then protect the table with **point-in-time recovery** and restore a deleted item into a new table.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1 and us-west-2.
- About 40 minutes (a restore takes 10 to 20 of them).
- Cost: a few cents. On-demand capacity for a few dozen writes and their replicated writes, a few KB of storage and point-in-time recovery on that storage, and a restore of a few KB. Delete both tables at the end.

## Before you start

- Watch the lessons "Amazon DynamoDB: keys, capacity modes, indexes and global tables" and "Purpose-built databases: choosing the right database for the job".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Create the table and add a replica

```bash
aws dynamodb create-table --table-name sap-orders \
  --attribute-definitions AttributeName=pk,AttributeType=S --key-schema AttributeName=pk,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --query TableDescription.TableStatus --output text
aws dynamodb wait table-exists --table-name sap-orders
aws dynamodb update-table --table-name sap-orders \
  --replica-updates '[{"Create":{"RegionName":"us-west-2"}}]' --query TableDescription.TableStatus --output text
```

The first command prints `CREATING`, the last `UPDATING`. Adding a replica turns on DynamoDB Streams for you: replication reads the stream. Check until the replica is `ACTIVE` (a few minutes):

```bash
aws dynamodb describe-table --table-name sap-orders --query 'Table.Replicas[].[RegionName,ReplicaStatus]' --output text
```

## Step 2: Measure replication lag

```bash
aws dynamodb put-item --table-name sap-orders --item '{"pk":{"S":"order-1"},"status":{"S":"placed"}}'
for i in 1 2 3 4 5 6 7 8 9 10; do
  R=$(aws dynamodb get-item --region us-west-2 --table-name sap-orders --key '{"pk":{"S":"order-1"}}' --query Item.status.S --output text)
  echo "after ~${i}s: $R"; [ "$R" = "placed" ] && break; sleep 1
done
```

Within one or two seconds us-west-2 returns `placed` (`None` before that). Replication is asynchronous, so a read in the other Region straight after a write can miss it; that is the replication lag your RPO has to allow for. In CloudWatch, the metric `ReplicationLatency` (namespace `AWS/DynamoDB`) shows it per Region pair.

## Step 3: Force a conflict

Write different values for the same item in both Regions at the same moment:

```bash
aws dynamodb put-item --region us-east-1 --table-name sap-orders \
  --item '{"pk":{"S":"order-2"},"status":{"S":"shipped-from-east"}}' &
aws dynamodb put-item --region us-west-2 --table-name sap-orders \
  --item '{"pk":{"S":"order-2"},"status":{"S":"cancelled-in-west"}}' &
wait; sleep 5
for R in us-east-1 us-west-2; do
  echo "$R: $(aws dynamodb get-item --region $R --table-name sap-orders --key '{"pk":{"S":"order-2"}}' --query Item.status.S --output text)"
done
```

Both Regions show the **same** value, one of the two. Global tables with multi-Region eventual consistency resolve concurrent writes with **last writer wins**: the write with the later internal timestamp is kept everywhere, and the other is lost without an error. Designs avoid this by giving each item a "home" Region for writes, or by using conditional writes and version attributes. Global tables can also be created with **multi-Region strong consistency**, which rejects conflicting writes instead, at the cost of higher write latency and exactly three Regions (three replicas, or two replicas and a witness).

## Step 4: Turn on point-in-time recovery and delete an item

```bash
aws dynamodb update-continuous-backups --table-name sap-orders \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.PointInTimeRecoveryStatus' --output text
sleep 60
T=$(date -u +%Y-%m-%dT%H:%M:%SZ); echo $T
sleep 5
aws dynamodb delete-item --table-name sap-orders --key '{"pk":{"S":"order-1"}}'
```

The first command prints `ENABLED`. The deletion of `order-1` replicates to us-west-2 as well: a replica is not a backup, because mistakes replicate too. `$T` holds the time just before the delete; keep this CloudShell tab open.

## Step 5: Restore into a new table

Restore the table as it was at `$T`, just before the delete. The latest time you can restore to is usually about 5 minutes behind the current time, so first wait until `$T` is restorable (a few minutes):

```bash
until [ "$(aws dynamodb describe-continuous-backups --table-name sap-orders --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.LatestRestorableDateTime' --output text)" \> "$T" ]; do sleep 30; echo waiting; done
aws dynamodb restore-table-to-point-in-time --source-table-name sap-orders \
  --target-table-name sap-orders-restored --restore-date-time $T \
  --billing-mode-override PAY_PER_REQUEST --query TableDescription.TableStatus --output text
```

Output: `CREATING`. A restore always creates a new table, in this Region only and without the replica, streams or auto scaling settings of the source. Wait for it (10 to 20 minutes), then read the deleted item:

```bash
until [ "$(aws dynamodb describe-table --table-name sap-orders-restored --query Table.TableStatus --output text)" = ACTIVE ]; do sleep 30; echo restoring; done
aws dynamodb get-item --table-name sap-orders-restored --key '{"pk":{"S":"order-1"}}' --query Item.status.S --output text
```

Output: `placed`. If the restore call fails with `InvalidRestoreTimeException`, `$T` is outside the restorable window: check it with `aws dynamodb describe-continuous-backups --table-name sap-orders` and use a time between `EarliestRestorableDateTime` and `LatestRestorableDateTime` that is before the delete (wait a few minutes if `$T` is later than `LatestRestorableDateTime`).

## Check your work

- `sap-orders` has an `ACTIVE` replica in us-west-2 and an item written in us-east-1 appeared there within seconds.
- After the simultaneous writes, both Regions agreed on one value.
- `sap-orders-restored` contains `order-1`, which was deleted from the global table.

## Clean up

```bash
aws dynamodb delete-table --table-name sap-orders-restored --query TableDescription.TableStatus --output text
aws dynamodb update-table --table-name sap-orders \
  --replica-updates '[{"Delete":{"RegionName":"us-west-2"}}]' --query TableDescription.TableStatus --output text
```

Wait until the replica is gone (`describe-table ... --query Table.Replicas` returns `[]` or `None`, a few minutes), then:

```bash
aws dynamodb delete-table --table-name sap-orders --query TableDescription.TableStatus --output text
```

## Troubleshooting

- **`ValidationException` when adding the replica:** the table must have no other pending update; wait until `TableStatus` is `ACTIVE` and retry.
- **The us-west-2 read stays `None`:** the replica is still `CREATING`; wait until Step 1's check shows `ACTIVE`.
- **Lost `$T`:** set it by hand to a UTC time between enabling PITR and the delete, in the form `2026-12-24T10:15:00Z`.
- **`ResourceInUseException` deleting `sap-orders`:** the replica deletion has not finished yet.
