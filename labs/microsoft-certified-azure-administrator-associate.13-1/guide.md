# Lab: Two peered virtual networks and a route table

**Goal:** build a small hub and spoke: two virtual networks with non-overlapping address spaces, peered in both directions, plus a route table that would send the spoke's internet traffic through a firewall in the hub. Then see Azure refuse a peering with overlapping addresses.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. Virtual networks, route tables and peerings with no traffic cost nothing.

**Before you start:**

- You need `rg-az104-labs` in East US (or your usual region).
- Plan the addresses first. They must not overlap, or peering is refused:

| Network | Address space | Subnet |
|---|---|---|
| `vnet-hub` | 10.10.0.0/16 | `snet-shared` 10.10.1.0/24 |
| `vnet-spoke` | 10.20.0.0/16 | `snet-app` 10.20.1.0/24 |

## 1. Create the two virtual networks

```bash
az network vnet create -g rg-az104-labs -n vnet-hub -l eastus \
  --address-prefixes 10.10.0.0/16 \
  --subnet-name snet-shared --subnet-prefixes 10.10.1.0/24
az network vnet create -g rg-az104-labs -n vnet-spoke -l eastus \
  --address-prefixes 10.20.0.0/16 \
  --subnet-name snet-app --subnet-prefixes 10.20.1.0/24
```

Each command prints the network as JSON with `"provisioningState": "Succeeded"`. In the portal, open **vnet-spoke > Settings > Subnets > snet-app**: subnets in new networks are **private** by default, meaning VMs there get no default outbound internet access; you add a NAT gateway or a firewall route for that.

## 2. Peer them in both directions

A peering is one-way, so create one from each side:

```bash
az network vnet peering create -g rg-az104-labs -n hub-to-spoke \
  --vnet-name vnet-hub --remote-vnet vnet-spoke --allow-vnet-access
az network vnet peering create -g rg-az104-labs -n spoke-to-hub \
  --vnet-name vnet-spoke --remote-vnet vnet-hub --allow-vnet-access
```

## 3. Check both peerings

```bash
az network vnet peering list -g rg-az104-labs --vnet-name vnet-hub -o table
az network vnet peering list -g rg-az104-labs --vnet-name vnet-spoke -o table
```

Both show **PeeringState** `Connected`. After only the first command, the hub side would have shown `Initiated` until the second side was created. In the portal, **vnet-hub > Settings > Peerings** shows the same, with the remote address space.

## 4. Create a route table for the spoke

Imagine a firewall in the hub at 10.10.1.4. This route sends all internet-bound traffic from `snet-app` to it:

```bash
az network route-table create -g rg-az104-labs -n rt-app -l eastus
az network route-table route create -g rg-az104-labs --route-table-name rt-app \
  -n default-to-fw --address-prefix 0.0.0.0/0 \
  --next-hop-type VirtualAppliance --next-hop-ip-address 10.10.1.4
az network vnet subnet update -g rg-az104-labs --vnet-name vnet-spoke \
  -n snet-app --route-table rt-app
```

The last command's output shows a `routeTable` ID on the subnet. A route to a virtual appliance in a peered network is the usual hub-and-spoke pattern; the firewall would then need **IP forwarding** turned on, and the peerings would need **allow forwarded traffic** for traffic it passes on.

## 5. Try an overlapping peering

```bash
az network vnet create -g rg-az104-labs -n vnet-overlap -l eastus \
  --address-prefixes 10.20.0.0/16 \
  --subnet-name snet-x --subnet-prefixes 10.20.1.0/24
az network vnet peering create -g rg-az104-labs -n spoke-to-overlap \
  --vnet-name vnet-spoke --remote-vnet vnet-overlap --allow-vnet-access
```

The network is created, but the peering fails with an error saying the address spaces overlap. Peered networks must have unique address ranges, which is why you plan addresses before you build.

## 6. Read the route on the subnet

1. In the portal, open **vnet-spoke > Settings > Subnets > snet-app** and see **Route table: rt-app**.
2. Open **rt-app > Settings > Routes** and read the route `default-to-fw`: prefix `0.0.0.0/0`, next hop **Virtual appliance** `10.10.1.4`.
3. Think it through: a VM in `snet-app` would send internet traffic to 10.10.1.4. With no firewall there, that traffic is dropped. Traffic to the hub (10.10.0.0/16) still goes straight over the peering, because the more specific peering route wins.

## Check your work

- Both peerings show `Connected`.
- `rt-app` is associated with `snet-app`.
- The overlapping peering was refused.

## Clean up

```bash
az network vnet subnet update -g rg-az104-labs --vnet-name vnet-spoke \
  -n snet-app --route-table null
az network route-table delete -g rg-az104-labs -n rt-app
az network vnet delete -g rg-az104-labs -n vnet-overlap
az network vnet delete -g rg-az104-labs -n vnet-spoke
az network vnet delete -g rg-az104-labs -n vnet-hub
```

Deleting a network also deletes its peerings; the peering on the other side shows **Disconnected** until that network is deleted too. Keep `rg-az104-labs`.
