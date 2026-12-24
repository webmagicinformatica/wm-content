# Azure Virtual Network Manager security admin rules: network groups, rule actions and deployment

Your organisation has three hundred virtual networks, owned by forty application teams. Each team writes its own network security groups (NSGs). One Friday, a team opens RDP port 3389 to the internet "just for the weekend". NSGs can't stop that, because the team owns the NSG. You need a rule that sits above every NSG and that application teams can't override.

Think of it as a city: **security admin rules** are the building code, and **NSGs** are the house rules each owner writes. House rules can add restrictions, but they can't break the code.

## The parts of Azure Virtual Network Manager

- **Network manager** and its **management scope**: the management groups and subscriptions it can manage. When you create it, you choose the features it uses, such as **Security admin** and **Connectivity**.
- **Network groups**: sets of virtual networks to target.
  - **Static membership**: you add virtual networks by hand.
  - **Dynamic membership**: an **Azure Policy** definition adds every virtual network that matches a condition, for example a tag `env = prod` or a name pattern. New matching networks join automatically.
- **Security admin configuration**: holds **rule collections**; each rule collection targets one or more network groups and contains **security admin rules**.
- **Deployment**: nothing applies until you **deploy** (commit) the configuration to the regions you choose. Only **one security admin configuration** can be deployed per region; use several rule collections inside it instead.

## Rule actions and evaluation order

Security admin rules are evaluated **before** NSG rules. Each rule has a priority from 1 to 4,096 (lower wins), a direction, a protocol, sources, destinations and ports, and one of three actions:

| Action | What happens |
|---|---|
| **Allow** | Traffic is allowed past the admin layer, and the **NSG is still evaluated** and can still deny it |
| **Always Allow** | Traffic is delivered, and **NSG rules are skipped**, so no NSG can block it |
| **Deny** | Traffic is **dropped**, whatever the NSG says |

Security admin rules apply at the **virtual network** level and work even where no NSG exists, which helps when a team forgets to create one.

## Typical uses

- **Block high-risk ports from the internet everywhere**: Deny inbound TCP 3389 and 22 (and others such as 445 and 23) from the `Internet` service tag.
- **Always allow monitoring or management traffic**: Always Allow from a security scanner's subnet, so no team can accidentally block it.
- **Guardrails** for compliance, such as denying traffic to known bad address ranges, that application teams can't change.

Some services ignore security admin rules because of their own network requirements. Virtual networks with SQL Managed Instance or Azure Databricks are skipped by default, and subnets holding services such as Azure Firewall, Azure Bastion and VPN Gateway aren't affected. Check the current documentation for the full list.

## Connectivity and IP address management, briefly

The same network manager can also deploy **connectivity configurations**, which build **hub-and-spoke** or **mesh** topologies for you, and **IP address management (IPAM)**, which plans and tracks address pools so ranges don't overlap. They're separate features from security admin rules.

## Seeing the result

- On a VM, open **Networking**, select the network interface, then **Effective security rules**. Security admin rules appear with the NSG rules, under the network manager's name.
- **Network Watcher** tools such as NSG diagnostics show the combined evaluation of admin rules and NSG rules for a given flow.
- Deployment uses eventual consistency: rules reach resources after a short delay, and new VMs in a covered network receive them automatically.

## Roles and cost

- To create and deploy configurations, you need **Network Contributor** (or a custom role with the network manager permissions) on the scope. Dynamic network groups also create Azure Policy assignments, so you need rights to assign policy.
- New network managers are billed **per managed virtual network** per hour; older instances may still use subscription-based billing until it retires. Check the current pricing page.

## Worked example

Contoso creates `vnm-contoso` scoped to its **Corp** management group, with the **Security admin** feature.

1. Network group `ng-all-spokes` uses dynamic membership: every virtual network tagged `managed = true`.
2. Configuration `sac-baseline` has a rule collection `rc-internet-guardrails` that targets the group:
   - `deny-rdp-ssh`: priority 100, inbound, TCP, source `Internet`, destination ports 3389 and 22, action **Deny**.
   - `allow-scanner`: priority 90, inbound, source `10.200.1.0/24`, action **Always Allow**.
3. It deploys the configuration to West Europe and North Europe.

```bash
az network manager post-commit -g rg-net --network-manager-name vnm-contoso \
  --commit-type SecurityAdmin --target-locations westeurope northeurope \
  --configuration-ids /subscriptions/<sub-id>/resourceGroups/rg-net/providers/Microsoft.Network/networkManagers/vnm-contoso/securityAdminConfigurations/sac-baseline
```

The next Friday, a team adds an NSG rule allowing 3389 from anywhere. The rule saves, but the traffic never arrives: the Deny admin rule drops it first.

## Try it

1. Create a network manager scoped to one test subscription with the **Security admin** feature.
2. Create a network group with one test virtual network as a static member.
3. Create a security admin configuration with a rule collection holding one **Deny** rule for inbound TCP 3389 from `Internet`.
4. Deploy it to the virtual network's region, then check **Effective security rules** on a VM's network interface.
5. Clean up: remove the deployment (deploy an empty set of configurations to that region), then delete the configuration, network group, network manager and test resources.

## Exam tips

- **Allow** lets the NSG decide; **Always Allow** skips the NSG; **Deny** drops traffic regardless of the NSG.
- Security admin rules are evaluated **before** NSG rules and apply at virtual network level.
- Nothing takes effect until the configuration is **deployed** to a region; one security admin configuration per region.
- **Dynamic** network group membership is driven by Azure Policy.

## Key terms

- **Management scope**: the management groups and subscriptions a network manager governs.
- **Network group**: a set of virtual networks that configurations target.
- **Rule collection**: a set of security admin rules tied to network groups.
- **Deployment (commit)**: applying a configuration to chosen regions.
