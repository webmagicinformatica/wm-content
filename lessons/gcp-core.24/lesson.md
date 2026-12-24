# Cloud SQL in practice: create, connect, back up, high availability and read replicas

Your app's database runs on a single VM today. Someone has to patch it, take backups, and wake up when the zone has a problem. Cloud SQL takes most of that work away, but only if you set it up well: the right size, a secure way to connect, backups you can restore, a standby for failures, and replicas for read traffic.

## Creating an instance

A **Cloud SQL instance** is a managed database server running MySQL, PostgreSQL or SQL Server. When you create one you choose:

- **Engine and version**, for example PostgreSQL 16.
- **Edition**: **Enterprise** or **Enterprise Plus**. Enterprise Plus adds higher performance machine options and availability features; check the documentation for what each edition includes.
- **Machine size**: vCPUs and memory.
- **Storage**: SSD or HDD, a starting size, and **automatic storage increase** so the disk grows before it fills up.
- **Region and zone**.
- **Connectivity**: **private IP**, reached from your VPC network through **private services access** or **Private Service Connect**, or a **public IP**. Prefer private IP for production.

```bash
gcloud sql instances create shop-db \
    --database-version=POSTGRES_16 --edition=ENTERPRISE \
    --tier=db-custom-2-8192 --region=us-central1 \
    --availability-type=REGIONAL --backup-start-time=02:00 \
    --enable-point-in-time-recovery --deletion-protection
gcloud sql databases create shop --instance=shop-db
```

Users are created with `gcloud sql users create`, or in the console under **Users**.

## Connecting securely

- The **Cloud SQL Auth Proxy** and the **Cloud SQL language connectors** (libraries for Java, Python, Go and Node.js) are the recommended way. They authorise the connection with **IAM**, encrypt it with TLS, and need no IP allowlists. Your app connects to the instance by its **connection name**, `PROJECT:REGION:INSTANCE`.
- **IAM database authentication** lets users and service accounts log in to the database with their Google identity instead of a database password.
- **Authorised networks** (allowing a public IP range) are a last resort; they are harder to keep safe.
- For a quick admin session from Cloud Shell, `gcloud sql connect shop-db --user=postgres` connects you with the right client.

## Backups and recovery

- **Automated backups** run daily in a window you choose and are kept for a retention period you set.
- **On-demand backups** are taken whenever you ask, for example before a risky change: `gcloud sql backups create --instance=shop-db`. List them with `gcloud sql backups list --instance=shop-db`.
- **Point-in-time recovery (PITR)** uses transaction logs to restore the database to a chosen moment, for example one minute before someone dropped a table. It creates a new instance from that point.
- You can restore a backup to the same instance or to another one.
- **Deletion protection** stops an instance from being deleted by accident, and you can **retain backups after an instance is deleted**.

## High availability

A **highly available (regional)** instance has a **primary** in one zone and a **standby** in another zone of the same region. Writes are replicated **synchronously** to the standby. If the primary's zone fails, Cloud SQL **fails over automatically** and the instance keeps its connection name and IP address.

Turn it on for an existing instance with:

```bash
gcloud sql instances patch shop-db --availability-type=REGIONAL
```

A **maintenance window** sets when Google may apply updates, so restarts happen at a quiet time. HA is not a backup: a mistaken `DELETE` is copied to the standby too.

## Read replicas

A **read replica** is a read-only copy kept up to date by asynchronous replication.

- **In-region** replicas spread read traffic, such as reports, away from the primary.
- **Cross-region** replicas also help with **disaster recovery**: if the whole region is lost, you can **promote** the replica to a standalone primary.

```bash
gcloud sql instances create shop-db-replica \
    --master-instance-name=shop-db --region=europe-west1
gcloud sql instances promote-replica shop-db-replica
```

## Finding slow queries

**Query Insights** shows which queries use the most time and resources, and the **index advisor** suggests indexes that would speed them up.

## Worked example

An online shop's app runs on Cloud Run in `us-central1`. It connects to `shop-db` through a Cloud SQL language connector over private IP, logging in with IAM database authentication. `shop-db` is regional, with a standby in a second zone. Backups run nightly at 02:00 with point-in-time recovery. A read replica in `europe-west1` serves the reporting tool and is the plan for a regional disaster.

## Try it

1. Create a small instance in the console (**SQL > Create instance**, PostgreSQL, Enterprise edition, the smallest shared-core or custom machine, single zone). Note that instances cost money while they exist; check the pricing page.
2. In Cloud Shell, run `gcloud sql connect INSTANCE --user=postgres` and create a table.
3. Take an on-demand backup and list it with `gcloud sql backups list --instance=INSTANCE`.
4. Open the instance's **Overview** and **Backups** pages and find the connection name.
5. Clean up: remove deletion protection if you set it, then run `gcloud sql instances delete INSTANCE`.

## Exam tips

- Zone failure with automatic failover means a regional (HA) instance; it is not a read scaling feature.
- Read scaling or cross-region disaster recovery means read replicas; promote a replica in a disaster.
- Restoring to just before a bad change means point-in-time recovery.
- Secure connections without IP allowlists mean the Cloud SQL Auth Proxy or language connectors.

## Key terms

- **Connection name**: `PROJECT:REGION:INSTANCE`.
- **Cloud SQL Auth Proxy**: a local proxy that authorises and encrypts connections with IAM.
- **Point-in-time recovery**: restore to a moment using transaction logs.
- **Standby**: the HA copy in another zone, replicated synchronously.
- **Read replica**: a read-only copy, replicated asynchronously.
