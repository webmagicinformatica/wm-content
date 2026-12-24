# Auditing Azure SQL Database and Azure SQL Managed Instance

A customer's records were changed overnight, and the business wants to know who did it, from where and with which statement. If auditing wasn't on, nobody can say. Auditing writes database events to a log you control, so that you can answer that question, meet compliance requirements and feed your security monitoring.

## Server-level and database-level auditing

For **Azure SQL Database**, you configure auditing on the logical server, on a database, or both (portal: **Security > Auditing**).

- **Server-level auditing** applies to every existing and new database on the server. It's the usual choice.
- **Database-level auditing** runs side by side with the server audit. It doesn't replace it.
- Don't enable both to the same destination without a reason, because every event is then written twice. Use a database-level audit when one database needs a different destination, retention or set of action groups.
- Since server auditing was re-architected (GA in July 2025), server audit logs in storage are written to one folder named `master`. For many busy databases, Microsoft now suggests database-level auditing so each database's log stays small and quick to query.

## Destinations

You can pick any combination; events are written to each.

| Destination | Good for |
|---|---|
| **Storage account** | Cheap long-term retention, `.xel` files, immutability |
| **Log Analytics workspace** | KQL queries, Microsoft Sentinel, alerts |
| **Event Hubs** | Streaming to a third-party SIEM |

- For storage, choose **Managed Identity** authentication rather than storage access keys. With a managed identity, the audit can write to a **general-purpose v2** account **behind a firewall or virtual network**. The server's identity needs the **Storage Blob Data Contributor** role on the account.
- For Log Analytics and Event Hubs, Azure creates a **diagnostic setting** with the **SQLSecurityAuditEvents** category. If someone deletes it, auditing to that destination stops silently, so alert on its deletion.
- If the server has **outbound networking restrictions**, allow the audit storage account's FQDN, or events are lost.

## What gets audited

The default policy uses three action groups:

- `BATCH_COMPLETED_GROUP`: every query and stored procedure call
- `SUCCESSFUL_DATABASE_AUTHENTICATION_GROUP`
- `FAILED_DATABASE_AUTHENTICATION_GROUP`

To audit something different, set the action groups with the Azure CLI (`--actions`), PowerShell or the REST API; the portal only offers the default set. Two cautions:

- Batch text can include **sensitive values**, such as literals in a query. Restrict who can read the logs.
- Failed sign-ins with **Microsoft Entra** credentials don't appear in the SQL audit log, because they fail before reaching the database. Look for them in the Microsoft Entra sign-in logs.

## Auditing Microsoft support operations

Turn on **Enable Auditing of Microsoft support operations** on the server's auditing page, and the actions of Microsoft support engineers who access your server during a support case are audited too. In Log Analytics they appear with the category `DevOpsOperationsAudit`.

## Azure SQL Managed Instance

Managed Instance uses **SQL Server Audit** with T-SQL, like SQL Server:

```sql
CREATE SERVER AUDIT [audit-ops] TO EXTERNAL_MONITOR;
GO
CREATE SERVER AUDIT SPECIFICATION [audit-ops-spec]
FOR SERVER AUDIT [audit-ops]
  ADD (SUCCESSFUL_LOGIN_GROUP), ADD (FAILED_LOGIN_GROUP),
  ADD (BATCH_COMPLETED_GROUP)
WITH (STATE = ON);
GO
ALTER SERVER AUDIT [audit-ops] WITH (STATE = ON);
```

- `TO URL (PATH = '<container URL>')` writes to a blob container, using a credential for that container.
- `TO EXTERNAL_MONITOR` sends events to Log Analytics or Event Hubs. First add a diagnostic setting on the instance with the **SQLSecurityAuditEvents** category (and **DevOps operations Audit Logs** for support operations).
- Microsoft support operations need their own server audit, created `WITH (OPERATOR_AUDIT = ON)`.

## Reading the logs

- **Portal audit viewer**: on the database's **Auditing** page, select **View audit logs**.
- **sys.fn_get_audit_file**: reads `.xel` files from storage in T-SQL.

```sql
SELECT event_time, action_id, server_principal_name, client_ip, statement
FROM sys.fn_get_audit_file(
  'https://stcontosoaudit.blob.core.windows.net/sqldbauditlogs/sql-contoso-prod/master/', default, default)
WHERE action_id = 'BCM';
```

- **KQL** in Log Analytics. Azure SQL Database audit records land in the `AzureDiagnostics` table with the category `SQLSecurityAuditEvents`:

```kusto
AzureDiagnostics
| where Category == "SQLSecurityAuditEvents"
| where statement_s has "UPDATE"
| project TimeGenerated, server_principal_name_s, client_ip_s, statement_s
```

## Retention and immutability

- In storage, **Retention (Days)** under **Advanced properties** defaults to **0, unlimited**. A new value applies only to logs written after the change.
- For tamper-proof logs, add a **time-based retention policy** on the container with **Allow protected append writes** set to **Append blobs** (or **Block and append blobs**), because audit files are append blobs. The storage retention must be shorter than the SQL audit retention, and audit retention can't be 0 with an immutability policy.
- Log Analytics retention is set on the workspace or table.

## Worked example

Contoso audits `sql-contoso-prod` at server level to Log Analytics (for Sentinel) and to an immutable storage container (for seven years of evidence):

```bash
az sql server audit-policy update -g rg-data -n sql-contoso-prod \
  --state Enabled --lats Enabled \
  --lawri /subscriptions/<sub-id>/resourceGroups/rg-sec/providers/Microsoft.OperationalInsights/workspaces/law-sec \
  --bsts Enabled --storage-account stcontosoaudit --retention-days 2555
```

When the overnight change is investigated, an analyst runs the KQL query above and finds the `UPDATE`, the Entra user and the client IP address in minutes.

## Try it

1. On a test logical server, open **Security > Auditing**, turn on auditing and choose a Log Analytics workspace.
2. Connect to a database and run a few queries, including a failed SQL login if SQL authentication is on.
3. After a few minutes, run the KQL query above in the workspace.
4. Open **View audit logs** on the database and compare.
5. Clean up: turn auditing off (`az sql server audit-policy update -g <rg> -n <server> --state Disabled`) and delete any test resources you created.

## Exam tips

- Server-level auditing covers all databases; a database-level audit adds to it rather than replacing it.
- Three destinations: storage, Log Analytics, Event Hubs. Storage behind a firewall needs a managed identity and a general-purpose v2 account.
- The default action groups are batch completed plus successful and failed authentication; change them with CLI, PowerShell or REST.
- Managed Instance uses `CREATE SERVER AUDIT` `TO URL` or `TO EXTERNAL_MONITOR`, plus an audit specification.

## Key terms

- **Action group**: a named set of auditable events.
- **Server audit specification**: the Managed Instance object that says which action groups a server audit collects.
- **sys.fn_get_audit_file**: a function that reads audit files from storage.
- **SQLSecurityAuditEvents**: the diagnostic category that carries SQL audit events.
