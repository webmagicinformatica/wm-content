# Hybrid and multicloud with Google Cloud: GKE Enterprise, AlloyDB Omni, BigQuery Omni and Looker

A hospital group keeps patient records in its own data centre because local rules require it. Its marketing team
already uses another cloud provider, and its new analytics platform runs on Google Cloud. Nobody plans to move
everything to one place. The question is how to manage and use all of it as if it were one estate. That is the problem
hybrid and multicloud products solve.

## Why organisations run hybrid and multicloud

- **Hybrid cloud** combines on-premises infrastructure (or a private cloud) with a public cloud.
- **Multicloud** uses more than one public cloud provider.

Common reasons:

- **Regulation and data residency**: some data must stay in a particular place.
- **Data gravity**: large datasets are expensive or slow to move.
- **Existing investments**: data centres, licences and skills that still have years of value.
- **Edge locations**: factories, shops and hospitals need computing close to where work happens.
- **Choice**: using the best service from each provider, and avoiding dependence on one.

## GKE Enterprise

**GKE Enterprise** lets you run and manage Kubernetes clusters on Google Cloud, in your own data centre and on other
clouds as one **fleet**. From one place, platform teams apply consistent configuration, security policies and service
management across every cluster. Developers deploy the same containers wherever the workload needs to run.

## Google Distributed Cloud

**Google Distributed Cloud** brings Google Cloud infrastructure and services into your own data centre or to edge
locations. Some versions connect to Google Cloud; others run fully **air-gapped**, with no connection at all, for
governments and highly regulated industries.

## AlloyDB Omni

**AlloyDB** is Google Cloud's PostgreSQL-compatible database for demanding workloads. **AlloyDB Omni** is a downloadable
edition of the same engine that you run anywhere: in your data centre, on other clouds, or on a laptop for development.
You get the same database technology wherever the data has to live.

**Cloud SQL**, the managed database for MySQL, PostgreSQL and SQL Server, also works with data on other platforms: you
can replicate from a database elsewhere into Cloud SQL, and migrate with Database Migration Service.

## BigQuery Omni

**BigQuery Omni** lets you use BigQuery to query data stored in other clouds' object storage, without copying it into
Google Cloud first. Analysts use the same SQL and interface, and only the results need to move.

## Looker

**Looker** is Google Cloud's business intelligence platform. It connects to many databases and warehouses, on Google
Cloud and elsewhere, and gives everyone one consistent set of business definitions, dashboards and reports across them.

## Summary table

| Need | Product |
|---|---|
| Manage Kubernetes clusters everywhere as one fleet | GKE Enterprise |
| Google Cloud in your own data centre or at the edge, even air-gapped | Google Distributed Cloud |
| The AlloyDB database engine anywhere | AlloyDB Omni |
| Query data in other clouds without moving it | BigQuery Omni |
| One BI layer across many data sources | Looker |

## A worked example

The hospital group runs its patient-facing apps in containers on Kubernetes clusters in its own data centre and on
Google Cloud, managed together as one GKE Enterprise fleet with the same security policies. Its records database runs
on AlloyDB Omni in the data centre, so the data stays on site. The marketing team's campaign files stay in the other
cloud, and analysts query them with BigQuery Omni. Leaders see one set of dashboards in Looker that combines all three.

## Try it

1. Think of an organisation you know that must keep some data in one place.
2. List where its applications and data live today.
3. For each place, name which product in the table would help manage or use it.

## Exam tips

- **Hybrid** is on-premises plus public cloud; **multicloud** is more than one public cloud. They are not the same.
- Managing Kubernetes across environments as one fleet points to **GKE Enterprise**.
- Querying data in another cloud **without moving it** points to **BigQuery Omni**.
- Running the AlloyDB engine **outside Google Cloud** points to **AlloyDB Omni**.

## Key terms

- **Hybrid cloud**: on-premises or private infrastructure combined with public cloud.
- **Multicloud**: using more than one public cloud provider.
- **Fleet**: a group of Kubernetes clusters managed together.
- **Air-gapped**: with no connection to outside networks.
- **Data gravity**: the tendency of large data to stay where it is, pulling applications toward it.
