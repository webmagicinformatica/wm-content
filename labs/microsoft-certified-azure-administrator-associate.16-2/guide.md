# Lab: Troubleshoot VM connectivity with Network Watcher: IP flow verify, next hop and effective rules

**Goal:** diagnose network problems the way the exam asks: build a VM whose outbound HTTPS is blocked by an NSG rule and whose internet traffic is sent to a missing appliance by a route table, then find both causes with Network Watcher's IP flow verify and next hop, and with the NIC's effective security rules and effective routes.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. A `Standard_B1s` VM and its disk cost about 2 US cents an hour; Network Watcher diagnostic checks are billed per check (about 0.1 US cent each), so the few in this lab cost under a cent. Delete the VM the same day.

**Before you start:**

- You need `rg-az104-labs` in `eastus`. Network Watcher is enabled automatically in a region when you create a virtual network there (in a resource group named `NetworkWatcherRG`).
- Watch the lessons on Azure Monitor and Network Watcher in this section.

## 1. Build the broken network

```bash
RG=rg-az104-labs
LOC=eastus
az network vnet create -g $RG -n vnet-nw -l $LOC --address-prefixes 10.60.0.0/16 --subnet-name app --subnet-prefixes 10.60.1.0/24
az network nsg create -g $RG -n nsg-app -l $LOC
az network nsg rule create -g $RG --nsg-name nsg-app -n deny-https-out --priority 200 --direction Outbound \
  --access Deny --protocol Tcp --destination-port-ranges 443 --destination-address-prefixes Internet
az network route-table create -g $RG -n rt-app -l $LOC
az network route-table route create -g $RG --route-table-name rt-app -n default-to-nva \
  --address-prefix 0.0.0.0/0 --next-hop-type VirtualAppliance --next-hop-ip-address 10.60.2.4
az network vnet subnet update -g $RG --vnet-name vnet-nw -n app --network-security-group nsg-app --route-table rt-app
az vm create -g $RG -n vm-app -l $LOC --image Ubuntu2404 --size Standard_B1s --vnet-name vnet-nw --subnet app \
  --nsg "" --public-ip-address "" --admin-username azureuser --generate-ssh-keys -o none
VMIP=$(az vm show -d -g $RG -n vm-app --query privateIps -o tsv)
echo $VMIP
```

Expected: a private address such as `10.60.1.4`. The route sends all internet traffic to `10.60.2.4`, an appliance that doesn't exist.

## 2. IP flow verify

Ask whether the NSGs allow an outbound HTTPS packet from the VM to a public address:

```bash
az network watcher test-ip-flow -g $RG --vm vm-app --direction Outbound --protocol TCP \
  --local $VMIP:60000 --remote 13.107.21.200:443
az network watcher test-ip-flow -g $RG --vm vm-app --direction Outbound --protocol TCP \
  --local $VMIP:60000 --remote 13.107.21.200:80
```

Expected: the first returns `"access": "Deny"` with `"ruleName"` ending in `deny-https-out`; the second returns `"access": "Allow"` with the default rule `AllowInternetOutBound`. IP flow verify evaluates every NSG on the NIC and subnet (and security admin rules) for one five-tuple and names the deciding rule.

## 3. Next hop

```bash
az network watcher show-next-hop -g $RG --vm vm-app --source-ip $VMIP --dest-ip 13.107.21.200
az network watcher show-next-hop -g $RG --vm vm-app --source-ip $VMIP --dest-ip 10.60.1.10
```

Expected: for the public address, `"nextHopType": "VirtualAppliance"`, `"nextHopIpAddress": "10.60.2.4"` and the `routeTableId` of `rt-app`; for an address in the same VNet, `"nextHopType": "VnetLocal"`. So even port 80, which the NSG allows, would never reach the internet: it goes to a missing appliance.

## 4. Effective rules and routes

```bash
az network nic list-effective-nsg -g $RG -n vm-appVMNic \
  --query "value[].effectiveSecurityRules[] | [?direction=='Outbound'].{name:name, access:access, ports:destinationPortRange, priority:priority}" -o table
az network nic show-effective-route-table -g $RG -n vm-appVMNic \
  --query "value[].{source:source, prefix:addressPrefix[0], nextHop:nextHopType, ip:nextHopIpAddress[0], state:state}" -o table
```

Expected: the outbound rules include `securityRules/deny-https-out` at priority 200 ahead of the `defaultSecurityRules/...`; in the routes, the **User** route `0.0.0.0/0` to `VirtualAppliance` `10.60.2.4` is **Active** and the **Default** `0.0.0.0/0` to `Internet` is **Invalid** (overridden). The same views are in the portal: the VM's **Networking** page and **Help > Effective routes** on the NIC.

## 5. Fix and verify

```bash
az network vnet subnet update -g $RG --vnet-name vnet-nw -n app --route-table null
az network nsg rule delete -g $RG --nsg-name nsg-app -n deny-https-out
az network watcher show-next-hop -g $RG --vm vm-app --source-ip $VMIP --dest-ip 13.107.21.200 --query nextHopType -o tsv
az network watcher test-ip-flow -g $RG --vm vm-app --direction Outbound --protocol TCP \
  --local $VMIP:60000 --remote 13.107.21.200:443 --query access -o tsv
```

Expected: `Internet` and `Allow`. Note that new subnets are private by default, so this VM still has no actual outbound internet path (no public IP, NAT gateway or load balancer outbound rule): next hop shows how Azure would route the packet, not whether the destination answers. In the portal, also look at **Network Watcher > Connection troubleshoot** (tests a real connection; it needs the Network Watcher agent on the VM) and **Flow logs** (records traffic to a storage account, billed per GB).

## Check your work

- IP flow verify named `deny-https-out` for port 443 before the fix and returned `Allow` after it.
- Next hop showed `VirtualAppliance` 10.60.2.4 before the fix and `Internet` after it.
- You read the effective outbound rules and the overridden default route.

## Clean up

```bash
RG=rg-az104-labs
az vm delete -g $RG -n vm-app --yes
az network nic delete -g $RG -n vm-appVMNic
az disk list -g $RG --query "[?starts_with(name,'vm-app')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
az network vnet delete -g $RG -n vnet-nw
az network nsg delete -g $RG -n nsg-app
az network route-table delete -g $RG -n rt-app
```

Keep `NetworkWatcherRG` and `rg-az104-labs`: Network Watcher itself costs nothing when idle.

## Troubleshooting

- **`Network Watcher is not enabled in region`:** run `az network watcher configure -g NetworkWatcherRG -l eastus --enabled true` and try again.
- **IP flow verify fails because the VM isn't running:** start it with `az vm start -g $RG -n vm-app`; the checks need a running VM.
- **The effective routes command fails:** the NIC must be attached to a running VM. Wait until `az vm show -d -g $RG -n vm-app --query powerState` says `VM running`.
