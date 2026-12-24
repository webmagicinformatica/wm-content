# Defender for Databases: Azure SQL, SQL servers on machines, open-source relational databases and Azure Cosmos DB

At two in the morning, a web form starts sending odd strings to an orders database: quotes, `OR 1=1`, and `UNION SELECT`. Auditing would record every statement, but nobody reads audit logs at two in the morning. Microsoft Defender for Cloud's database plans watch the activity for you, raise an alert with the suspicious statement in it, and also scan your databases for weaknesses before anyone attacks them.

## The Defender for Databases plan

In **Defender for Cloud > Environment settings > (subscription) > Defender plans**, the **Databases** plan is a bundle. Turn it on as a whole, or choose **Select types** and switch individual plans on or off:

| Plan | Protects |
|---|---|
| **Defender for Azure SQL Databases** | Azure SQL Database, SQL Managed Instance, Azure Synapse dedicated SQL pools |
| **Defender for SQL servers on machines** | SQL Server on Azure VMs, and SQL Server on other machines through Azure Arc |
| **Defender for open-source relational databases** | Azure Database for PostgreSQL and MySQL flexible servers, and supported Amazon RDS engines |
| **Defender for Azure Cosmos DB** | Azure Cosmos DB for NoSQL accounts |

Each plan is billed separately; check the current pricing page. You can also enable the plans with the Azure CLI:

```bash
az security pricing create -n SqlServers --tier Standard
az security pricing create -n SqlServerVirtualMachines --tier Standard
az security pricing create -n OpenSourceRelationalDatabases --tier Standard
az security pricing create -n CosmosDbs --tier Standard
```

## SQL vulnerability assessment

Defender for Azure SQL includes **vulnerability assessment**: a scan against a knowledge base of rules for misconfigurations, excessive permissions and unprotected sensitive data.

- **Express configuration** is the recommended mode. Defender for Cloud stores the results itself, so **no storage account is needed**. Recurring scans are always on.
- **Classic configuration** stores results in a storage account you manage. Its APIs are scheduled for retirement, so move to express configuration.
- **Baselines**: when a finding is acceptable in your environment, for example a known admin login, approve it as the baseline. Later scans report only deviations from it. In express configuration, a baseline takes effect without a rescan, and you can set several rules at once.
- Findings also appear as the recommendation **SQL databases should have vulnerability findings resolved**, with remediation scripts.
- Changing the settings needs **SQL Security Manager** (or Security Admin with the newer API); reading results needs Security Reader or Security Admin.

## Advanced threat protection alerts

Threat protection learns normal activity and alerts on anomalies. Typical SQL alerts:

- **A possible vulnerability to SQL injection**: an application produced a faulty statement that suggests injectable code.
- **Potential SQL injection**: an active exploit attempt against an injectable statement.
- **Brute force** attempts against logins, with successful attempts flagged separately.
- **Access from an unusual location** or by an **unfamiliar principal**.
- **Potential data exfiltration**: an unusual amount of data extracted.

Each alert shows the statement, client IP address, principal and application, maps to MITRE ATT&CK tactics, and goes to Defender XDR and Microsoft Sentinel.

## SQL servers on machines

Defender for SQL servers on machines protects SQL Server 2012 and later on Windows.

- **Azure VMs** are registered as **SQL virtual machines** through the SQL IaaS Agent extension.
- **Machines outside Azure** (on-premises, AWS, Google Cloud) must first be onboarded with **Azure Arc** and registered as **Arc-enabled SQL Server instances**.
- The plan is moving to a **new agent architecture**: Defender for Cloud deploys the **Defender for SQL** extension rather than relying on the older Azure Monitor Agent workspace setup. Check the current documentation for the transition status.
- Don't block the Defender for SQL and SQL IaaS extensions with policy, and allow outbound HTTPS to the Arc data services endpoints.
- After enabling, use **Verify machine protection**; discovery can take a few hours.

## Azure Cosmos DB

Defender for Azure Cosmos DB needs no agent and watches the data plane and key operations. Alerts include:

- **Access from a Tor exit node** or from a suspicious IP address
- **Unusual volume of data extracted**
- **Extraction of Azure Cosmos DB account keys via a potentially malicious script**, the key enumeration pattern used by attack toolkits
- **SQL injection** attempts against Cosmos DB queries

## Responding to an alert

1. **Read the alert**: the suspicious statement, the source IP address, the principal and the application.
2. **Contain**: remove or tighten the firewall rule that admits that IP address, or block it at the web application firewall.
3. **Rotate credentials**: SQL passwords, or Cosmos DB keys after key extraction (better, move to Microsoft Entra authentication and disable key access).
4. **Fix the cause**: parameterize the query in the application and close the vulnerability assessment findings.
5. Mark the alert resolved, or create a suppression rule for known false positives.

## Worked example

Contoso enables the full Databases plan on its production subscription. Its Azure SQL servers use express vulnerability assessment; the first scan flags two findings, one fixed with the provided script and one approved as baseline. Two on-premises SQL Server machines are onboarded with Azure Arc.

Weeks later, the alert **Potential SQL injection** arrives. It shows a statement ending in `' OR 1=1 --` from the `orders-web` application. The team blocks the source address at the web application firewall, fixes the query to use parameters, and checks the audit log for what the statement returned.

## Try it

1. In **Defender for Cloud > Environment settings**, open a test subscription's **Defender plans** and choose **Select types** on Databases to see the four plans. Turn on only what you will test.
2. On a test Azure SQL database, open **Microsoft Defender for Cloud** in the database menu and run a vulnerability scan with express configuration.
3. Approve one finding as baseline and confirm it no longer counts.
4. Clean up: turn the plans you enabled back off (`az security pricing create -n SqlServers --tier Free`) and delete any test databases.

## Exam tips

- The Databases plan bundles four plans; enable them together or per type with **Select types**.
- SQL vulnerability assessment **express configuration** needs no storage account.
- SQL Server outside Azure needs **Azure Arc** before Defender for SQL servers on machines can protect it.
- Know the alert families: SQL injection, brute force, unusual location or principal, data exfiltration, and Cosmos DB key extraction.

## Key terms

- **Vulnerability assessment baseline**: findings you accept, so later scans show only changes.
- **Express configuration**: vulnerability assessment with Microsoft-managed result storage.
- **Advanced threat protection**: anomaly-based alerts on database activity.
- **Arc-enabled SQL Server**: a SQL Server instance outside Azure registered through Azure Arc.
