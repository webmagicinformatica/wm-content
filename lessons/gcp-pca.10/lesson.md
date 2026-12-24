# Moving data: Storage Transfer Service, Transfer Appliance, Database Migration Service and Datastream

A media company wants to move 600 TB of archived video from its data centre, while a retailer needs to move a busy MySQL database with no more than a few minutes of downtime. Both are "moving data", but the right tool is completely different. You choose by four things: how much data, how much bandwidth, how much downtime is allowed, and what the source is.

## Start with the bandwidth maths

Divide the data by the real throughput you can sustain. At a full, steady 1 Gbps, 100 TB takes about nine days; at 10 Gbps, about one day. Real transfers rarely run at full line rate, and the link is usually shared with production traffic. If the answer is weeks, consider shipping the data instead.

## Online transfers

- **gcloud storage** (`gcloud storage cp` and `rsync`): simple copies of small or medium amounts from a machine with network access. It uses parallel and composite uploads for large files.
- **Storage Transfer Service:** managed, scheduled and repeatable transfers into Cloud Storage:
  - from other clouds (for example Amazon S3 or Azure Blob Storage) and from HTTP or HTTPS sources;
  - from on-premises file systems, using **transfer agents** you run in your data centre;
  - between Cloud Storage buckets.
  It handles retries, checksums, incremental syncs and bandwidth limits, so you can run it every night until cut-over.
- **BigQuery Data Transfer Service:** scheduled loads into BigQuery from SaaS applications, other warehouses and cloud storage.

## Offline transfer: Transfer Appliance

**Transfer Appliance** is a storage device Google ships to you. You copy data onto it in your data centre, ship it back, and Google uploads it to your Cloud Storage bucket. Data is encrypted on the device. Choose it for tens of terabytes up to petabytes when the network would take too long or cost too much. Check the documentation for current capacities and regions.

## Databases: Database Migration Service

**Database Migration Service (DMS)** moves databases to Cloud SQL and AlloyDB with **continuous replication**: it copies the existing data, then keeps applying changes until you're ready. At cut-over you stop writes, let the replica catch up, and point the application at the new database. Downtime is minutes.

- **Homogeneous** migrations (MySQL to Cloud SQL for MySQL, PostgreSQL to Cloud SQL or AlloyDB, SQL Server to Cloud SQL for SQL Server) keep the same engine.
- **Heterogeneous** migrations (for example Oracle to PostgreSQL) also convert the schema and code; DMS includes conversion tooling, with AI assistance for code conversion.

## Change data capture: Datastream

**Datastream** reads changes from databases such as MySQL, PostgreSQL, Oracle and SQL Server and streams them into BigQuery or Cloud Storage in near real time. Use it to keep analytics current without nightly exports, or to feed Dataflow pipelines.

## Transfer settings that matter

- **Private connectivity:** run transfers over Cloud Interconnect or VPN with Private Google Access, so data doesn't cross the public internet.
- **Bandwidth limits:** throttle transfers so production traffic isn't starved.
- **Security:** data is encrypted in transit and at rest; use CMEK on the destination if keys must be under your control.
- **Validation:** compare checksums, object counts and row counts before cut-over.

## Worked example: two moves, two tools

- **600 TB of video archive over a shared 1 Gbps link:** that would take months at realistic speeds, so use **Transfer Appliance** for the bulk, then **Storage Transfer Service** with on-premises agents to sync new files until cut-over. Land it in a bucket with lifecycle rules to a cold storage class.
- **Busy MySQL database, minutes of downtime:** **Database Migration Service** to Cloud SQL for MySQL with continuous replication over Interconnect, a short write freeze, then cut-over.

## Try it

1. Work out how long 50 TB would take at 1 Gbps and at 10 Gbps, assuming 70% efficiency.
2. In Cloud Shell, create a bucket and copy a folder with `gcloud storage cp -r ./sample gs://YOUR_BUCKET/`.
3. In the console, open Storage Transfer Service and look at the source types offered (don't create a job).
4. Clean up: `gcloud storage rm -r gs://YOUR_BUCKET`.

## Exam tips

- Huge data with limited bandwidth or a deadline points to Transfer Appliance.
- Scheduled or repeated transfers from another cloud or an on-premises file system point to Storage Transfer Service.
- "Minimal downtime" for a database move points to Database Migration Service with continuous replication.
- Keeping BigQuery in sync with an operational database points to Datastream.

## Key terms

- **Transfer agent:** software you run on-premises so Storage Transfer Service can read local files.
- **Continuous replication:** copying ongoing changes after the initial copy until cut-over.
- **Change data capture (CDC):** streaming row changes from a database.
- **Cut-over:** the moment the application switches to the new copy.
