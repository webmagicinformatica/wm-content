# Lab: Segment a VNet with NSGs and ASGs, add a private endpoint and check effective rules

**Goal:** build a small segmented network: a web subnet protected by an NSG that uses application security groups, a storage account reached only through a private endpoint, and Network Watcher checks that prove what is allowed.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 35 minutes. The Standard_B1s VM costs about a cent an hour (check the current pricing page). A private endpoint and a private DNS zone bill by the hour too, in small amounts. Delete everything the same day.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.Network` is registered. Network Watcher is enabled automatically in a region when you create a virtual network there.

## Build the network

1. Open Cloud Shell in Bash and create the VNet and its two subnets:

   ```bash
   RG=rg-sc500-labs
   az network vnet create -g $RG -n vnet-sc500 -l eastus \
     --address-prefixes 10.50.0.0/16 --subnet-name snet-web --subnet-prefixes 10.50.1.0/24
   az network vnet subnet create -g $RG --vnet-name vnet-sc500 -n snet-pe --address-prefixes 10.50.2.0/24
   ```

## Create ASGs and the NSG

2. Create the application security groups and the NSG, then attach the NSG to the web subnet:

   ```bash
   az network asg create -g $RG -n asg-web -l eastus
   az network asg create -g $RG -n asg-admin -l eastus
   az network nsg create -g $RG -n nsg-web -l eastus
   az network vnet subnet update -g $RG --vnet-name vnet-sc500 -n snet-web --network-security-group nsg-web
   ```

3. Add the rules. Lower priority numbers are processed first:

   ```bash
   az network nsg rule create -g $RG --nsg-name nsg-web -n allow-https-to-web --priority 100 \
     --direction Inbound --access Allow --protocol Tcp \
     --source-address-prefixes Internet --destination-asgs asg-web --destination-port-ranges 443
   az network nsg rule create -g $RG --nsg-name nsg-web -n deny-mgmt-from-internet --priority 200 \
     --direction Inbound --access Deny --protocol Tcp \
     --source-address-prefixes Internet --destination-address-prefixes '*' --destination-port-ranges 22 3389
   ```

   `asg-admin` is not used in a rule here; in a real design it would group jump hosts allowed to reach the web tier on management ports.

## Add a VM to the web tier

4. Create a small Linux VM with no public IP and no NIC-level NSG, and put its NIC in `asg-web`:

   ```bash
   az vm create -g $RG -n vm-sc500-web --image Ubuntu2404 --size Standard_B1s \
     --vnet-name vnet-sc500 --subnet snet-web --public-ip-address "" --nsg "" \
     --asgs asg-web --admin-username azureuser --generate-ssh-keys
   ```

   The output shows a `privateIpAddress` such as `10.50.1.4` and an empty `publicIpAddress`. Note the private address.

## Add a private endpoint for storage

5. Create a storage account with public access off, then a private endpoint for its blob service:

   ```bash
   SA=stsc500pe$RANDOM
   az storage account create -g $RG -n $SA -l eastus --sku Standard_LRS --public-network-access Disabled
   SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
   az network private-endpoint create -g $RG -n pe-sc500-blob -l eastus \
     --vnet-name vnet-sc500 --subnet snet-pe \
     --private-connection-resource-id $SA_ID --group-id blob --connection-name pec-sc500-blob
   ```

6. Create the private DNS zone, link it to the VNet, and let the endpoint register its record:

   ```bash
   az network private-dns zone create -g $RG -n privatelink.blob.core.windows.net
   az network private-dns link vnet create -g $RG -z privatelink.blob.core.windows.net \
     -n link-vnet-sc500 -v vnet-sc500 -e false
   az network private-endpoint dns-zone-group create -g $RG --endpoint-name pe-sc500-blob \
     -n default --private-dns-zone privatelink.blob.core.windows.net --zone-name blob
   ```

## Test with IP flow verify

7. In the portal, open **Network Watcher > Network diagnostic tools > IP flow verify**.
8. Select your subscription, resource group, VM `vm-sc500-web` and its network interface. Fill in: **Protocol:** TCP, **Direction:** Inbound, **Local IP address:** the VM's private IP, **Local port:** `443`, **Remote IP address:** `13.107.21.200` (a public internet address), **Remote port:** `60000`. Select **Verify IP flow**.
9. The result is **Access allowed** by `allow-https-to-web`. Change **Local port** to `3389` and verify again: **Access denied** by `deny-mgmt-from-internet`.

The same test from the CLI:

```bash
az network watcher test-ip-flow -g $RG --vm vm-sc500-web --direction Inbound --protocol TCP \
  --local <VM private IP>:3389 --remote 13.107.21.200:60000
```

## Read the effective rules

10. Open **Virtual machines > vm-sc500-web > Networking > Network settings**, select the network interface, then **Help > Effective security rules**. You see your two rules from `nsg-web` and the default rules such as `AllowVnetInBound` (65000) and `DenyAllInBound` (65500).

## Check DNS from inside the VM

11. Run `nslookup` inside the VM without signing in to it:

    ```bash
    az vm run-command invoke -g $RG -n vm-sc500-web --command-id RunShellScript \
      --scripts "nslookup $SA.blob.core.windows.net"
    ```

    The message shows the name resolving through `$SA.privatelink.blob.core.windows.net` to an address in `10.50.2.0/24`. From Cloud Shell, outside the VNet, the same name resolves to a public address, which the account refuses because public access is disabled.

## Check your work

- IP flow verify allows TCP 443 (naming `allow-https-to-web`) and denies TCP 3389 (naming `deny-mgmt-from-internet`).
- Effective security rules list your rules and the default rules.
- From the VM, the blob name resolves to the private endpoint's `10.50.2.x` address.

## Clean up

Delete everything the same day. Deleting a VM leaves its OS disk and network interface behind, so the commands remove those too:

```bash
az vm delete -g $RG -n vm-sc500-web --yes
az disk list -g $RG --query "[?starts_with(name,'vm-sc500-web')].id" -o tsv | xargs -r az disk delete --yes --ids
az network nic delete -g $RG -n vm-sc500-webVMNic
az network private-endpoint delete -g $RG -n pe-sc500-blob
az network private-dns link vnet delete -g $RG -z privatelink.blob.core.windows.net -n link-vnet-sc500 --yes
az network private-dns zone delete -g $RG -n privatelink.blob.core.windows.net --yes
az storage account delete -g $RG -n $SA --yes
az network vnet delete -g $RG -n vnet-sc500
az network nsg delete -g $RG -n nsg-web
az network asg delete -g $RG -n asg-web
az network asg delete -g $RG -n asg-admin
```

If a command reports that a resource is still in use, run the remaining commands and repeat it at the end.
