# Scenario review: storage, databases and networking

"Secure storage, databases, and networking" is the largest SC-500 skill area, at 25–30% of the exam. Its questions often show a hub-and-spoke network, a storage account, a SQL database and an on-premises site, then ask which single control meets the requirement. Most wrong answers are real controls that solve a neighbouring problem. This review maps the clue words, then works through five scenarios with the traps explained.

## Clue words and what they point to

| Clue in the question | Points to |
|---|---|
| "no account keys", "Entra ID only" for storage | **AllowSharedKeyAccess = false** (this also blocks account and service SAS) |
| "temporary access signed by an Entra identity" | **user delegation SAS** |
| "revoke a SAS without rotating keys" | a **stored access policy** on the container |
| "scan uploads for malware" | **Defender for Storage** malware scanning |
| "only Entra identities can sign in to SQL" | **Microsoft Entra-only authentication** (set the Entra admin first) |
| "DBAs must not see the values" | **Always Encrypted** (keys stay with the client) |
| "your own key for data at rest" in SQL | **TDE with a customer-managed key** |
| "group VMs by role, not IP" | **application security groups** |
| "central rule app teams can't override" | **Azure Virtual Network Manager security admin rule** (Deny or Always Allow) |
| "private IP for a PaaS service" | **private endpoint** plus the **privatelink** DNS zone |
| "publish your own service privately to other tenants" | **Private Link service** behind a **Standard Load Balancer** |
| "TLS inspection", "IDPS", "full URL filtering" | **Azure Firewall Premium** |
| "inspect traffic between Virtual WAN hubs" | **secured virtual hub** with **routing intent** |
| "VPN users must pass MFA and Conditional Access" | point-to-site with **Microsoft Entra ID** authentication (OpenVPN, Azure VPN Client) |
| "replace the VPN with per-app access" | **Microsoft Entra Private Access** |
| "which rule blocks this flow?" | **IP flow verify**; all rules on a NIC: **effective security rules**; which route: **next hop** |

## Five worked scenarios

**1. Storage without keys.** Auditors require that no one can use storage account keys. A partner needs read access to one container for 24 hours.
- Right: set **AllowSharedKeyAccess = false** and give the partner a **user delegation SAS**, signed with Entra credentials.
- Wrong: a service SAS (signed with the account key, so it stops working once Shared Key is off); rotating keys (keys still work); a stored access policy (useful to revoke a service SAS, but it still relies on the key).

**2. SQL reachable only privately.** An Azure SQL logical server must be reachable only from the app's virtual network, and only Entra identities may sign in.
- Right: a **private endpoint** with **public network access disabled**, and **Microsoft Entra-only authentication**.
- Wrong: "**Allow Azure services and resources to access this server**" (lets in Azure services from any tenant); a firewall rule for the app's outbound IP (still a public path); TDE with a customer-managed key (protects data at rest, not access).

**3. Rules app teams can't override.** A central team must block inbound RDP from the internet across 200 virtual networks. App teams manage their own NSGs.
- Right: an **Azure Virtual Network Manager security admin rule** with **Deny**, deployed to each region. It is evaluated **before** NSGs.
- Wrong: an NSG in each VNet (app teams can change it); application security groups (they group VMs inside NSG rules; they don't enforce anything centrally); an Azure Policy that audits NSGs (reports, doesn't block traffic).

**4. Private endpoint, public answer.** After creating a private endpoint for a storage account, a VM in a peered spoke still resolves the account to its public IP address.
- Right: link the **privatelink.blob.core.windows.net** private DNS zone to the spoke (or the hub DNS used by it), with a **DNS zone group** on the endpoint. On-premises clients need **Azure DNS Private Resolver**.
- Wrong: a service endpoint (different feature, still the public IP); an NSG rule (doesn't change DNS); a second private endpoint (same DNS problem).

**5. Remote access and inspection.** Remote staff must reach three internal web apps with MFA and different Conditional Access policies per app, without a full network VPN. Outbound traffic from Azure must be inspected for threats in encrypted traffic.
- Right: **Microsoft Entra Private Access** with **per-app access** (Global Secure Access apps), and **Azure Firewall Premium** with **TLS inspection** and **IDPS**.
- Wrong: point-to-site VPN with Entra ID (MFA, but network-level, not per app); Quick Access (one broad app, one set of policies); Azure Firewall Standard (no TLS inspection or IDPS).

## Troubleshooting tools, compared

| Question | Tool |
|---|---|
| Is this specific flow allowed, and by which rule? | **IP flow verify** |
| Which rules apply to this NIC, combined? | **Effective security rules** |
| Where does this packet go next? | **Next hop** |
| Can A reach B end to end? | **Connection troubleshoot** |

## Try it

1. Write one scenario for each clue in the table and test yourself with the answer covered.
2. In your notes, list the wrong answers from each worked scenario and why each fails.
3. Repeat the private endpoint and Network Watcher labs if scenario 4 or the tools table caught you out.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Storage: **Shared Key off** also kills account and service SAS; prefer a **user delegation SAS**.
- SQL: **private endpoint + public access disabled**; never rely on "Allow Azure services"; **Always Encrypted** hides values from DBAs, **TDE** doesn't.
- Central, non-overridable rules: **AVNM security admin rules**; grouping by role: **ASGs**.
- Private endpoint DNS: the **privatelink** zone, linked and populated; **Private Link service** needs a **Standard Load Balancer**.
- **IP flow verify** for one flow, **effective security rules** for all rules, **next hop** for routing.

## Key terms

- **Neighbouring control**: a real control that solves a related but different problem, the usual trap.
- **Security admin rule**: a Virtual Network Manager rule evaluated before NSGs.
