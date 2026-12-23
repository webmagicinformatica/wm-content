# Assessing servers, data and applications for migration with Azure Migrate

Before a single server moves, someone will ask: how many VMs do we need, how big, what will they cost each month, and which servers must move together? A spreadsheet from the datacentre team gives server names and specifications, but it doesn't say which servers are idle, which talk to each other all day, or which databases use features Azure SQL doesn't support. **Azure Migrate** answers those questions with data.

## Azure Migrate

Azure Migrate is a central hub in the Azure portal for discovering, assessing and migrating workloads. You create an **Azure Migrate project**, and its tools record everything in one place. It covers servers on **VMware**, **Hyper-V**, **physical servers** and servers in **other clouds**, plus SQL Server instances and web apps running on those servers.

## Discovery with the appliance

The **Azure Migrate appliance** is a lightweight virtual machine (or a script-installed server) you run in your own environment. Without installing agents on each server, it continuously collects:

- server configuration and **performance data** (CPU, memory, disk and network use);
- **software inventory**: installed applications, roles and features;
- **SQL Server** instances and databases;
- **web apps** on IIS and Tomcat;
- network connections for **dependency analysis**.

## Assessments

From the discovered data you create assessments:

- **Azure VM assessment:** readiness for Azure, a recommended VM size and disk type, and an estimated monthly cost. **Performance-based** sizing uses the collected utilisation (right-sizing); **as-is** sizing copies the on-premises specification.
- **Azure SQL assessment:** for each SQL Server instance, readiness and recommendations for **Azure SQL Database**, **Azure SQL Managed Instance** or **SQL Server on Azure VMs**, with the issues that block each target.
- **Web app assessment:** readiness of ASP.NET and Java web apps for **Azure App Service**, or for containers on **Azure Kubernetes Service**.
- **Azure VMware Solution assessment:** for moving VMware workloads unchanged onto Azure VMware Solution hosts.

The longer the appliance collects performance data, the more reliable a performance-based assessment is; check the current documentation for recommended collection periods.

## Dependency analysis

**Dependency analysis** shows which servers communicate, on which ports and processes. It can be **agentless** (collected by the appliance) or **agent-based**. Use it to group servers into migration waves, so an application and its database don't end up split across a slow link.

## The business case

The **business case** uses the same data to compare total cost of ownership on-premises and in Azure, including **Azure Hybrid Benefit** and potential savings.

## SQL Server assessment beyond Azure Migrate

**SQL Server enabled by Azure Arc** connects on-premises SQL Server instances to Azure and provides continuous migration assessments for them.

## Retired tools

- **Data Migration Assistant (DMA)** was retired in July 2025.
- **Azure Data Studio**, including its Azure SQL migration extension, was retired in February 2026.

Use Azure Migrate, SQL Server enabled by Azure Arc and the **Azure Database Migration Service** instead. You may still meet the old tools in older material.

## Worked example

A company runs 300 VMware VMs and 20 SQL Server instances.

1. Create an Azure Migrate project and deploy the appliance on the vSphere cluster.
2. After the data collection period, run a **performance-based Azure VM assessment**: many servers right-size to smaller VMs than their specifications suggest.
3. Run an **Azure SQL assessment**: most databases are ready for SQL Managed Instance; two use a feature that only SQL Server on a VM supports.
4. Use **agentless dependency analysis** to find that the order system, its API and its database must move in the same wave.
5. Generate the **business case** for the finance team.

## Try it

1. In the portal, open **Azure Migrate**, select **Servers, databases and web apps**, and select **Create project** to see the fields (subscription, resource group, project name, geography). Cancel before creating.
2. Read the **Discover** options for VMware, Hyper-V and physical servers.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Find which servers must move together" points to dependency analysis.
- "Right-size from actual usage" points to a performance-based assessment.
- "Which Azure SQL target fits each database" points to an Azure SQL assessment.
- If an answer suggests Data Migration Assistant or Azure Data Studio, remember both are retired.

## Key terms

- **Azure Migrate project:** the container for discovery, assessment and migration data.
- **Azure Migrate appliance:** the agentless collector you run on-premises.
- **Performance-based sizing:** recommending sizes from measured utilisation.
- **Dependency analysis:** mapping network connections between servers.
- **Business case:** a total cost of ownership comparison built from discovery data.
