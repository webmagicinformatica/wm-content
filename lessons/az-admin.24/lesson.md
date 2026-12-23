# Virtual Machine Scale Sets: orchestration modes, autoscale and upgrades

An online shop needs two web servers on a quiet weekday, six during a sale and maybe one at night. Creating and deleting VMs by hand each time is slow and error-prone. **Azure Virtual Machine Scale Sets** manage a group of load-balanced VMs from **one model** (image, size, configuration) and add or remove instances automatically.

## Orchestration modes

| | **Flexible** | **Uniform** |
|---|---|---|
| Default | Yes, for new scale sets | No |
| Instances | Standard VMs you can manage with normal VM APIs and commands | Identical instances managed through the scale set |
| Sizes | Can mix sizes | One size |
| Availability | Spreads instances across zones and fault domains | Zones and fault domains, set at creation |

Choose **Flexible** for new work unless you have a reason for Uniform. Zones and the fault domain spreading are chosen **when you create** the scale set. **Overprovisioning** (Uniform only) briefly creates extra instances and deletes the spares, so a deployment succeeds faster.

## Scaling

- **Manual**: set the instance count yourself (`az vmss scale --new-capacity 3`).
- **Autoscale**: Azure Monitor autoscale adds and removes instances by **rules** on metrics.

An autoscale setting has:

| Part | Example |
|---|---|
| **Minimum, maximum and default** instance count | 2, 6, 2 |
| **Scale-out rule** | If average CPU is above 70% for 10 minutes, add 1 instance |
| **Scale-in rule** | If average CPU is below 30% for 10 minutes, remove 1 instance |
| **Cool-down** | Wait after a scale action before evaluating again |
| **Scheduled profiles** | Different limits for nights, weekends or a sale |

Set the maximum with your budget and your vCPU quota in mind. Always pair a scale-out rule with a scale-in rule, or the set grows and never shrinks. **Predictive autoscale** uses the history of CPU load to scale out before a regular peak.

## Upgrades and health

When you change the scale set model (a new image or extension), the **upgrade policy** decides how existing instances get it:

| Policy | Behaviour |
|---|---|
| **Manual** | You update instances yourself |
| **Automatic** | All instances are updated, in no particular order, possibly at the same time |
| **Rolling** | Instances are updated in batches, with health checks between batches |

**Automatic OS image upgrades** roll out new versions of the platform image safely. **Automatic instance repair** replaces instances that report unhealthy, through a load balancer **health probe** or the **Application Health extension**. Rolling upgrades and instance repair both rely on these health signals, so configure one when you create the scale set.

## Worked example

The shop creates a Flexible scale set of Ubuntu web servers across zones 1, 2 and 3, starting with two instances. Autoscale has a minimum of 2, a maximum of 6, a rule to add one instance when CPU stays above 70% for 10 minutes, and a rule to remove one when it stays below 30%. During the afternoon sale CPU climbs, and the set grows to four instances; at night it shrinks back to two. A rolling upgrade policy updates the image in batches, and instance repair replaces a server that stops answering its health probe.

## Try it

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create the scale set:
   ```bash
   az vmss create --resource-group rg-az104-labs --name vmss-web \
     --image Ubuntu2404 --vm-sku Standard_B1s --instance-count 2 \
     --orchestration-mode Flexible --admin-username azureuser --generate-ssh-keys
   ```
3. Add autoscale:
   ```bash
   az monitor autoscale create --resource-group rg-az104-labs \
     --resource vmss-web --resource-type Microsoft.Compute/virtualMachineScaleSets \
     --name autoscale-web --min-count 2 --max-count 4 --count 2
   az monitor autoscale rule create --resource-group rg-az104-labs \
     --autoscale-name autoscale-web --condition "Percentage CPU > 70 avg 10m" --scale out 1
   az monitor autoscale rule create --resource-group rg-az104-labs \
     --autoscale-name autoscale-web --condition "Percentage CPU < 30 avg 10m" --scale in 1
   ```
4. List the instances: `az vmss list-instances --resource-group rg-az104-labs --name vmss-web -o table`.
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Flexible is the default orchestration mode; Uniform runs identical instances.
- Autoscale needs a minimum, a maximum and a default count, plus scale-out and scale-in rules.
- Rolling upgrades update in batches with health checks; Manual leaves updates to you.
- Instance repair needs a health probe or the Application Health extension.

## Key terms

- **Scale set model**: the image, size and configuration every new instance uses.
- **Orchestration mode**: Flexible or Uniform, how the set manages its VMs.
- **Autoscale rule**: a metric condition and a scale action.
- **Cool-down**: the wait after a scale action before rules are checked again.
- **Upgrade policy**: how model changes reach existing instances.
