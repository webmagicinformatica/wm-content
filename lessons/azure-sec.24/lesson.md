# Securing Azure Virtual WAN: secured virtual hubs, routing intent and Azure Firewall Manager

A company has two hundred branch offices, remote workers and virtual networks in three regions. Building and routing a customer-managed hub in each region, with route tables on every spoke, is a full-time job, and one missed route means traffic skips the firewall. Azure Virtual WAN takes over the hub; a secured hub and routing intent make sure every packet passes the firewall.

## Virtual WAN in brief

**Azure Virtual WAN** is a networking service with **Microsoft-managed hubs**. Each **virtual hub** is a regional hub that connects:

- **virtual networks** (through hub virtual network connections),
- **branches**, over **site-to-site VPN** or **ExpressRoute**,
- **users**, over **point-to-site VPN**.

Hubs in the same Virtual WAN are connected to each other automatically, so traffic can travel any-to-any between regions. Security features need the **Standard** Virtual WAN type, not Basic.

## Secured virtual hub

A **secured virtual hub** is a virtual hub with a security solution deployed inside it:

- **Azure Firewall**, managed through **Azure Firewall Manager** with a **firewall policy**;
- or a supported **network virtual appliance (NVA)** or **security software-as-a-service (SaaS)** solution deployed in the hub.

Azure Firewall Manager applies **parent and child policies** across many secured hubs and regions, so organisation-wide rules are defined once.

## Routing intent and routing policies

In a customer-managed hub and spoke, you write route tables yourself. In Virtual WAN, you declare the intent instead. **Routing intent** has two routing policies, each with one next hop in the hub:

- **Internet traffic policy**: internet-bound traffic from all branches (site-to-site VPN, point-to-site VPN, ExpressRoute) and all connected virtual networks goes to the firewall. The hub advertises a default route to them.
- **Private traffic policy**: all branch-to-branch, branch-to-virtual network, virtual network-to-virtual network and **inter-hub** traffic goes to the firewall. By default it covers the private (RFC 1918) ranges; add any other private prefixes you use.

Key points:

- Routing intent is the only way to inspect **inter-hub** traffic with a firewall in the hub, and it must be enabled on **every hub** so that routing stays symmetric.
- In Azure Firewall Manager, it's the **Inter-hub: Enabled** setting under **Security configuration**; the Virtual WAN hub's **Routing intent and routing policies** page offers the same, including NVA and SaaS next hops.
- You can't use it with custom route tables or with static routes pointing to virtual network connections. Its changes to the default route table can't be undone, so plan before enabling.

## Security partner providers

For internet traffic, a secured hub can use a **security partner provider**: a third-party security-as-a-service offering (Zscaler is the supported partner today). A common split is the partner for branch and virtual network internet traffic, with Azure Firewall for private traffic. Check the current documentation for supported partners.

## What still applies in the spokes

A secured hub filters traffic between places. It doesn't replace protection inside the spoke:

- **NSGs** still protect subnets and VMs in each spoke virtual network, including traffic within the spoke that never reaches the hub.
- **Azure DDoS Protection** is enabled on the **spoke virtual networks** that hold public IP addresses.

## Virtual WAN or a customer-managed hub and spoke?

| Choose Virtual WAN when | Choose a customer-managed hub when |
|---|---|
| Many branches, regions and remote users | A few virtual networks in one or two regions |
| You want Microsoft to run hub routing | You need full control of routing and hub contents |
| You want any-to-any transit, including inter-hub inspection | You run services in the hub that Virtual WAN doesn't support |

## Worked example

Contoso has a Standard Virtual WAN with hubs in West Europe and East US.

1. In **Azure Firewall Manager**, it converts both hubs to secured hubs with **Azure Firewall Premium** and the policy `afwp-global` (parent) and `afwp-eu` and `afwp-us` (children).
2. In each hub's **Security configuration**, it sets **Internet traffic** and **Private traffic** to **Azure Firewall**, and **Inter-hub** to **Enabled**.
3. It adds `100.64.0.0/10`, used by a partner network, to the private traffic prefixes in both hubs.
4. Spoke virtual networks keep their NSGs, and the two that expose public IP addresses get DDoS Protection.

Now a branch in Paris reaching a virtual network in East US passes the West Europe firewall and the East US firewall, and every branch's internet traffic is filtered, without a single user-defined route.

## Try it

1. Create a **Standard** Virtual WAN and one virtual hub in a test subscription (hub creation takes a while).
2. In **Azure Firewall Manager > Virtual hubs**, convert it to a secured hub with Azure Firewall **Basic** or **Standard** and a new policy.
3. Connect one test virtual network to the hub.
4. In the hub's **Security configuration**, set **Internet traffic** to **Azure Firewall**, then check the VM's effective routes for `0.0.0.0/0` towards the hub.
5. Clean up: delete the hub's firewall, the hub and the Virtual WAN. Hubs and firewalls are billed per hour while they exist.

## Exam tips

- A **secured virtual hub** is a Virtual WAN hub with Azure Firewall (or a supported NVA or SaaS) managed through Azure Firewall Manager.
- **Routing intent** has an internet traffic policy and a private traffic policy; it is required for inter-hub inspection and must be on in every hub.
- **Security partner providers** handle internet traffic with third-party SECaaS.
- NSGs and DDoS Protection still belong on the **spoke** virtual networks.

## Key terms

- **Virtual hub**: a Microsoft-managed regional hub in Virtual WAN.
- **Secured virtual hub**: a virtual hub with a security solution and policy.
- **Routing intent**: declarative routing that sends internet and private traffic to the hub's security solution.
- **Security partner provider**: a third-party security service for internet traffic in a secured hub.
