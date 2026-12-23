# Data integration: Azure Data Factory, Data Factory in Microsoft Fabric and Azure Databricks

Data rarely lives in one place. Sales are in an on-premises SQL Server, web events in blob storage, customer records in a SaaS app. Before anyone can analyse them, they must be copied, cleaned and combined on a schedule that someone can trust. That is data integration, and Azure gives you three main tools for it.

## Azure Data Factory

**Azure Data Factory (ADF)** is a managed service for building and running data pipelines without managing servers.

- **Pipelines** group **activities**: copy data, run a data flow, call a stored procedure, run a notebook, wait, branch or loop.
- **Linked services** hold the connection details for a source or destination, with secrets kept in **Azure Key Vault**.
- **Datasets** describe the data inside a linked service, such as a table or a folder of files.
- **Mapping data flows** are visual, code-free transformations that run on managed Spark.
- **Triggers** start pipelines on a **schedule**, a **tumbling window**, or an **event** such as a new blob.
- The **copy activity** connects to more than 100 sources and destinations.

## Integration runtimes

The **integration runtime (IR)** is the compute that does the work. Choosing it is the key design decision:

| Integration runtime | Use it for |
|---|---|
| **Azure IR** | Cloud sources and destinations reachable over public or managed private endpoints |
| **Self-hosted IR** | Sources **on premises** or in a private network: install it on a server that can reach the source; it connects outbound only |
| **Azure-SSIS IR** | Running existing **SSIS packages** in Azure with little change |

## Data Factory in Microsoft Fabric

Organisations standardising on **Microsoft Fabric** can use **Data Factory in Fabric**: **pipelines** for orchestration and **Dataflow Gen2** for Power Query-based transformation, landing data in **OneLake**. An **on-premises data gateway** plays the role of the self-hosted IR. Fabric also offers **mirroring**, which replicates operational databases such as Azure SQL Database or Azure Cosmos DB into OneLake in near real time with no pipeline to build.

## Azure Databricks

**Azure Databricks** is the code-first option: notebooks and jobs in Python, SQL or Scala on **Apache Spark**, storing data as **Delta Lake** tables. Choose it for complex transformations at large scale, data science teams who prefer code, or when Databricks is already the platform. Data Factory often **orchestrates** Databricks notebooks as one step of a pipeline.

## Patterns

- **ELT into a data lake:** copy raw data into Azure Data Lake Storage Gen2 or OneLake first, then transform it there.
- **Incremental loads:** copy only what changed, using a **watermark** column (such as a last-modified time) or **change data capture**.
- **Mirroring:** keep a near real-time copy of an operational database for analytics without loading the source.

## Exam patterns

- "Move data **nightly from on-premises SQL Server**": Data Factory with a **self-hosted IR**.
- "Run **existing SSIS packages** with minimal change": the **Azure-SSIS IR**.
- "Code-free transformation": **mapping data flows** or **Dataflow Gen2**.
- "Large-scale code-based transformation with Spark": **Azure Databricks**.

## Worked example

A retailer wants daily sales from 40 on-premises SQL Server databases, clickstream files from blob storage and its legacy SSIS packages all running in Azure. The design: Data Factory with a **self-hosted IR** on two servers in the datacentre for high availability; an **incremental copy** using a watermark column; a **storage event trigger** for new clickstream files; the **Azure-SSIS IR** for the existing packages; and a **Databricks** notebook, called by the pipeline, that builds the cleaned sales tables in Delta Lake. Connection strings live in Key Vault, reached through Data Factory's managed identity.

## Try it

1. Create a resource group and a data factory: `az group create -n rg-az305-adf -l westeurope`, then `az datafactory create -g rg-az305-adf -n adf-az305-<unique> -l westeurope` (the `datafactory` CLI extension installs when prompted).
2. Open **Azure Data Factory Studio**, select **Manage**, then **Integration runtimes**, and look at the three types offered under **New**.
3. Open **Author** and start a pipeline with a **Copy data** activity to see the source and sink options. Don't run it.
4. Clean up: `az group delete -n rg-az305-adf --yes`.

## Exam tips

- On-premises or private sources: **self-hosted integration runtime**.
- Existing SSIS packages: **Azure-SSIS integration runtime**.
- Load only changes: **watermark** or **change data capture**.
- Fabric-first organisations: **Data Factory in Fabric** and **mirroring** into OneLake.

## Key terms

- **Pipeline:** a group of activities that perform a task together.
- **Linked service:** connection information for a data store or compute service.
- **Integration runtime:** the compute infrastructure Data Factory uses.
- **Mapping data flow:** visual transformation running on managed Spark.
- **Mirroring:** near real-time replication of a database into OneLake.
