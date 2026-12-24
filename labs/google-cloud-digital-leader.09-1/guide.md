# Lab: Plan a migration with the six Rs

**Goal:** build a migration plan for a made-up company: discover eight workloads, choose one of the six Rs for each with a reason, and name a Google Cloud target.

**Where and cost:** a document or spreadsheet of your choice (Google Sheets or Docs work well), plus the Gemini app (gemini.google.com) with a personal Google account. Free. About 25 minutes.

**Before you start**

- Invent a company, for example "Northwind Retail", a mid-sized retailer with its own data centre.
- Use only made-up details. Don't describe your real employer's systems in a personal account.

## Make the workload table

1. Create a new spreadsheet named `Northwind migration plan`.
2. Add these column headings in row 1: `Workload`, `Discovery notes`, `Decision`, `Reason`, `Google Cloud target`.
3. List eight workloads in column A:
   - Email server
   - Old HR system
   - Customer website
   - Oracle database
   - Mainframe batch job
   - File share
   - Internal wiki
   - Data warehouse

## Add discovery notes

For each workload, write one line in **Discovery notes** covering: who uses it, what it depends on, how often it changes, and any regulation. Examples:

- Email server: "All 900 staff; on-premises mail software; patched monthly; no special regulation."
- Old HR system: "HR team only; vendor support ends next year; replaced by a SaaS HR product next spring."
- Mainframe batch job: "Runs nightly payroll; tightly linked to the mainframe; regulated payroll data."

Discovery is the first step of any migration: you can't choose well without knowing what you have.

## Choose one of the six Rs

In **Decision**, choose one for each workload, and write one reason in **Reason**:

| R | Meaning |
|---|---|
| **Retire** | Switch it off; nobody needs it |
| **Retain** | Keep it where it is for now |
| **Rehost** | Lift and shift: move it as it is, usually to virtual machines |
| **Replatform** | Move and improve: small changes to use a managed service |
| **Refactor** | Change the code to use cloud-native services |
| **Reimagine** | Rethink the process, often replacing the system completely |

A reasonable starting point:

- Email server: **reimagine** or replace with Google Workspace, because email is a common service best bought, not run.
- Old HR system: **reimagine**, because it is being replaced by a SaaS HR product.
- Customer website: **refactor** to containers, because it changes often and has traffic spikes.
- Oracle database: **replatform** or modernise, for example to a PostgreSQL-compatible database such as AlloyDB, to cut licence costs; or **rehost** first if time is short.
- Mainframe batch job: **retain** for now, because it is tightly coupled and regulated.
- File share: **rehost** to a VM, or **replatform** to Cloud Storage.
- Internal wiki: **rehost** to a virtual machine, because it is small and rarely changes.
- Data warehouse: **replatform** to BigQuery.

Your answers can differ. What matters is a clear reason linked to your discovery notes.

## Name the Google Cloud target

For every workload you move, fill in **Google Cloud target**, for example: Compute Engine, Cloud SQL, AlloyDB, Cloud Run, GKE, Cloud Storage, BigQuery or Google Workspace. Leave it blank for retired and retained workloads; for the HR system, the target is the SaaS product rather than a Google Cloud service.

## Ask Gemini to challenge your plan

1. Copy your table into the Gemini app at **gemini.google.com**.
2. Ask: `What are the risks of these migration choices? Which two would you change, and why?`
3. Read the answer critically. If you agree with a point, change two rows and add `(changed after review)` to their reason. If you disagree, write why in a note under the table.

## Check your work

Your table has eight workloads, each with discovery notes, one of the six Rs with a reason and a target, and two adjustments after the review.

## Clean up

Nothing to delete. Keep the table: the Cloud Run, cost and reliability labs reuse it.
