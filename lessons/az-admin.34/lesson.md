# Virtual network peering: regional, global, gateway transit and non-transitive routing

Your company has a shared-services network with a VPN gateway to the office, and three application teams each have their own network. The teams need to reach the shared services and the office, and two of them need to reach each other. **Virtual network peering** is the usual way to connect **Azure Virtual Network** instances, but it has one rule that surprises many people: it isn't transitive.

## What peering is

**Peering** connects two virtual networks so that resources in them talk using private IP addresses, as if they were one network. Traffic travels over the **Microsoft backbone**, not the public internet, with low latency, and no gateway is needed.

- **Regional peering**: both networks in the same region.
- **Global peering**: networks in different regions.
- Peering works across **subscriptions** and across **Microsoft Entra tenants**, given the right permissions on both sides.

## Rules

- The **address spaces must not overlap**.
- A peering link is created on **both sides**: one from network A to B, and one from B to A. After the first side, its status is **Initiated**; when both exist, both show **Connected**.
- If you change the address space of a peered network, **sync** the peering so the other side learns the new range.

## Settings

| Setting | What it does |
|---|---|
| **Allow traffic to the remote virtual network** | Normal traffic between the two networks (on by default) |
| **Allow forwarded traffic** | Accept traffic that didn't start in the remote network, such as traffic forwarded by an appliance there |
| **Allow gateway transit** | Set on the hub: lets the peer use this network's VPN or ExpressRoute gateway |
| **Use remote gateways** | Set on the spoke: send on-premises traffic through the hub's gateway |

With gateway transit, the spokes share the hub's VPN gateway instead of each needing their own.

## Peering is not transitive

In a **hub-and-spoke** design, each spoke peers with the hub. Spoke A can reach the hub, and the hub can reach spoke C, but **spoke A can't reach spoke C through the hub**. Peering only connects the two networks in the link.

To connect spokes you can:

- put a **network virtual appliance (NVA)** or **Azure Firewall** in the hub, and add **user-defined routes (UDRs)** in the spokes that send spoke-to-spoke traffic to it;
- peer the spokes directly with each other;
- use **Azure Virtual Network Manager** connectivity configurations, which can create and manage hub-and-spoke or mesh topologies for you.

## Cost and alternatives

Peering is charged for **inbound and outbound data transfer per GB**, on both sides, and **global peering costs more** than regional peering. Check the current pricing page.

When traffic between networks must be **encrypted** over a gateway, use a **VNet-to-VNet VPN** connection instead of peering.

## Worked example

The hub `vnet-hub` (`10.0.0.0/16`) has a VPN gateway and an NVA at `10.0.1.4`. Spokes `vnet-spoke1` (`10.1.0.0/16`) and `vnet-spoke2` (`10.2.0.0/16`) each peer with the hub. On the hub side you allow gateway transit; on the spoke side you use remote gateways, so both spokes reach the office. A VM in spoke 1 still can't reach spoke 2. So you:

1. turn on **IP forwarding** on the NVA's network interface;
2. add a route in a route table associated with spoke 1's subnet, for `10.2.0.0/16` with next hop **virtual appliance** `10.0.1.4`, and the matching route in spoke 2 for `10.1.0.0/16`;
3. allow forwarded traffic on the spokes' peerings, so they accept traffic the NVA forwards from the hub.

```bash
az network nic update --resource-group rg-az104-labs --name nic-nva --ip-forwarding true
az network route-table route create --resource-group rg-az104-labs \
  --route-table-name rt-spoke1 --name to-spoke2 --address-prefix 10.2.0.0/16 \
  --next-hop-type VirtualAppliance --next-hop-ip-address 10.0.1.4
az network route-table route create --resource-group rg-az104-labs \
  --route-table-name rt-spoke2 --name to-spoke1 --address-prefix 10.1.0.0/16 \
  --next-hop-type VirtualAppliance --next-hop-ip-address 10.0.1.4
az network vnet peering update --resource-group rg-az104-labs \
  --vnet-name vnet-spoke1 --name spoke1-to-hub --set allowForwardedTraffic=true
az network vnet peering update --resource-group rg-az104-labs \
  --vnet-name vnet-spoke2 --name spoke2-to-hub --set allowForwardedTraffic=true
```

Spoke 1 and spoke 2 now reach each other through the NVA, in both directions.

## Try it

Peering has no hourly charge, but data that crosses it is billed per GB.

1. Create two networks:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az network vnet create --resource-group rg-az104-labs --name vnet-hub --address-prefixes 10.0.0.0/16
   az network vnet create --resource-group rg-az104-labs --name vnet-spoke1 --address-prefixes 10.1.0.0/16
   ```
2. Create the peering on the hub side and check its state (Initiated):
   ```bash
   az network vnet peering create --resource-group rg-az104-labs --name hub-to-spoke1 \
     --vnet-name vnet-hub --remote-vnet vnet-spoke1 --allow-vnet-access --allow-forwarded-traffic
   az network vnet peering list --resource-group rg-az104-labs --vnet-name vnet-hub -o table
   ```
3. Create the other side, then list again (Connected):
   ```bash
   az network vnet peering create --resource-group rg-az104-labs --name spoke1-to-hub \
     --vnet-name vnet-spoke1 --remote-vnet vnet-hub --allow-vnet-access --allow-forwarded-traffic
   ```
4. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Address spaces of peered networks must not overlap.
- Peering must be created on both sides; Initiated means only one side exists.
- Peering is not transitive; use an NVA or Azure Firewall with UDRs, or Azure Virtual Network Manager.
- Allow gateway transit on the hub; use remote gateways on the spoke.
- Peering works across regions, subscriptions and tenants.

## Key terms

- **Global peering**: peering between networks in different regions.
- **Gateway transit**: sharing a hub's VPN or ExpressRoute gateway with peered spokes.
- **Forwarded traffic**: traffic that didn't originate in the peered network.
- **NVA**: a network virtual appliance, a VM that routes or filters traffic.
- **Hub and spoke**: a design where spokes connect through a central hub.
