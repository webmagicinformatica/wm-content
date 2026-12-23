# Lab: A scale set with an autoscale rule

**Goal:** create a Flexible orchestration scale set of two instances spread across availability zones, add an autoscale setting with scale-out and scale-in rules on CPU, and watch the idle set scale in.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. Two B1s instances, a load balancer and a public IP cost a few cents an hour together. Do the clean-up the same day.

**Before you start:**

- You need `rg-az104-labs` in a region with availability zones (East US has them). The first lab's `az vm list-skus` output shows whether `Standard_B1s` is offered in zones 1 and 2 for you; if not, pick another small size that is.

## 1. Create the scale set

```bash
az vmss create -g rg-az104-labs -n vmss-lab --image Ubuntu2404 \
  --vm-sku Standard_B1s --instance-count 2 --orchestration-mode Flexible \
  --admin-username azureuser --generate-ssh-keys --zones 1 2
```

This takes a few minutes. Besides the scale set, the command creates a virtual network, a load balancer and a public IP address for it. **Flexible** orchestration is the default for new scale sets: the instances are ordinary VMs that you can see and manage individually.

## 2. See the instances and their zones

```bash
az vmss list-instances -g rg-az104-labs -n vmss-lab \
  --query "[].{name:name, zone:zones[0], state:provisioningState}" -o table
```

You see two instances, one in zone `1` and one in zone `2`. If one zone has a problem, the other instance keeps running. In the portal, open **vmss-lab > Instances** to see the same list.

## 3. Create an autoscale setting

```bash
az monitor autoscale create -g rg-az104-labs --resource vmss-lab \
  --resource-type Microsoft.Compute/virtualMachineScaleSets \
  --name vmss-auto --min-count 1 --max-count 3 --count 2
```

The setting keeps between **1** and **3** instances, with **2** as the default when metrics are missing. On its own it doesn't scale; it needs rules.

## 4. Add scale-out and scale-in rules

```bash
az monitor autoscale rule create -g rg-az104-labs --autoscale-name vmss-auto \
  --condition "Percentage CPU > 70 avg 5m" --scale out 1
az monitor autoscale rule create -g rg-az104-labs --autoscale-name vmss-auto \
  --condition "Percentage CPU < 30 avg 5m" --scale in 1
```

Each command prints the rule as JSON with a `metricTrigger` (the metric, operator, threshold and time window) and a `scaleAction` (direction, change count and a five-minute cooldown). Always pair a scale-out rule with a scale-in rule, or the set only ever grows.

## 5. Read the rules in the portal and watch it scale in

1. Open **vmss-lab > Availability + scale > Scaling**.
2. You see **Custom autoscale** with the default profile: instance limits **1**, **3** and **2**, and your two rules.
3. Open the **Run history** tab. Your instances are idle, so average CPU is well under 30 percent. Within about 10 minutes, the scale-in rule fires and the instance count drops to **1**.
4. Check from Cloud Shell:

```bash
az vmss list-instances -g rg-az104-labs -n vmss-lab -o table
```

Only one instance is left. It won't go below 1, the minimum.

## Check your work

- **Scaling** shows the autoscale setting `vmss-auto` with both rules.
- The instance count dropped to 1 while the instances were idle.

## Clean up

Delete the autoscale setting and the scale set, then the network resources the create command made. List them first, because their names are generated:

```bash
az monitor autoscale delete -g rg-az104-labs -n vmss-auto
az vmss delete -g rg-az104-labs -n vmss-lab
az resource list -g rg-az104-labs --query "[].{name:name, type:type}" -o table
```

Delete each remaining resource from the list, in this order: the load balancer (`az network lb delete -g rg-az104-labs -n <name>`), the public IP (`az network public-ip delete ...`), the network security group (`az network nsg delete ...`), then the virtual network (`az network vnet delete ...`). Disks of deleted instances also show up here if they weren't removed; delete them with `az disk delete -g rg-az104-labs -n <name> --yes`. Keep `rg-az104-labs`.
