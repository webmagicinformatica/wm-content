# Processing and visualizing data: Amazon EMR, Amazon Redshift, OpenSearch Service and Amazon Quick

Once data is in a data lake, different teams need different engines: Spark processing, a warehouse for reports, full-text search and dashboards. Choosing the right AWS service for each job, and knowing which one has the least operational overhead, is a common architecture decision.

## Amazon EMR

Amazon EMR runs open source big data frameworks: Apache Spark, Hadoop, Hive, Presto/Trino, HBase and others.

| Deployment | What you manage | When to use |
|---|---|---|
| **EMR on EC2** | A cluster: **primary** node (coordinates), **core** nodes (run tasks and store HDFS data), **task** nodes (compute only) | Full control, long-running or tuned clusters, existing Hadoop jobs |
| **EMR on EKS** | Jobs on your Amazon EKS cluster | Sharing Kubernetes infrastructure with other workloads |
| **EMR Serverless** | Only the jobs; capacity is automatic | Spark or Hive jobs without cluster sizing |

**Cost**: task nodes hold no HDFS data, so they suit **Spot Instances**; an interruption slows the job but loses no data. Use transient clusters that terminate when the job ends, and store data in S3 (EMRFS) rather than on the cluster.

## AWS Glue vs Amazon EMR for ETL

| | AWS Glue | Amazon EMR |
|---|---|---|
| Model | Serverless Spark and Python jobs | Clusters (or EMR Serverless) |
| Extras | Data Catalog, crawlers, visual Glue Studio | Many frameworks, versions and settings |
| Overhead | Least | More, with more control |
| Fit | Typical ETL into a data lake or warehouse | Large, specialised or existing Hadoop and Spark workloads |

## Amazon Redshift

- A **columnar**, **massively parallel processing (MPP)** data warehouse for analytics (OLAP) over large datasets with standard SQL.
- **Provisioned clusters** (RA3 nodes separate compute from managed storage) or **Redshift Serverless**, which scales capacity automatically and charges for use.
- **Redshift Spectrum** queries data in S3 through the Glue Data Catalog, without loading it, and joins it with warehouse tables. Keep recent, hot data in Redshift and history in S3.
- Loads with `COPY` from S3, from Firehose, or through zero-ETL integrations from some AWS databases (check the documentation for supported sources).
- Not for high volumes of small transactions: use RDS, Aurora or DynamoDB.

## Amazon OpenSearch Service

- Managed OpenSearch clusters (and an **OpenSearch Serverless** option) for **full-text search** (products, documents, tickets) and **log analytics**, with **OpenSearch Dashboards** for exploration.
- Common pattern: application logs or CloudWatch Logs streamed through Firehose into OpenSearch Service.
- Also used to add search to data stored in DynamoDB or RDS.

## Amazon Quick

- **Amazon Quick** (formerly Amazon QuickSight) provides business intelligence: interactive dashboards and visualizations from sources such as Redshift, Athena, S3, RDS and SaaS applications, shared with business users.
- Fits "dashboards for business users" requirements with no servers to manage. Check the current documentation for its editions and features.

## Bringing outside data in

- **AWS Data Exchange**: find and use third-party datasets (for example market, weather or reference data) delivered into your account.
- **Amazon AppFlow**: no-code, scheduled or event-driven transfers from SaaS applications (such as Salesforce, ServiceNow or Slack) to S3, Redshift and other destinations, with optional private connectivity.

## Worked example

1. Raw sales data lands in S3; a nightly EMR Serverless Spark job cleans and aggregates it into Parquet.
2. Finance's reports run on Redshift Serverless; five years of history stay in S3 and are queried with Redshift Spectrum.
3. Amazon Quick dashboards read from Redshift.
4. Support tickets are indexed in OpenSearch Service for search.
5. AppFlow brings CRM data in daily; weather data comes from AWS Data Exchange.

## Try it

1. Open **Amazon Redshift > Serverless dashboard** and read the setup options (namespace, workgroup). Don't create anything.
2. Open **Amazon EMR** and compare **EMR on EC2**, **EMR Serverless** and **EMR on EKS** in the left menu.
3. Open **Amazon OpenSearch Service** and look at the domain and serverless collection options.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions about "data warehouse", "complex analytical SQL over large datasets" or "OLAP" point to Redshift.
- "Query S3 data from Redshift without loading it" points to Redshift Spectrum.
- "Existing Hadoop or Spark jobs" points to EMR; "serverless ETL with least overhead" points to Glue.
- "Cost-effective EMR processing" points to Spot Instances for task nodes.
- "Full-text search" or "log analytics with dashboards" points to OpenSearch Service; "business dashboards" points to Amazon Quick.

## Key terms

- **MPP**: massively parallel processing, splitting a query across many nodes.
- **Task node**: an EMR node that computes but stores no HDFS data.
- **Redshift Spectrum**: Redshift queries over data in S3.
- **Full-text search**: finding documents by any word they contain.
- **Business intelligence (BI)**: dashboards and reports for decision makers.
