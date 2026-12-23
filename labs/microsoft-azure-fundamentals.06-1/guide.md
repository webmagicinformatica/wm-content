# Lab: Build two virtual networks and peer them with Azure Cloud Shell

## Goal

Use the Azure CLI in Cloud Shell to build a small hub-and-spoke layout: two virtual networks with address spaces that don't overlap, connected by peering in both directions. Then confirm the result in the portal.

## Where and cost

- **Where:** your own Azure subscription, in Azure Cloud Shell (Bash) in the Azure portal.
- **Time:** about 20 minutes.
- **Cost:** nothing. Virtual networks and peerings with no traffic cost nothing. Data that flows over a peering is charged, but this lab sends none.

## Before you start

You need `rg-az900-labs` from the lab that prepared your Azure account. The commands create both networks in the resource group's region, so you don't need to type a region.

## Open Cloud Shell

1. In the Azure portal, select the **Cloud Shell** icon (`>_`) in the top bar.
2. If asked, choose **Bash**. On the first run, Cloud Shell asks about storage: choose **No storage account required** (an ephemeral session) and your subscription, then select **Apply**. Files you create are lost when the session ends, which is fine here.
3. Confirm which subscription the commands will use:

```bash
az account show --output table
```

You see your subscription's name, its ID and **IsDefault** `True`. If it is the wrong one, run `az account set --subscription "<subscription-name-or-id>"`.

## Create the two virtual networks

4. Create the hub network with one subnet:

```bash
az network vnet create \
  --resource-group rg-az900-labs \
  --name vnet-hub \
  --address-prefixes 10.10.0.0/16 \
  --subnet-name default \
  --subnet-prefixes 10.10.1.0/24
```

5. Create the spoke network:

```bash
az network vnet create \
  --resource-group rg-az900-labs \
  --name vnet-spoke \
  --address-prefixes 10.20.0.0/16 \
  --subnet-name default \
  --subnet-prefixes 10.20.1.0/24
```

Each command prints a JSON block with `"provisioningState": "Succeeded"`. The address spaces `10.10.0.0/16` and `10.20.0.0/16` don't overlap, which peering requires.

6. Check both networks:

```bash
az network vnet list --resource-group rg-az900-labs --output table
```

You see `vnet-hub` and `vnet-spoke`, each in your resource group's region.

## Peer the networks in both directions

A peering is one-way, so you create one on each network.

7. From hub to spoke:

```bash
az network vnet peering create \
  --resource-group rg-az900-labs \
  --name hub-to-spoke \
  --vnet-name vnet-hub \
  --remote-vnet vnet-spoke \
  --allow-vnet-access
```

In the output, `"peeringState"` is `"Initiated"`: the other side doesn't exist yet.

8. From spoke to hub:

```bash
az network vnet peering create \
  --resource-group rg-az900-labs \
  --name spoke-to-hub \
  --vnet-name vnet-spoke \
  --remote-vnet vnet-hub \
  --allow-vnet-access
```

This time `"peeringState"` is `"Connected"`.

## Check the peerings

9. List the hub's peerings:

```bash
az network vnet peering list --resource-group rg-az900-labs --vnet-name vnet-hub --output table
```

The row for `hub-to-spoke` shows **PeeringState** `Connected`. Run the same command with `--vnet-name vnet-spoke` to see `spoke-to-hub` as `Connected` too.

10. For a short view of just the names and states on both sides:

```bash
for v in vnet-hub vnet-spoke; do
  az network vnet peering list --resource-group rg-az900-labs --vnet-name "$v" \
    --query "[].{vnet:'$v', peering:name, state:peeringState}" --output table
done
```

11. In the portal, open **Virtual networks > vnet-hub > Settings > Peerings**. You see `hub-to-spoke` with **Peering status** **Connected** and the remote network `vnet-spoke`. Open `vnet-spoke > Peerings` to see `spoke-to-hub`.

Peering is not transitive: if you later peered a third network to `vnet-spoke`, it could not reach `vnet-hub` through it without extra routing.

## Check your work

- Both peerings show `peeringState` `Connected`.
- The **Peerings** page of each virtual network in the portal lists its peering.

## Clean up

Virtual networks and peerings with no traffic cost nothing, so you can keep them. To remove them, delete the peerings and then both networks:

```bash
az network vnet peering delete --resource-group rg-az900-labs --vnet-name vnet-hub --name hub-to-spoke
az network vnet peering delete --resource-group rg-az900-labs --vnet-name vnet-spoke --name spoke-to-hub
az network vnet delete --resource-group rg-az900-labs --name vnet-hub
az network vnet delete --resource-group rg-az900-labs --name vnet-spoke
```

Then `az network vnet list --resource-group rg-az900-labs --output table` prints nothing. Keep `rg-az900-labs` for the next labs.
