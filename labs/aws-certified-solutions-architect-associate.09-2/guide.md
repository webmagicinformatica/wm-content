# Lab: Fail over an RDS Multi-AZ database and add a read replica

**Goal:** create a MySQL database on Amazon RDS with a **Multi-AZ** standby. Force a **failover** and watch the endpoint stay the same while it moves to the other Availability Zone. Then add a **read replica** and compare the two features: the standby is for availability, the replica is for read scaling.

**Where and cost:** your own AWS account, in AWS CloudShell, the RDS console and the CloudWatch console, Region us-east-1. About 50 minutes, most of it waiting for RDS. **This lab costs money**, covered by your Free Tier credits:

- A Multi-AZ `db.t4g.micro` costs about US$0.03 an hour, plus storage.
- The read replica costs about US$0.016 an hour.
- Storage (doubled for Multi-AZ) and the managed password secret in Secrets Manager (US$0.40 a month, prorated) add a few cents.
- The whole lab costs well under US$0.20 if you delete everything at the end.
- Multi-AZ isn't part of the RDS free usage, so don't leave it running.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab. The database goes into your **default VPC** and is not publicly accessible; you won't connect to it with a SQL client, because the lab is about where it runs.

## Part 1: Create a Multi-AZ database

```bash
aws rds create-db-instance --db-instance-identifier saa-lab-db --engine mysql \
  --db-instance-class db.t4g.micro --allocated-storage 20 --storage-type gp3 \
  --master-username admin --manage-master-user-password \
  --multi-az --backup-retention-period 1 --no-publicly-accessible \
  --query DBInstance.DBInstanceStatus --output text
```

Output: `creating`. `--manage-master-user-password` stores the password in **AWS Secrets Manager** for you, so it never appears in your shell. `--backup-retention-period 1` turns on automated backups, which a read replica needs.

Creating a Multi-AZ instance takes 15 to 25 minutes. Wait for it:

```bash
aws rds wait db-instance-available --db-instance-identifier saa-lab-db
```

If the command stops with a timeout message, run it again.

## Part 2: Where are the primary and the standby?

```bash
aws rds describe-db-instances --db-instance-identifier saa-lab-db \
  --query 'DBInstances[0].[MultiAZ, AvailabilityZone, SecondaryAvailabilityZone, Endpoint.Address]' --output text
ENDPOINT=$(aws rds describe-db-instances --db-instance-identifier saa-lab-db --query 'DBInstances[0].Endpoint.Address' --output text)
getent hosts $ENDPOINT
```

You see `True`, the primary's zone (for example `us-east-1c`), the standby's zone (for example `us-east-1a`) and the endpoint name. `getent` resolves the endpoint to a **private IP address** in the primary's subnet. Note the zone and the IP.

The standby gets every write **synchronously**, but you can't read from it or connect to it: it only waits to take over.

## Part 3: Force a failover

```bash
aws rds reboot-db-instance --db-instance-identifier saa-lab-db --force-failover \
  --query DBInstance.DBInstanceStatus --output text
aws rds wait db-instance-available --db-instance-identifier saa-lab-db
aws rds describe-db-instances --db-instance-identifier saa-lab-db \
  --query 'DBInstances[0].[AvailabilityZone, SecondaryAvailabilityZone]' --output text
getent hosts $ENDPOINT
aws rds describe-events --source-identifier saa-lab-db --source-type db-instance --duration 60 \
  --query 'Events[].[Date, Message]' --output text
```

The two zones have swapped, and the **same endpoint name** now resolves to a different IP address: RDS moved the DNS record to the old standby. The events list includes messages such as `Multi-AZ instance failover started` and `Multi-AZ instance failover completed`. Failover usually takes one to two minutes, and applications reconnect to the same name. Keep DNS caching short in your app (for example, Java's DNS TTL) so it picks up the change.

RDS fails over on its own when the primary's host, storage or Availability Zone fails, and during some maintenance. `--force-failover` lets you test that your application copes.

## Part 4: Add a read replica

```bash
aws rds create-db-instance-read-replica --db-instance-identifier saa-lab-db-replica \
  --source-db-instance-identifier saa-lab-db --db-instance-class db.t4g.micro \
  --query DBInstance.DBInstanceStatus --output text
aws rds wait db-instance-available --db-instance-identifier saa-lab-db-replica
aws rds describe-db-instances --db-instance-identifier saa-lab-db-replica \
  --query 'DBInstances[0].[ReadReplicaSourceDBInstanceIdentifier, AvailabilityZone, Endpoint.Address]' --output text
```

The replica takes 10 to 20 minutes. It has its **own endpoint**; your application sends reads there and writes to the primary. Replication is **asynchronous**, so a replica can be slightly behind. Watch that lag in CloudWatch:

1. Open **CloudWatch**, **Metrics**, **All metrics**, **RDS**, **Per-Database Metrics**.
2. Graph `ReplicaLag` for `saa-lab-db-replica`. It stays near 0 seconds with no writes.

In the RDS console, open **Databases**: `saa-lab-db` shows **Multi-AZ: Yes** and has `saa-lab-db-replica` under it with the role **Replica**.

| | Multi-AZ standby | Read replica |
|---|---|---|
| Purpose | high availability | read scaling (and a DR copy) |
| Replication | synchronous | asynchronous |
| Can you read from it? | no | yes, through its own endpoint |
| Failover | automatic, same endpoint | manual: **promote** it to a standalone database |
| Other Regions | no | yes (cross-Region replica) |

Aurora differs: its replicas share one storage volume, serve reads, and are also the failover targets.

## Check your work

- `describe-db-instances` showed `MultiAZ` `True` and two different zones.
- After the forced failover, the zones swapped and the endpoint resolved to a new IP address.
- The replica is `available`, with `saa-lab-db` as its source and its own endpoint.

## Clean up

Delete the replica first, then the primary. These two commands stop all charges:

```bash
aws rds delete-db-instance --db-instance-identifier saa-lab-db-replica --skip-final-snapshot \
  --query DBInstance.DBInstanceStatus --output text
aws rds wait db-instance-deleted --db-instance-identifier saa-lab-db-replica
aws rds delete-db-instance --db-instance-identifier saa-lab-db --skip-final-snapshot --delete-automated-backups \
  --query DBInstance.DBInstanceStatus --output text
aws rds wait db-instance-deleted --db-instance-identifier saa-lab-db
aws rds describe-db-instances --query "DBInstances[?starts_with(DBInstanceIdentifier, 'saa-lab-db')].DBInstanceIdentifier"
```

The last command prints `[]`. RDS deletes the master user secret it created in Secrets Manager along with the instance.

## Troubleshooting

- **`InvalidParameterCombination` for `db.t4g.micro`**: try `--db-instance-class db.t3.micro` for both the database and the replica.
- **`create-db-instance` fails with a subnet group or VPC error**: your account has no default VPC; create one with `aws ec2 create-default-vpc`.
- **`create-db-instance-read-replica` fails saying automated backups are off**: check `BackupRetentionPeriod` is 1 with `describe-db-instances`; set it with `modify-db-instance --backup-retention-period 1 --apply-immediately`.
- **`getent` prints the same IP after the failover**: wait a minute (the DNS record has a short TTL) and run it again.
- **The `wait` command times out**: it gives up after about 30 minutes; run it again.
- **Your account's plan doesn't allow Multi-AZ**: read the error message; on some free accounts you may need to choose **Upgrade plan** in the Billing console. If you don't want to, run Part 1 again without `--multi-az`, read Parts 2 and 3 without running them, then do Part 4.
