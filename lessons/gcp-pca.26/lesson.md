# Audit logging for compliance: Cloud Audit Logs, Access Transparency, retention and evidence

An auditor asks a simple question: "Show me everyone who read the patient records table last March, and prove nobody has changed these logs since." If your logs are scattered across two hundred projects, kept for thirty days and deletable by any project owner, you cannot answer. Audit logging for compliance has three jobs: **record** who did what, **keep** it as long as the rules require, and make it **hard to tamper with**.

## Cloud Audit Logs: four types

| Type | What it records | Default |
|---|---|---|
| **Admin Activity** | Changes to configuration and metadata: creating a VM, changing IAM | Always on, cannot be turned off, no charge |
| **Data Access** | Reads of configuration and reads or writes of user data | **Off** by default, except BigQuery, where it is on |
| **System Event** | Actions Google systems take, such as live migration of a VM | Always on, no charge |
| **Policy Denied** | Access refused by a security policy, such as VPC Service Controls | On by default |

Admin Activity and System Event logs go to the `_Required` log bucket, kept for 400 days, which you cannot change or delete. Other logs go to the `_Default` bucket, kept for 30 days unless you change it.

## Data Access logs: coverage versus cost

For sensitive services (Cloud Storage buckets of patient files, Cloud SQL, Spanner) you usually must record reads. Turn on Data Access logs per service, at the organization, folder or project level, in **IAM & Admin > Audit Logs** or in the IAM policy's audit configuration. They can be very large and are charged by volume, so enable them where a requirement or risk justifies it, and exempt noisy service accounts if your rules allow. Check the current pricing page.

## Centralise with aggregated sinks

Project owners can change or delete logs in their own projects. So route copies elsewhere with an **aggregated sink** at the **organization** or **folder**, which includes every child project:

- to a **log bucket** in a central logging project, for search with Logs Explorer and Log Analytics;
- to **BigQuery** for SQL analysis;
- to **Cloud Storage** for cheap long-term archives.

The sink has a **writer identity**, a service account that needs permission to write to the destination. Only the security or audit team should have access to the logging project.

## Keep it, and lock it

- **Log bucket retention**: set from 1 day to 3,650 days.
- **Locked log bucket**: once locked, retention cannot be reduced and the bucket cannot be deleted until its logs expire. Locking cannot be undone.
- **Cloud Storage retention policy**: objects cannot be deleted or replaced until they reach the retention age. **Bucket Lock** makes the policy permanent, which supports write-once, read-many requirements.

## Google's own actions

**Access Transparency** logs record actions that Google staff take on your content, with the justification, such as a support case. Route them with your other audit logs so the evidence is complete.

## Serving auditors

- Give auditors **read-only** access to the logging project, or better, a **log view**: a filtered view of a log bucket, granted with the Logs View Accessor role, so they see only what they need.
- **Export evidence** with queries in Log Analytics or BigQuery, and save the queries so the same evidence can be produced again.
- **Security Command Center** compliance views map findings to standards such as CIS benchmarks and PCI DSS, which shows the state of your controls, not only events.

## Keep sensitive data out of logs

Logs often leak personal data: an application writes a full request body, or an email address in a URL. Fix it at the source by not logging sensitive fields; use **Sensitive Data Protection** to de-identify data in pipelines that must log it; use exclusion filters for entries you must not keep; and restrict who can read log buckets that may hold personal data.

## Worked example: a central, locked audit trail

A company routes every project's audit logs into one locked bucket:

```bash
gcloud logging buckets create audit-logs --location=global \
  --retention-days=2555 --project=central-logging

gcloud logging sinks create org-audit-sink \
  logging.googleapis.com/projects/central-logging/locations/global/buckets/audit-logs \
  --organization=ORG_ID --include-children \
  --log-filter='logName:"cloudaudit.googleapis.com"'

gcloud logging buckets update audit-logs --location=global \
  --locked --project=central-logging
```

They grant the sink's writer identity the Logs Bucket Writer role on the bucket, turn on Data Access logs for the services holding patient data, and create a log view for the auditors:

```bash
gcloud logging views create auditor-view --bucket=audit-logs \
  --location=global --project=central-logging \
  --log-filter='LOG_ID("cloudaudit.googleapis.com/data_access") AND resource.type="gcs_bucket"'
```

The retention here is illustrative: use what your regulation requires.

## Try it

1. In a test project, open **Logging > Logs Explorer** and filter on `logName:"cloudaudit.googleapis.com"` to see Admin Activity entries.
2. Create a log bucket with 30-day retention: `gcloud logging buckets create try-audit --location=global --retention-days=30`. Do **not** lock it.
3. Create a project-level sink to it: `gcloud logging sinks create try-sink logging.googleapis.com/projects/PROJECT_ID/locations/global/buckets/try-audit --log-filter='logName:"cloudaudit.googleapis.com"'`. In the same project, the sink can write without extra grants.
4. Optional, with an organization: repeat with `--organization` and `--include-children`.
5. Clean up: `gcloud logging sinks delete try-sink` and `gcloud logging buckets delete try-audit --location=global`.

## Exam tips

- "Who read this data" needs Data Access logs, which are off by default except for BigQuery.
- Centralise with an aggregated sink at the organization or folder, not per-project sinks.
- "Logs must not be deleted or shortened" points to a locked log bucket or Bucket Lock.
- Auditors get least privilege: a log view or read-only access, never Owner on the logging project.

## Key terms

- **Aggregated sink:** a sink at the organization or folder that routes logs from all child projects.
- **Locked log bucket:** a log bucket whose retention can no longer be reduced.
- **Bucket Lock:** a permanent Cloud Storage retention policy.
- **Log view:** a filtered, separately granted view of a log bucket.
