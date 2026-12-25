# Lab: Create a small Amazon RDS database, take a snapshot and restore it

**Goal**: create a private Amazon RDS for PostgreSQL database whose master password is kept in AWS Secrets Manager, read how it is connected and backed up, take a manual snapshot, and restore that snapshot to a second database with its own endpoint.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 40 minutes, most of it waiting for databases to start. An RDS instance is charged by the hour while it exists, and for a short time you will have two. On the Free plan the usage comes out of your credits; on a paid plan a micro instance costs a little per hour (check the current Amazon RDS pricing page). The managed secret also has a small monthly fee, charged for the time it exists. Finish the lab and the clean-up in one sitting.

**Before you start**

- Sign in as your admin user (not the root user).
- Pick one Region near you, for example Asia Pacific (Mumbai), and stay in it for the whole lab. Your account's default VPC is enough.

## Create the database

1. Open the **Aurora and RDS** console (search for **RDS** in the top search bar) and choose **Databases > Create database**.
2. Fill in the page:
   - Database creation method: **Standard create** (some console versions call it **Full configuration**).
   - Engine type: **PostgreSQL**. Leave the default engine version.
   - Templates: **Free tier**. This fixes the deployment to **Single-AZ DB instance deployment (1 instance)**.
   - DB instance identifier: `lab-postgres`
   - Master username: `postgres`
   - Credentials management: **Managed in AWS Secrets Manager**. Leave the encryption key as **aws/secretsmanager**.
   - Instance configuration: leave the burstable micro class the template chose (`db.t4g.micro` or `db.t3.micro`).
   - Storage: General Purpose SSD, Allocated storage `20` GiB. Open **Additional storage configuration** and clear **Enable storage autoscaling**.
   - Connectivity: **Don't connect to an EC2 compute resource**, VPC **Default VPC**, DB subnet group **default** (or let the console create one), Public access **No**, VPC security group **Choose existing** with **default**.
   - Monitoring: if **Enhanced Monitoring** is ticked, clear it.
   - Additional configuration: Initial database name `labdb`. Leave automated backups on with the default retention, and leave **Enable deletion protection** cleared.
3. Read the **Estimated monthly costs** box, then choose **Create database**. Status moves from **Creating** to **Available** in about 5 to 10 minutes.

Because Secrets Manager holds the password, there is no password to copy. RDS created a secret whose name starts with `rds` and contains `db-`.

## Read the Connectivity and security tab

4. Choose `lab-postgres` and open **Connectivity & security**. Note:
   - **Endpoint**: a DNS name like `lab-postgres.abc123xyz.ap-south-1.rds.amazonaws.com`, and **Port** `5432`.
   - **VPC**, **Subnet group** and its subnets (at least two Availability Zones).
   - **VPC security groups** and **Publicly accessible: No**.
5. Write one sentence on why the database is not public: the endpoint resolves only to a private IP address inside the VPC, and the security group allows only what you add to it. Applications reach it from inside the VPC, never from the internet.
6. Open **Configuration** and find **Master credentials ARN**: the link to the secret.

## Read the Maintenance and backups tab

7. Open **Maintenance & backups** and note:
   - **Automated backups**: Enabled, and the retention in days. RDS keeps daily snapshots plus transaction logs, so you can restore to any second in that period.
   - **Backup window**: a daily 30-minute slot in UTC.
   - **Maintenance window**: a weekly slot when RDS may apply patches, and whether **Auto minor version upgrade** is on.

## Take a snapshot and restore it

8. With `lab-postgres` selected, choose **Actions > Take snapshot**. Snapshot name: `lab-postgres-snap-1`. Choose **Take snapshot**.
9. Open **Snapshots > Manual** and wait until the status is **Available** (a few minutes).
10. Select the snapshot and choose **Actions > Restore snapshot**. Set:
    - DB instance identifier: `lab-postgres-restored`
    - Deployment: **Single-AZ DB instance**
    - Instance class: the same micro class as `lab-postgres`
    - Storage: leave as shown, and clear storage autoscaling if it is offered.
    - VPC and DB subnet group: the same as the first database. Public access **No**. Security group **default**.
11. Choose **Restore DB instance** and wait for **Available** (5 to 10 minutes).
12. Open the new instance's **Connectivity & security** tab. Its endpoint starts with `lab-postgres-restored`: a restore always creates a new instance with a new endpoint. Applications would need to change their connection string to use it.
13. Open its **Configuration** tab. There is no **Master credentials ARN**: for PostgreSQL, a restore does not create a managed secret. The restored instance keeps the master password that was in effect when the snapshot was taken, and nothing rotates it. For a real restore you would choose **Modify** and turn on **Manage master credentials in AWS Secrets Manager** so it gets its own secret; you do not need to here.

CLI fallback in CloudShell (same Region):

```bash
aws rds create-db-snapshot --db-instance-identifier lab-postgres --db-snapshot-identifier lab-postgres-snap-1
aws rds wait db-snapshot-available --db-snapshot-identifier lab-postgres-snap-1
CLASS=$(aws rds describe-db-instances --db-instance-identifier lab-postgres --query "DBInstances[0].DBInstanceClass" --output text)
SUBNETS=$(aws rds describe-db-instances --db-instance-identifier lab-postgres --query "DBInstances[0].DBSubnetGroup.DBSubnetGroupName" --output text)
SG=$(aws rds describe-db-instances --db-instance-identifier lab-postgres --query "DBInstances[0].VpcSecurityGroups[0].VpcSecurityGroupId" --output text)
aws rds restore-db-instance-from-db-snapshot --db-instance-identifier lab-postgres-restored --db-snapshot-identifier lab-postgres-snap-1 --db-instance-class "$CLASS" --db-subnet-group-name "$SUBNETS" --vpc-security-group-ids "$SG" --no-multi-az --no-publicly-accessible
aws rds wait db-instance-available --db-instance-identifier lab-postgres-restored
aws rds describe-db-instances --query "DBInstances[].[DBInstanceIdentifier,Endpoint.Address,DBInstanceStatus]" --output table
```

The last command prints a table with two rows, one per instance, each with a different endpoint.

## Multi-AZ and read replicas (do not create them)

14. Write down, in your own words:
    - **Multi-AZ**: RDS keeps a synchronous standby in a second Availability Zone and fails over to it automatically, keeping the same endpoint. The standby serves no reads. You pay for a second instance and its storage, so the instance cost roughly doubles.
    - **Read replica**: an asynchronous, readable copy with its own endpoint, used to spread read traffic or as a copy in another Region. You pay for the replica instance and its storage, plus data transfer if it is in another Region.

Check the current figures in the AWS Pricing Calculator instead of guessing.

## Check your work

- `lab-postgres` is **Available** with **Publicly accessible: No**, and its credentials are managed in Secrets Manager.
- `lab-postgres-snap-1` is listed under **Snapshots > Manual**.
- `lab-postgres-restored` is **Available** with an endpoint different from the first one.

## Clean up

The next lab uses Amazon DynamoDB, so delete everything here.

1. Select `lab-postgres-restored` and choose **Actions > Delete**. Clear **Create final snapshot** and **Retain automated backups**, tick the acknowledgement, type `delete me` and choose **Delete**.
2. Do the same for `lab-postgres`.
3. Open **Snapshots > Manual**, select `lab-postgres-snap-1` and choose **Actions > Delete snapshot**.
4. Wait until both instances are gone from **Databases**. Then open **Secrets Manager > Secrets** and check that the secret RDS created for `lab-postgres` (a name starting with `rds` and containing `db-`) is no longer listed. RDS removes a managed secret when it deletes the instance; the restored instance never had one.
5. If you created a DB subnet group just for this lab, delete it under **Subnet groups**.

A database left running is charged by the hour, so make sure the **Databases** list is empty before you close the console.
