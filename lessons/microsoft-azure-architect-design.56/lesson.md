# Optimizing network security: NSGs, Azure Firewall, DDoS Protection, WAF and private endpoints

An insurance company runs a customer portal on Azure. It must survive a flood of traffic aimed at taking it down, block SQL injection and bots, stop a compromised server from reaching other systems, and keep the customer database completely off the internet. No single control does all of that. A layered design does, with each layer catching what the others miss.

## Layer 1: DDoS Protection at the edge

**Azure DDoS Protection** protects public IP addresses against volumetric and protocol attacks, with adaptive tuning, attack telemetry and alerts.

- **DDoS Network Protection** covers all public IPs in the virtual networks of a plan, with extra benefits such as access to rapid response support.
- **DDoS IP Protection** is enabled per public IP and suits a small number of addresses.

Every Azure resource gets basic infrastructure protection; these tiers add protection tuned to your traffic. Check the current documentation for what each includes.

## Layer 2: Web Application Firewall

**Azure Web Application Firewall (WAF)** inspects HTTP(S) requests against managed rule sets for OWASP threats such as SQL injection and cross-site scripting, plus **bot protection**, rate limiting and custom rules.

- On **Azure Front Door** for global apps, stopping attacks at the edge.
- On **Azure Application Gateway** for regional apps.
- Start in **detection mode**, tune, then switch to **prevention mode**.

## Layer 3: Azure Firewall

**Azure Firewall** is a managed, stateful firewall for traffic between networks and to the internet.

- **Basic** for small businesses, **Standard** with threat intelligence and FQDN filtering, **Premium** adding **TLS inspection**, **IDPS** (intrusion detection and prevention) and **URL filtering**.
- **Azure Firewall Manager** applies firewall policies across many firewalls and secured Virtual WAN hubs.
- Inspects **north-south** (internet) and **east-west** (spoke-to-spoke) traffic in a hub.

## Layer 4: NSGs and ASGs

- **Network security groups (NSGs)** allow or deny traffic by source, destination, port and protocol at subnets and network interfaces.
- **Application security groups (ASGs)** group VMs by role (web, app, data) so rules read "web may call app on 443" instead of IP lists.
- **Service tags** (such as `Storage` or `AzureLoadBalancer`) stand for Microsoft-managed address ranges.

## Layer 5: Private access to PaaS

- **Private endpoints** (Azure Private Link) give a PaaS service, such as Azure SQL Database or a storage account, a private IP in your VNet. Pair each with a **Private DNS zone** so its name resolves to that private IP, then **disable public network access** on the service.
- **Service endpoints** are a simpler option: traffic from a subnet reaches the service over the backbone, but the service keeps a public endpoint.
- **Network security perimeter** draws a logical boundary around PaaS resources (for example storage and Key Vault) so they can talk to each other and nothing else.

## Zero Trust and visibility

- **Segment** networks and inspect east-west traffic, not just the internet edge.
- Log with **VNet flow logs** (NSG flow logs are being replaced by VNet flow logs) and analyse them with **traffic analytics**.
- Send firewall and WAF logs to Log Analytics and **Microsoft Sentinel**.

## Worked example

1. **DDoS Network Protection** covers the VNets with public IPs.
2. **Azure Front Door** with **WAF** in prevention mode and bot protection serves the portal.
3. Spoke traffic goes through **Azure Firewall Premium** in the hub, with IDPS and TLS inspection for outbound calls.
4. **NSGs with ASGs** allow only web-to-app on 443 and app-to-data on 1433.
5. The customer database uses a **private endpoint** with a private DNS zone and **public network access disabled**.
6. **VNet flow logs** and firewall logs feed traffic analytics and Microsoft Sentinel.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-sec -l <region>`.
2. Create an NSG and a rule: `az network nsg create -g rg-az305-sec -n nsg-web`, then `az network nsg rule create -g rg-az305-sec --nsg-name nsg-web -n allow-https --priority 100 --destination-port-ranges 443 --access Allow --protocol Tcp`.
3. List the default rules too: `az network nsg rule list -g rg-az305-sec --nsg-name nsg-web --include-default -o table`.
4. Clean up: `az group delete -n rg-az305-sec --yes`.

## Exam tips

- "Reach Azure SQL only from the VNet, no public endpoint" points to a private endpoint with public access disabled.
- "Inspect TLS traffic for threats" points to Azure Firewall Premium.
- "Protect a global web app from SQL injection and bots" points to WAF on Front Door.
- "Protect a few public IPs against DDoS" points to DDoS IP Protection.

## Key terms

- **NSG:** a set of allow and deny rules for network traffic.
- **ASG:** a group of VMs used as a source or destination in NSG rules.
- **WAF:** a firewall for HTTP(S) applications.
- **IDPS:** intrusion detection and prevention.
- **Private endpoint:** a private IP for a PaaS service inside a VNet.
