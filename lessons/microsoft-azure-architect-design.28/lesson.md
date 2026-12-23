# Data analysis: Microsoft Fabric, Azure Databricks, Azure Data Explorer and Azure Stream Analytics

Once data is integrated, people want answers: yesterday's sales by region, a live view of factory sensors, a model that predicts churn. An architect matches each kind of question to the right analytics service. It helps to think in four stages: **ingest**, **store**, **process** and **serve**.

## Microsoft Fabric

**Microsoft Fabric** is a single software-as-a-service analytics platform built on **OneLake**, one data lake for the whole organisation. It brings together:

- **Lakehouse:** files and Delta tables, queried with Spark or SQL.
- **Data Warehouse:** a full T-SQL warehouse on Delta tables in OneLake.
- **Data Engineering** and **Data Science:** notebooks and Spark jobs.
- **Real-Time Intelligence:** **Eventstreams** to ingest events and **Eventhouse** to store and query them with KQL.
- **Power BI:** reports and dashboards, reading OneLake data directly.

Capacity is bought as **Fabric capacity units** shared by all workloads. Microsoft recommends Fabric for **new analytics projects**.

## Azure Synapse Analytics

**Azure Synapse Analytics** remains supported for existing **dedicated SQL pools**, **serverless SQL pools** and Spark workloads, but new investment goes into Fabric. The **Fabric Migration Assistant** moves dedicated SQL pools to **Fabric Data Warehouse**. On the exam, Synapse still appears for existing warehouses; for new designs, prefer Fabric.

## Azure Databricks

**Azure Databricks** is a Spark-based platform for data engineering, data science and machine learning. Data is stored as **Delta Lake** tables, and **Unity Catalog** governs access, lineage and discovery across workspaces. Choose it when teams want a code-first platform, need advanced machine learning, or already run Databricks on other clouds. Fabric can read Databricks Delta tables through OneLake shortcuts, so the two can work together.

## Real-time analytics

- **Azure Event Hubs** ingests millions of events per second from apps and devices, and supports the Apache Kafka protocol. **IoT Hub** adds device management for IoT.
- **Azure Stream Analytics** runs **SQL-like queries** over streams, with windowing functions such as tumbling and hopping windows, and writes results to Power BI, SQL, storage or Cosmos DB.
- **Azure Data Explorer** stores and queries large volumes of **telemetry and logs** with **KQL**, with fast ad hoc queries over terabytes. **Fabric Eventhouse** offers the same engine inside Fabric.

## The medallion architecture

Most lakehouse designs organise data in layers:

- **Bronze:** raw data, exactly as it arrived.
- **Silver:** cleaned, deduplicated and joined.
- **Gold:** business-ready tables, modelled for reports.

Each layer is built from the one before, so you can rebuild silver and gold if logic changes.

## Exam patterns

- "**Near real-time dashboard** from IoT events": **Event Hubs** (or IoT Hub) with **Stream Analytics**, or Fabric **Real-Time Intelligence**.
- "Analyse **terabytes of logs** with ad hoc queries": **Azure Data Explorer**.
- "One platform for lake, warehouse and Power BI, new project": **Microsoft Fabric**.
- "Machine learning on Spark with governed catalogue": **Azure Databricks** with Unity Catalog.

## Worked example

A manufacturer wants a live dashboard of machine temperatures, alerts when a machine overheats, a year of sensor history for engineers to explore, and monthly production reports. The design: devices send to **IoT Hub**; **Stream Analytics** computes one-minute averages with a tumbling window, writes them to **Power BI** for the live dashboard and raises alerts; raw readings land in **Azure Data Explorer** (or Fabric Eventhouse) for ad hoc KQL; production data flows into a **Fabric Lakehouse** through bronze, silver and gold layers, and Power BI reports read the gold tables.

## Try it

1. Go to the **Azure Data Explorer** help cluster in your browser, at the public address dataexplorer.azure.com, and sign in.
2. Open the **Samples** database and run `StormEvents | summarize count() by State | top 5 by count_`.
3. In the Azure portal, search for **Stream Analytics jobs**, select **Create**, and look at the inputs and outputs offered. Don't create it.
4. Nothing to clean up.

## Exam tips

- New analytics platform: **Microsoft Fabric**; existing dedicated SQL pools: **Synapse**, with a path to Fabric.
- SQL-like queries over live streams: **Stream Analytics**.
- Fast ad hoc KQL over telemetry: **Azure Data Explorer** or **Eventhouse**.
- Bronze, silver, gold: the **medallion architecture**.

## Key terms

- **OneLake:** Fabric's single data lake for an organisation.
- **Lakehouse:** a store that combines data lake files with table features.
- **Eventhouse:** Fabric's store for real-time event data, queried with KQL.
- **Tumbling window:** fixed, non-overlapping time windows in a stream query.
- **Medallion architecture:** bronze, silver and gold data layers.
