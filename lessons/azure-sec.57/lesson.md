# Querying Microsoft Purview Audit in Microsoft Defender XDR

A manager reports that a departing employee "took files with them". In the same week, finance notices that a director's mailbox has been forwarding invoices to an outside address. Both questions are about **user activity in Microsoft 365**: who did what, when, and from where. **Microsoft Purview Audit** records that activity, and **advanced hunting** in the **Microsoft Defender portal** lets you query it with KQL and join it to identity and device data.

## Microsoft Purview Audit

**Audit** records user and admin activity across Microsoft 365 services, such as Exchange Online, SharePoint, OneDrive and Teams, Microsoft Entra ID sign-ins and directory changes, Power Platform, and **Copilot and AI app interactions**.

| | Audit (Standard) | Audit (Premium) |
|---|---|---|
| Default retention | **180 days** | **1 year** (Exchange, SharePoint, OneDrive and Entra records) |
| Longer retention | No | **10-year** retention with an add-on licence |
| Extra | Search in the Purview portal, export | Custom audit retention policies, intelligent insights such as MailItemsAccessed, higher API bandwidth |

Audit is on by default for most organizations. Check licensing for Premium on the current Microsoft 365 licensing guidance.

## Two ways to search

- **Purview portal > Audit**: a search form (dates, users, activities, record types). Results come as an asynchronous job you can export to CSV. Use it for long look-backs within the retention period and for compliance evidence.
- **Defender portal > Investigation & response > Hunting > Advanced hunting**: KQL over near-real-time tables. Use it for fast investigations, joins to other security data, custom detections and automation. Advanced hunting keeps data for **30 days**; for longer, query Purview Audit or a Microsoft Sentinel workspace.

## The tables

- **CloudAppEvents**: activity from Microsoft 365 and other cloud apps, populated by **Microsoft Defender for Cloud Apps**. Turn on **Settings > Cloud apps > App connectors > Microsoft 365** with **Microsoft 365 activities** selected. Key columns: `Timestamp`, `ActionType`, `Application`, `AccountObjectId`, `AccountDisplayName`, `IPAddress`, `CountryCode`, `ObjectName`, `RawEventData`. Copilot interactions also appear here.
- **OfficeActivity**: Microsoft Sentinel's table for Exchange, SharePoint and Teams audit data from the Microsoft 365 connector (free to ingest). Visible in advanced hunting when Sentinel is onboarded to the Defender portal.
- Join tables: **IdentityInfo** (department, manager), **AADSignInEventsBeta** or **EntraIdSignInEvents** (sign-ins), **DeviceInfo** and **DeviceFileEvents** (devices).

## KQL patterns

Filter by time, `ActionType` and the user's **object ID** (stable even when names change), then summarize.

```kusto
// Mass downloads in the last 7 days
CloudAppEvents
| where Timestamp > ago(7d)
| where ActionType == "FileDownloaded"
| summarize Files = dcount(ObjectName), FirstSeen = min(Timestamp), LastSeen = max(Timestamp)
    by AccountObjectId, AccountDisplayName
| where Files > 100
| order by Files desc
```

```kusto
// Mailbox forwarding changes
CloudAppEvents
| where Timestamp > ago(30d)
| where ActionType in ("New-InboxRule", "Set-InboxRule", "Set-Mailbox")
| where tostring(RawEventData) has_any ("ForwardTo", "RedirectTo", "ForwardingSmtpAddress")
| project Timestamp, AccountDisplayName, ActionType, IPAddress, CountryCode, RawEventData
```

Join to identities to add context:

```kusto
| join kind=leftouter (IdentityInfo | summarize arg_max(Timestamp, Department) by AccountObjectId) on AccountObjectId
```

The same approach answers "what did this agent or Copilot session do?": filter `CloudAppEvents` on Copilot interaction actions for the account or agent, and read the resources it touched in `RawEventData`.

## Permissions

- **Purview**: the **Audit Reader** role group (or **Audit Manager**), which contains the View-Only Audit Logs or Audit Logs roles, to search the audit log.
- **Defender portal**: **Security Reader** or a Defender XDR **unified RBAC** role with security data read permissions to run advanced hunting; Defender for Cloud Apps must be deployed for `CloudAppEvents`.

## Worked example

Contoso investigates the two reports.

1. **Departing employee**: the download query shows `Ravi Kumar` downloaded 1,240 files from a finance SharePoint site over two evenings, from a new IP address in a country he doesn't work from. Joining `IdentityInfo` confirms he is in the sales department.
2. **Forwarding rule**: the forwarding query finds `New-InboxRule` on the director's mailbox with `ForwardTo` set to an external address, created from an IP address that also appears in a risky sign-in the same morning.
3. The analyst saves both queries, turns the forwarding query into a **custom detection rule**, and exports the Purview audit search for the HR case, since that record must cover 90 days.

## Try it

1. Confirm the Microsoft 365 app connector in Defender for Cloud Apps includes Microsoft 365 activities.
2. In advanced hunting, run `CloudAppEvents | summarize count() by ActionType | top 20 by count_`.
3. Run the forwarding query against your own test mailbox after creating a harmless inbox rule.
4. Clean up: delete the test inbox rule and any saved queries you don't need.

## Exam tips

- Purview Audit retention: **180 days** Standard, **1 year** Premium, **10 years** with the add-on.
- In advanced hunting, Microsoft 365 activity is in **CloudAppEvents**, which needs **Defender for Cloud Apps** with the Microsoft 365 connector.
- Advanced hunting covers **30 days**; use Purview Audit search or Sentinel for longer.
- Filter on **ActionType** and **AccountObjectId**, and join to **IdentityInfo** for context.

## Key terms

- **ActionType**: the activity name, such as `FileDownloaded`.
- **RawEventData**: the original audit record in JSON.
- **Custom detection rule**: a saved hunting query that runs on a schedule and raises alerts.
