# Custom log tables, table plans and data retention in Microsoft Sentinel

An application team sends you JSON audit logs from a custom app. The network team wants a year of verbose proxy logs kept for investigations. The auditors ask for seven years of sign-in history. Putting everything into the same table type, with the same retention, would either blow your budget or leave gaps. Microsoft Sentinel lets you choose, **per table**, how data is stored and for how long.

## Custom tables

Data that has no built-in table goes into a **custom table**, whose name ends in **`_CL`** (for example `ContosoAppAudit_CL`). Modern custom tables are **DCR-based**: a data collection rule defines the incoming stream, an optional KQL **transformation**, and the destination table. Ways to fill them:

- **Logs Ingestion API**: your app or a script sends JSON over HTTPS to a **data collection endpoint (DCE)** or directly to the DCR's ingestion endpoint, authenticating with a Microsoft Entra app or managed identity that has the **Monitoring Metrics Publisher** role on the DCR.
- **Text and JSON log files with AMA**: the Azure Monitor Agent reads log files on a VM or Arc-enabled server ("Custom logs via AMA").
- Some content hub connectors create their own custom tables.

Create a custom table in the portal (**Log Analytics workspace > Tables > Create > New custom log (DCR-based)**) by uploading a sample file, or with the CLI:

```bash
az monitor log-analytics workspace table create \
  --resource-group rg-sec --workspace-name law-sec \
  --name ContosoAppAudit_CL \
  --columns TimeGenerated=datetime UserName=string Action=string Result=string
```

## Tiers and table plans

| | Analytics | Basic | Auxiliary / data lake |
|---|---|---|---|
| Best for | Primary security data: detections, hunting, correlation | Medium-touch data for troubleshooting and response | High-volume, low-touch secondary data: firewall, proxy, NetFlow, audit |
| Ingestion cost | Standard | Reduced | Minimal |
| Queries | Full KQL, no per-query charge | Full KQL, billed per query | Full KQL, slower, billed per query |
| Analytics rules and alerts | Yes | Simple log alerts | No |
| Restore | Yes | Yes | No |

In a workspace onboarded to the **Microsoft Sentinel data lake**, you think in two **tiers**: the **analytics tier** for primary security data and the **data lake tier** for secondary data. You manage tiers and retention in the Defender portal's table management experience (**Microsoft Sentinel > Configuration > Tables**). Data in the lake is queried with KQL, **KQL jobs** and notebooks, and a KQL job can write a summary back to the analytics tier.

## Retention

Each table has two settings:

- **Analytics (interactive) retention**: how long the data is fully queryable at high performance. For a Sentinel workspace the default is **90 days**, included at no extra retention charge; you can extend it up to **two years**.
- **Total retention**: how long the data is kept at all, up to **12 years**. Data older than the analytics retention moves to low-cost long-term storage (the data lake tier, when onboarded).

Set the workspace default, then override **per table**:

```bash
az monitor log-analytics workspace table update \
  --resource-group rg-sec --workspace-name law-sec \
  --name SigninLogs --retention-time 180 --total-retention-time 2556
```

## Getting old data back

- **Search job**: runs a KQL query over long-term data in the background and writes matching rows to a new table ending in **`_SRCH`**, which you can then query normally.
- **Restore**: brings a time range of a table back into interactive (hot) storage for a period, for heavy investigation. Not available for Auxiliary tables.
- **Summary rules**: aggregate high-volume data on a schedule into a smaller analytics table, for example hourly counts of denied connections.

## Cutting cost with transformations

A DCR transformation runs before storage. You can **drop noisy columns** (`project-away RawPayload`), **drop rows** (`where Action != "Allowed"`), or **split** a stream, sending security-relevant rows to an analytics table and the rest to a cheaper table.

## Worked example

Contoso's three requests:

1. **App audit logs**: a DCR-based table `ContosoAppAudit_CL` fed by the Logs Ingestion API, Analytics tier, 90 days interactive, one year total. An analytics rule alerts on repeated `Result == "Denied"`.
2. **Proxy logs**: about 200 GB a day, sent to the **data lake tier** with one year total retention; a daily KQL job writes per-user summaries into an analytics table.
3. **Sign-in history**: `SigninLogs` keeps 180 days interactive and seven years total (2,556 days).

Months later, an investigation needs a user's sign-ins from three years ago. A **search job** pulls the matching rows into `SigninLogs_SRCH` in a few minutes.

## Try it

1. In a test workspace, open **Tables** and look at the plan, analytics retention and total retention columns.
2. Create a small DCR-based custom table from a sample JSON file.
3. Change one table's total retention, then set it back.
4. Clean up: delete the custom table, its DCR and DCE.

## Exam tips

- Custom tables end in **`_CL`** and are fed through a **DCR**: the **Logs Ingestion API** or **AMA** text and JSON logs.
- **Analytics** tier for detections; **Basic** and **Auxiliary / data lake** for verbose, low-touch data at lower cost.
- Sentinel workspaces keep **90 days** of analytics retention by default (up to two years); total retention goes up to **12 years**.
- Use a **search job** to query long-term data, **restore** for heavy investigation, and **transformations** to drop data before you pay for it.

## Key terms

- **DCE**: data collection endpoint, an ingestion URL.
- **Total retention**: how long data is kept, including long-term storage.
- **Search job**: a background query that writes results to a `_SRCH` table.
