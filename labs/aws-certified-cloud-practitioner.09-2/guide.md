# Lab: Create, use and back up an Amazon RDS database

**Goal:** create a small managed PostgreSQL database with Amazon RDS, let RDS keep its password in AWS Secrets Manager, connect from AWS CloudShell and store some rows, take a manual snapshot, and see the Multi-AZ and read replica options that make a database highly available and scalable.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 40 minutes, most of it waiting. A Single-AZ `db.t4g.micro` instance with 20 GB of storage is Free Tier eligible and covered by your credits; outside the Free Tier it costs about US$0.02 an hour plus storage. Because the database is publicly accessible for this lab, it also gets a public IPv4 address, charged at US$0.005 an hour. The secret RDS creates costs a fraction of a cent for the hour. Delete everything at the end: a forgotten database keeps charging.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**. This lab uses the default VPC.

## 1. Allow only your CloudShell to reach the database

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
MYIP=$(curl -s https://checkip.amazonaws.com); echo $MYIP
SG=$(aws ec2 create-security-group --group-name clf-lab-rds-sg --description "CLF lab RDS access" \
  --vpc-id $VPC --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 5432 --cidr $MYIP/32 \
  --query 'Return' --output text
```

The last command prints `True`. The security group lets in PostgreSQL traffic (port 5432) only from your CloudShell's public address.

## 2. Create the database

```bash
aws rds create-db-instance --db-instance-identifier clf-lab-db \
  --engine postgres --db-instance-class db.t4g.micro --allocated-storage 20 \
  --master-username postgres --manage-master-user-password \
  --vpc-security-group-ids $SG --publicly-accessible --no-multi-az \
  --backup-retention-period 1 --no-deletion-protection \
  --query 'DBInstance.DBInstanceStatus' --output text
```

Output: `creating`. `--manage-master-user-password` tells RDS to generate the password and store it in Secrets Manager, so it never appears in your command history.

Wait for it (about 10 minutes):

```bash
aws rds wait db-instance-available --db-instance-identifier clf-lab-db && echo ready
```

Meanwhile, open **Aurora and RDS** in the console, choose **Databases**, and open `clf-lab-db`. You manage the database, but AWS runs the server, the operating system, patching and backups for you: that's what "managed" means.

## 3. Connect and store some data

1. Install the PostgreSQL client in CloudShell (it stays installed until your CloudShell environment is reset):

```bash
sudo dnf install -y postgresql16 > /dev/null && psql --version
```

2. Get the endpoint and the password RDS stored for you:

```bash
HOST=$(aws rds describe-db-instances --db-instance-identifier clf-lab-db \
  --query 'DBInstances[0].Endpoint.Address' --output text)
SECRET=$(aws rds describe-db-instances --db-instance-identifier clf-lab-db \
  --query 'DBInstances[0].MasterUserSecret.SecretArn' --output text)
export PGPASSWORD=$(aws secretsmanager get-secret-value --secret-id "$SECRET" \
  --query SecretString --output text | python3 -c 'import json,sys; print(json.load(sys.stdin)["password"])')
echo $HOST
```

3. Connect over TLS, create a table and add rows:

```bash
psql "host=$HOST user=postgres dbname=postgres sslmode=require" <<'SQL'
CREATE TABLE courses (id serial PRIMARY KEY, name text NOT NULL);
INSERT INTO courses (name) VALUES ('Cloud Practitioner'), ('Solutions Architect');
SELECT * FROM courses;
SQL
```

You see a table with two rows. That is a relational database: tables with a fixed schema, queried with SQL.

## 4. Take a manual snapshot

RDS already takes automatic daily backups (you set 1 day of retention). A manual snapshot is kept until you delete it:

```bash
aws rds create-db-snapshot --db-instance-identifier clf-lab-db --db-snapshot-identifier clf-lab-db-snap \
  --query 'DBSnapshot.Status' --output text
aws rds wait db-snapshot-available --db-snapshot-identifier clf-lab-db-snap && echo snapshot ready
```

In the console, choose **Snapshots** and find `clf-lab-db-snap`. Restoring a snapshot always creates a **new** database instance.

## 5. See the high availability and scaling options (don't apply them)

1. In the console, open `clf-lab-db` and choose **Modify**. Find **Availability and durability**: a **Multi-AZ DB instance** keeps a standby copy in another Availability Zone and fails over to it automatically. It roughly doubles the cost, so close the page with **Cancel**.
2. Open `clf-lab-db`, choose **Actions**, and read **Create read replica**: a read replica is a read-only copy that takes read traffic off the main database, in the same or another Region. Don't create one.
3. Open the **Maintenance & backups** tab: see the backup window, the retention period and the latest restorable time for point-in-time recovery.

Multi-AZ is for availability (surviving a failure); read replicas are for scaling reads.

## Check your work

- `SELECT * FROM courses;` returned two rows.
- `clf-lab-db-snap` shows **Available** in **Snapshots**.
- You can say which RDS feature you'd use to survive an Availability Zone failure, and which to scale reads.

## Clean up

```bash
aws rds delete-db-instance --db-instance-identifier clf-lab-db \
  --skip-final-snapshot --delete-automated-backups --query 'DBInstance.DBInstanceStatus' --output text
aws rds delete-db-snapshot --db-snapshot-identifier clf-lab-db-snap --query 'DBSnapshot.Status' --output text
aws rds wait db-instance-deleted --db-instance-identifier clf-lab-db && echo deleted
aws ec2 delete-security-group --group-id $SG
unset PGPASSWORD
```

Deleting the instance also deletes the Secrets Manager secret RDS created for it. If `delete-security-group` fails with `DependencyViolation`, wait a minute and run it again.

## Troubleshooting

- **`psql` hangs or times out**: your CloudShell public address may have changed (for example after the session restarted). Run `curl -s https://checkip.amazonaws.com` again and add that address to the security group with `authorize-security-group-ingress`.
- **`No match for argument: postgresql16`**: try `sudo dnf install -y postgresql15`.
- **The Free plan refuses the instance class or option**: choose **Create database** in the console with the **Free tier** template, which only offers what your plan allows, and use the same settings.
- **`password authentication failed`**: run the `export PGPASSWORD=...` line again; the secret holds the current password.
