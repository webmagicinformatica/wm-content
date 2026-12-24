# Azure Firewall: SKUs, firewall policy, rule processing, threat intelligence, IDPS and TLS inspection

A VM in a spoke network downloads a tool from a site nobody has heard of, then starts talking to an address on a known botnet list. NSGs can't help: they filter by IP address and port, not by name, reputation or content. Azure Firewall sits in the middle of your network and decides, centrally, what may go out and what may come in.

## What Azure Firewall is

**Azure Firewall** is a managed, stateful network firewall with built-in high availability, availability zone support and autoscaling. By default it **denies everything** until a rule allows it. It's stateful, so return traffic for an allowed connection is allowed automatically.

## SKUs

| | Basic | Standard | Premium |
|---|---|---|---|
| Throughput | Up to 250 Mbps | Up to 30 Gbps | Up to 100 Gbps |
| Threat intelligence | Alert only | Alert or deny | Alert or deny |
| DNS proxy, network-level FQDN filtering | No | Yes | Yes |
| Web categories | No | Yes | Yes |
| IDPS | No | No | Yes |
| TLS inspection (outbound) | No | No | Yes |
| URL filtering (full path) | No | No | Yes |

Basic suits small environments; Standard is the common enterprise choice; Premium is for sensitive workloads such as payments. Costs rise from Basic to Premium; check the current pricing page.

## Firewall policy

Use **Azure Firewall Policy**, a separate resource, rather than classic rules, which are configured on the firewall itself and are the legacy approach. A policy contains:

- **Rule collection groups**, each with a priority (100 to 65,000; lower first).
- **Rule collections** inside them, each with a priority, an action (Allow or Deny) and one rule type: **DNAT**, **network** or **application**.
- **Rules**: DNAT translates inbound traffic to a private address; network rules match IP addresses, ports, protocols, service tags and (with DNS proxy) FQDNs; application rules match FQDNs, FQDN tags, web categories and, in Premium, URLs.

### Processing order

1. **Threat intelligence** filtering runs first and can block traffic before any rule.
2. A **parent policy's** rule collection groups always come before the child policy's.
3. Rules are processed by type: **DNAT, then network, then application**, whatever the priorities. Within each type, rule collection groups and then rule collections go in priority order.
4. Rules are terminating: the first match wins. If nothing matches, traffic is denied.

A common surprise: a network rule allowing TCP 443 to anything matches before an application rule that denies a site, so the site is allowed.

Inbound HTTP and HTTPS filtering belongs to a web application firewall; Azure Firewall doesn't apply application rules to inbound connections.

## Threat intelligence, IDPS and TLS inspection

- **Threat intelligence mode**: **Off**, **Alert**, or **Alert and deny**, based on Microsoft's feed of known malicious IP addresses and domains. You can allowlist false positives.
- **IDPS** (Premium): signature-based intrusion detection and prevention, in **Alert** or **Alert and deny** mode, with signature overrides and bypass lists.
- **TLS inspection** (Premium): the firewall decrypts outbound HTTPS, inspects it and re-encrypts it, so that IDPS and URL filtering can see inside. It needs an **intermediate CA certificate** stored in **Azure Key Vault**, which the policy reads through a **user-assigned managed identity**. Clients must trust that CA.

## Hub and spoke routing

- Deploy the firewall in the hub, in a subnet named **AzureFirewallSubnet** of at least **/26**.
- In each spoke subnet, a route table sends **0.0.0.0/0** with next hop type **Virtual appliance** to the firewall's **private IP address**. Add routes for traffic between spokes if it should be inspected too.
- **Forced tunnelling**, sending internet-bound traffic on to an on-premises device, needs the **Management NIC** and a subnet named **AzureFirewallManagementSubnet** (also /26), so the firewall's own management traffic still reaches Azure. Basic always uses it.

## Tags and DNS proxy

- **Service tags** (for example `Storage.WestEurope`) in network rules stand for Microsoft's IP ranges.
- **FQDN tags** (for example `WindowsUpdate`) in application rules stand for a service's known names.
- **DNS proxy**: point spoke VMs' DNS at the firewall. The firewall then resolves names the same way the clients do, which FQDN filtering in **network rules** depends on.

## Central management and logs

- **Azure Firewall Manager** manages policies across many firewalls and Virtual WAN secured hubs. A **parent policy** holds organisation-wide rules; **child policies** inherit them and add local ones.
- Use **structured (resource-specific) logs** in a Log Analytics workspace, with tables such as `AZFWNetworkRule`, `AZFWApplicationRule` and `AZFWThreatIntel`. They're easier to query than the legacy AzureDiagnostics format.
- The **Azure Firewall workbook** visualises the logs, and **policy analytics** shows rule hit counts and helps clean up unused or overlapping rules.

## Worked example

Contoso deploys a Premium firewall in `vnet-hub` with private IP address `10.0.1.4`, and a policy `afwp-contoso` with a parent policy for company-wide rules:

```bash
az network firewall policy create -g rg-hub -n afwp-contoso \
  --sku Premium --threat-intel-mode Deny --idps-mode Deny

az network route-table route create -g rg-spoke --route-table-name rt-spoke \
  -n default-to-fw --address-prefix 0.0.0.0/0 \
  --next-hop-type VirtualAppliance --next-hop-ip-address 10.0.1.4
```

Rule collection group `rcg-app` (priority 200) holds a DNAT collection publishing a jump service, a network collection allowing DNS to the firewall and NTP, and an application collection allowing `*.contoso.com` and the `WindowsUpdate` FQDN tag. TLS inspection uses an intermediate CA in `kv-contoso-fw`.

Now the botnet address is blocked by threat intelligence before any rule runs, and the unknown download site matches no application rule, so it's denied.

## Try it

1. In a test hub virtual network, add an **AzureFirewallSubnet** (/26) and deploy a **Standard** firewall with a new firewall policy.
2. Add an application rule collection that allows `www.example.com` on HTTPS from a test subnet.
3. Add a route table to the test subnet sending `0.0.0.0/0` to the firewall's private IP address.
4. From a VM, browse to `www.example.com` (allowed) and another site (denied), then find both in `AZFWApplicationRule`.
5. Clean up: delete the resource group. A firewall is billed per hour while it exists.

## Exam tips

- Order: threat intelligence, then **DNAT, network, application**; parent policy before child.
- IDPS, TLS inspection and URL filtering are **Premium** only; Basic has threat intelligence in alert mode only.
- Spoke route: **0.0.0.0/0** to the firewall's **private** IP address; **AzureFirewallSubnet** /26.
- Forced tunnelling needs the Management NIC and **AzureFirewallManagementSubnet**.
- TLS inspection needs an intermediate CA in Key Vault and a user-assigned managed identity.

## Key terms

- **Firewall policy**: the resource that holds rules and settings for one or more firewalls.
- **Rule collection group**: a prioritised container of rule collections.
- **IDPS**: intrusion detection and prevention by signatures.
- **DNS proxy**: the firewall answering clients' DNS queries so FQDN rules stay consistent.
