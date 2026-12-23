# Network security groups and application security groups: rules, priorities and effective security rules

A web server in a subnet can't be reached on port 443, even though the admin added an allow rule to the VM's network security group. The reason is a second NSG on the subnet that nobody remembered. To fix problems like this you need to know how rules are ordered, where NSGs attach, and how to see the rules that actually apply.

## NSG rules

A **network security group (NSG)** is a list of allow and deny rules for traffic into and out of Azure resources in a virtual network. Each rule has:

| Field | What it holds |
|---|---|
| **Priority** | A number from **100 to 4096**. Lower numbers are checked first. |
| **Source and destination** | An IP address or range, a **service tag**, or an **application security group** |
| **Port and protocol** | For example TCP 443, UDP 53, or Any |
| **Direction** | Inbound or outbound |
| **Action** | Allow or deny |

Rules are checked in priority order, and **the first match wins**. Once a packet matches, no further rules are checked. Leave gaps between priorities (100, 200, 300) so you can insert rules later.

NSGs are **stateful**. If an inbound rule allows a connection, the return traffic is allowed automatically, with no matching outbound rule needed.

## Default rules

Every NSG has six default rules at priorities 65000 to 65500. You **can't delete** them, but you can **override** them with your own rules at a lower number.

| Inbound | Outbound |
|---|---|
| **AllowVnetInBound** | **AllowVnetOutBound** |
| **AllowAzureLoadBalancerInBound** | **AllowInternetOutBound** |
| **DenyAllInBound** | **DenyAllOutBound** |

So by default, traffic inside the virtual network and from the Azure load balancer's probes is allowed in, everything else from outside is denied, and outbound traffic to the virtual network and the internet is allowed.

## Subnet and NIC association

You can associate an NSG with a **subnet**, a **network interface (NIC)**, or both. When both exist, traffic must be allowed by **both**:

- **Inbound**: the subnet NSG is checked first, then the NIC NSG.
- **Outbound**: the NIC NSG is checked first, then the subnet NSG.

Think of two security desks: one at the building door (the subnet) and one at the office door (the NIC). You need a pass at both. Many teams use subnet NSGs only, which keeps rules in one place.

## Service tags

A **service tag** is a named group of IP prefixes that Microsoft keeps up to date. Common ones:

- **Internet**: addresses outside the virtual network and not owned by Azure services.
- **VirtualNetwork**: the virtual network's address space, peered networks and connected on-premises ranges.
- **AzureLoadBalancer**: the source of the load balancer's health probes.
- **Storage.EastUS**: Azure Storage in one region. Regional tags exist for many services.

## Application security groups

An **application security group (ASG)** groups VMs' NICs by role, such as **asg-web** and **asg-db**. You then write rules between ASGs instead of IP addresses: "allow TCP 1433 from asg-web to asg-db". New web servers just join asg-web, and the rule covers them. The ASG and the NICs in it must be in the **same virtual network**.

## Effective security rules

To see what really applies to a VM, open the NIC's **Effective security rules** in the portal, or run `az network nic list-effective-nsg`. It combines the subnet and NIC NSGs and expands service tags and ASGs. Effective security rules show only for a running VM, because they are read from the active network interface.

**IP flow verify** in Network Watcher tests one packet (source, destination, port, protocol) and tells you whether it's allowed and **which rule** decided.

## Worked example

A subnet NSG has rule 200 allowing TCP 443 from Internet to asg-web. The NIC NSG on web-01 has rule 100 denying all inbound from Internet. An HTTPS request passes the subnet desk at rule 200, then hits the NIC desk, where rule 100 denies it. IP flow verify names the NIC rule. The admin removes the NIC NSG and keeps all rules on the subnet. A second rule, priority 300, allows TCP 1433 from asg-web to asg-db, so the database is never open to the internet.

## Try it

1. Create a resource group for the exercise: `az group create -n rg-nsg-lab -l <region>`.
2. Create an NSG: `az network nsg create -g rg-nsg-lab -n nsg-lab`.
3. Add a rule at priority 200: `az network nsg rule create -g rg-nsg-lab --nsg-name nsg-lab -n allow-https --priority 200 --direction Inbound --access Allow --protocol Tcp --source-address-prefixes Internet --destination-port-ranges 443`.
4. List the rules with the defaults: `az network nsg rule list -g rg-nsg-lab --nsg-name nsg-lab --include-default -o table`, and find the three default inbound rules below yours.
5. Clean up: `az group delete -n rg-nsg-lab --yes`.

## Exam tips

- Lowest number first, first match wins, range 100 to 4096. A higher number never beats a lower one.
- Inbound: subnet then NIC. Outbound: NIC then subnet. When traffic is blocked, look for a forgotten second NSG on the subnet or NIC.
- Defaults can be overridden, not deleted. NSGs are stateful, so return traffic needs no outbound rule, and blocking the **AzureLoadBalancer** tag makes health probes fail.
- "Which rule blocks this?" points to **IP flow verify** or **effective security rules**.

## Key terms

- **NSG**: stateful allow and deny rules for a subnet or NIC.
- **Service tag**: a Microsoft-managed group of IP prefixes.
- **ASG**: a role-based group of NICs used in NSG rules.
- **Effective security rules**: the combined rules that apply to a NIC.
