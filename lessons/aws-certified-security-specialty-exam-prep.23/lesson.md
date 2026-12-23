# Amazon Security Lake and OCSF: a security data lake for AWS and third-party logs

Your security team runs a SIEM, an endpoint tool and a firewall from another vendor. To follow one attacker's IP address across them, an analyst writes three different queries, because CloudTrail calls it `sourceIPAddress`, flow logs call it `srcaddr` and the firewall calls it something else again. Amazon Security Lake collects security data into one place and converts it to one schema, so the same question needs one query.

## What Security Lake does

**Amazon Security Lake** builds a security data lake in **Amazon S3 in your own account**. In an organization, you usually enable it from a **delegated administrator** account, such as a security tooling account, and it collects from every member account and the Regions you choose.

It can collect these AWS sources natively, without you building pipelines:

- CloudTrail management events, and data events for S3 and Lambda;
- VPC Flow Logs;
- Route 53 Resolver query logs;
- AWS Security Hub findings;
- Amazon EKS audit logs;
- AWS WAF logs.

Check the current documentation for the full list, because sources are added over time.

Security Lake manages the lake for you: S3 buckets, AWS Glue tables and AWS Lake Formation permissions. You set **retention** and storage class transitions per Region. Pricing depends on the volume of data ingested and normalised; check the current pricing page.

## OCSF and Parquet

The **Open Cybersecurity Schema Framework (OCSF)** is an open, vendor-neutral schema for security events, developed with many security vendors. It groups events into categories and classes, such as API activity, network activity and authentication, and gives them common field names. An IP address that started a connection is `src_endpoint.ip`, whichever product logged it.

Security Lake converts AWS sources to OCSF and stores them in **Apache Parquet**, a compressed, column-based file format. Column-based storage means a query that reads three fields only scans those three columns, so queries are faster and cheaper than over raw JSON.

## Custom sources and rollup Regions

- **Custom sources.** Third-party tools, such as a firewall, an endpoint agent or a SaaS app, can write into the lake. You register a custom source, and Security Lake gives it an S3 location and an IAM role. The data must already be in **OCSF and Parquet**; Security Lake does not convert custom sources for you.
- **Rollup Regions.** You can make one Region a **rollup Region** and have other contributing Regions replicate their data into it. This helps with data residency planning and gives analysts one Region to query.

## Who reads the lake

Tools that read the lake are called `subscribers` in the console and the API (here, *consumers*). There are two kinds:

| | Data access | Query access |
|---|---|---|
| How it reads | Directly from S3 | Through tables shared with AWS Lake Formation |
| How it learns about new data | A notification through Amazon SQS (or an HTTPS endpoint) when new objects arrive | It queries when it needs to |
| Typical use | A SIEM that ingests everything into its own store | Amazon Athena or another query engine in another account |

You choose the sources each consumer can see. A consumer in another account gets its own IAM role or Lake Formation share; you never copy the data into a third-party account unless you choose to.

## Security Lake, CloudTrail Lake or Security Hub

| Service | What it holds | Use it for |
|---|---|---|
| **Security Lake** | Raw logs and findings from many AWS and third-party sources, in OCSF, in your S3 | Long-term analysis, threat hunting, feeding SIEMs |
| **CloudTrail Lake** | CloudTrail events (plus some integrated sources) in a managed store | SQL over API activity for audits and investigations |
| **AWS Security Hub** | Findings from security services and posture checks (Security Hub CSPM; console names may differ) | Prioritising findings and tracking compliance |

Security Hub tells you what is wrong. Security Lake keeps the raw evidence that explains it.

CloudTrail Lake has been closed to new customers since 31 May 2026; existing customers keep using it. In a new account, query trail logs with Amazon Athena, or use Amazon CloudWatch, which AWS recommends in place of Lake. The exam guide still lists it.

## Worked example

A company enables Security Lake from its security tooling account, for all accounts, with us-east-1 as the rollup Region. It collects CloudTrail, VPC Flow Logs and Route 53 query logs, and adds its third-party firewall as a custom source that writes OCSF Parquet. Their SIEM has data access and gets SQS notifications. An analyst uses Athena with query access to find denied network activity by source IP:

```sql
SELECT src_endpoint.ip, dst_endpoint.port, COUNT(*) AS hits
FROM amazon_security_lake_glue_db_us_east_1.amazon_security_lake_table_us_east_1_vpc_flow_2_0
WHERE action = 'Denied'
GROUP BY src_endpoint.ip, dst_endpoint.port
ORDER BY hits DESC
LIMIT 10;
```

Database and table names depend on the Region and the source version; check the Glue database that Security Lake created. The same `src_endpoint.ip` field works for the firewall's table too.

## Try it

1. In the console (us-east-1), open **Amazon Security Lake** and read the **Get started** page: note the sources, Regions and rollup options. Don't enable it unless you plan to, because ingestion is charged after any trial.
2. In CloudShell, check whether a data lake exists in the Region:

```bash
aws securitylake list-data-lakes --regions us-east-1
```

An empty list means Security Lake isn't enabled. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Normalise logs from AWS and third-party sources into a standard schema with the least effort" points to **Security Lake and OCSF**.
- Custom sources must deliver **OCSF in Parquet** themselves.
- A SIEM that wants new files as they arrive needs **data access** (S3 plus SQS); Athena queries from another account use **query access** through Lake Formation.
- Security Hub aggregates **findings**; Security Lake stores **logs and findings** for analysis.
- The lake lives in **your account's S3**, so S3 and Lake Formation permissions control access.

## Key terms

- **Security Lake**: a managed security data lake in your S3.
- **OCSF**: an open schema that gives security events common classes and field names.
- **Apache Parquet**: a compressed, column-based file format.
- **Rollup Region**: the Region that receives data from contributing Regions.
- **Data access / query access**: the two ways a consumer (in AWS terms, a `subscriber`) reads the lake.
