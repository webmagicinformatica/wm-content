# User-defined routes: route tables, next hop types and forced tunnelling

Your security team has deployed **Azure Firewall** and wants every connection from the application servers to the internet to pass through it, so it can be inspected and logged. By default, though, Azure sends that traffic straight out. To change the path, you override Azure's routing with a **route table**.

## System routes

Every subnet starts with **system routes** that Azure creates for you:

| Destination | Next hop |
|---|---|
| The VNet's own address space | Virtual network |
| Peered VNet address spaces | VNet peering |
| `0.0.0.0/0` | Internet |
| Some private and reserved ranges not used in the VNet | None (dropped) |

These routes let resources in a VNet talk to each other, to peered networks and, when outbound access exists, to the internet. You can't edit or delete system routes, but you can override them.

## Route tables and user-defined routes

A **route table** holds **user-defined routes (UDRs)**. Each route has an address prefix and a next hop. You **associate** the table with one or more subnets:

- A subnet can have **one** route table; one table can serve **many** subnets.
- The route table and the subnet must be in the **same region and subscription**.
- A route table has no effect until it is associated with a subnet.

## Next hop types

| Next hop type | Use |
|---|---|
| **Virtual appliance** | Send traffic to a private IP address, such as an NVA or Azure Firewall |
| **Virtual network gateway** | Send traffic to the VPN gateway |
| **Virtual network** | Keep traffic inside the VNet (overrides a broader route) |
| **Internet** | Send traffic to the internet |
| **None** | Drop the traffic |

## How Azure picks a route

1. **Longest prefix match** first: a route for `10.2.0.0/16` beats one for `10.0.0.0/8`.
2. If prefixes are equal: **user-defined** routes beat **BGP** routes (learned from a gateway), which beat **system** routes.

## Forced tunnelling

**Forced tunnelling** sends all internet-bound traffic (`0.0.0.0/0`) to a firewall in Azure or to on-premises, instead of straight out. If the next hop is a VM acting as an NVA, turn on **IP forwarding** on its network interface (and in its operating system), or Azure drops traffic not addressed to the VM itself. Azure Firewall handles forwarding for you.

## Gateway route propagation

When a VPN or ExpressRoute gateway learns routes from on-premises over BGP, Azure adds them to subnets. Set **propagate gateway routes** to **No** on a route table to stop those routes reaching its subnets, for example so a `0.0.0.0/0` UDR to a firewall isn't bypassed.

## Troubleshooting

- **Effective routes** on a NIC show every route that applies, and which ones are active: `az network nic show-effective-route-table`.
- **Network Watcher next hop** tells you the next hop and the route used for a specific source and destination.

## Worked example

The application servers are in `snet-app` (`10.10.2.0/24`). Azure Firewall sits in `AzureFirewallSubnet` with the private IP `10.10.0.4`. You create the route table `rt-app` with one route: `0.0.0.0/0`, next hop type **Virtual appliance**, next hop address `10.10.0.4`. You associate it with `snet-app`. In the effective routes of a server's NIC, the user route for `0.0.0.0/0` is **Active**, and the system route to the Internet is now **Invalid**. Traffic to other subnets still uses the system Virtual network route, because `10.10.0.0/16` is a longer prefix than `0.0.0.0/0`.

## Try it

The test VM bills by the hour, so finish with the clean-up step. The next hop `10.10.0.4` doesn't exist in this lab, so internet traffic from the VM will be dropped; that is expected.

1. Create a network and a route table:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az network vnet create --resource-group rg-az104-labs --name vnet-app \
     --address-prefixes 10.10.0.0/16 --subnet-name snet-app --subnet-prefixes 10.10.2.0/24
   az network route-table create --resource-group rg-az104-labs --name rt-app
   ```
2. Add the forced-tunnelling route and associate the table:
   ```bash
   az network route-table route create --resource-group rg-az104-labs --route-table-name rt-app \
     --name default-to-firewall --address-prefix 0.0.0.0/0 \
     --next-hop-type VirtualAppliance --next-hop-ip-address 10.10.0.4
   az network vnet subnet update --resource-group rg-az104-labs --vnet-name vnet-app \
     --name snet-app --route-table rt-app
   ```
3. Create a small VM in the subnet:
   ```bash
   az vm create --resource-group rg-az104-labs --name vm-app --image Ubuntu2404 \
     --size Standard_B1s --vnet-name vnet-app --subnet snet-app \
     --public-ip-address "" --admin-username azureuser --generate-ssh-keys
   ```
4. Check effective routes: `az network nic show-effective-route-table --resource-group rg-az104-labs --name vm-appVMNic -o table`.
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- One route table per subnet; the table must be in the same region and subscription.
- Longest prefix match wins; with equal prefixes, UDR beats BGP beats system.
- An NVA needs IP forwarding on its NIC.
- Next hop None drops traffic.
- Use effective routes or Network Watcher next hop to troubleshoot.

## Key terms

- **System route**: a route Azure creates for every subnet.
- **User-defined route (UDR)**: a route you add in a route table.
- **Next hop**: where Azure sends matching traffic.
- **Forced tunnelling**: sending internet traffic through a firewall or on-premises.
- **Effective routes**: the routes actually applied to a network interface.
