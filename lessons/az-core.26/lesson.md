# Microsoft Purview: data governance, risk and compliance

An auditor asks a retailer a hard question: "Where do you keep customers' credit card numbers, and who can see them?" The data is spread across Azure SQL databases, storage accounts, an Amazon S3 bucket, an old on-premises SQL Server and thousands of Microsoft 365 files. Nobody knows the full answer. **Microsoft Purview** is built to find it.

## What Microsoft Purview is

**Microsoft Purview** is a family of **data governance, risk and compliance** solutions. It gives you **one view of your data** across **on-premises**, **multicloud** and **software-as-a-service (SaaS)** sources. Purview brings together what used to be **Azure Purview** and the **Microsoft 365 compliance** solutions.

Purview has two broad areas.

## Data governance

Purview **discovers, scans and classifies** your data so you know what you have:

- The **Data Map** connects to sources such as **Azure SQL Database**, **Azure Storage**, **Azure Data Lake Storage**, **Amazon S3** and **on-premises SQL Server**, and scans them automatically.
- **Classification** recognises sensitive data types, such as **credit card numbers**, passport numbers and other **personal data**.
- The **Unified Catalog** lets people **search** for data, understand what it means and find who owns it.
- **Data lineage** shows how data **moves and changes**, for example from a source database through a data pipeline into a report.

## Risk and compliance

Purview also helps **protect** sensitive data and **meet regulations**:

| Solution | What it does |
|---|---|
| **Information Protection** | Classify and protect data with **sensitivity labels** (for example Confidential), which can encrypt files |
| **Data loss prevention (DLP)** | Stop sensitive data being shared where it shouldn't, such as emailing card numbers outside the company |
| **Insider risk management** | Detect risky activity by users inside the organisation |
| **eDiscovery** | Find and hold content for legal cases |
| **Audit** | Record and search user and admin activity |
| **Compliance Manager** | Track your compliance against regulations with a **compliance score** and improvement actions |

## Where you use Purview

Purview has its own web portal, separate from the Azure portal, where data officers, compliance teams and administrators work. Typical people who use it:

- **Data owners and stewards**, who describe datasets in the catalog and approve who can use them.
- **Data analysts and scientists**, who search the catalog to find trusted data instead of copying spreadsheets.
- **Compliance and legal teams**, who run eDiscovery cases, review audit logs and track Compliance Manager scores.
- **Security teams**, who set data loss prevention and insider risk policies.

Some features are billed by use (for example scanning data sources), and some need Microsoft 365 or Microsoft Purview licences.

## How it fits with other Azure tools

- **Azure Policy** governs **resource configuration** (which regions, which settings).
- **Microsoft Defender for Cloud** protects resources from **threats**.
- **Microsoft Purview** governs the **data itself**: what it is, where it is, how sensitive it is and who uses it.

## A worked example

1. The retailer registers its Azure SQL databases, storage accounts, S3 bucket and on-premises SQL Server in the **Data Map**.
2. Scans **classify** columns containing credit card numbers.
3. The **Unified Catalog** shows each source, its owner and the **lineage** into the sales reports.
4. **Sensitivity labels** mark exported files as Highly Confidential, and a **DLP** policy blocks emailing them outside the company.
5. The auditor gets a clear answer.

## Exam tips

- Clue words for **Purview**: **"discover and classify data across sources"**, **"data lineage"**, **"data governance"**, **"compliance across Microsoft 365 and Azure"**.
- Purview covers **on-premises, multicloud and SaaS** data, not just Azure.
- Don't confuse it with **Azure Policy** (resource rules) or **Defender for Cloud** (security posture and threats).

## Key terms

- **Data governance**: knowing and managing what data you have and how it's used.
- **Data lineage**: the path data takes from source to destination.
- **Sensitivity label**: a tag that classifies and can protect content.
- **Data loss prevention**: rules that stop sensitive data leaving where it should stay.
