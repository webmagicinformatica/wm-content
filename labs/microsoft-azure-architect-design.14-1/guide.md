# Lab: Build a hub-and-spoke network with a private endpoint and private DNS

**Goal:** peer a hub and a spoke network, reach a storage account only through a private endpoint with private DNS, sign in to a VM with no public IP through Azure Bastion, and give the VM explicit outbound access through a NAT Gateway.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes of work plus a few minutes of waiting. The VM, NAT Gateway and private endpoint bill by the hour, so delete everything the same day; the lab costs about one US dollar.

**Before you start:** sign in to the Azure portal as Owner or Contributor of the practice subscription and open **Cloud Shell** (Bash). Use one region throughout, for example `westeurope`, and pick a region where Bastion Developer is available.

## 1. Create and peer the hub and spoke

```bash
RG=rg-az305-net
LOC=westeurope
az group create -n $RG -l $LOC
az network vnet create -g $RG -n vnet-hub --address-prefixes 10.0.0.0/16
az network vnet create -g $RG -n vnet-spoke --address-prefixes 10.1.0.0/16
az network vnet subnet create -g $RG --vnet-name vnet-spoke -n workload \
  --address-prefixes 10.1.1.0/24 --default-outbound-access false
az network vnet peering create -g $RG -n hub-to-spoke --vnet-name vnet-hub --remote-vnet vnet-spoke --allow-vnet-access
az network vnet peering create -g $RG -n spoke-to-hub --vnet-name vnet-spoke --remote-vnet vnet-hub --allow-vnet-access
```

The `workload` subnet is a **private subnet**: it has no default outbound internet access, which is the default for new VNets. In the portal, **vnet-hub** > **Settings** > **Peerings** shows the peering as **Connected**.

## 2. Add the storage account, private endpoint and private DNS

```bash
SA=staz305net$RANDOM
az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS --public-network-access Disabled
SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
az network private-endpoint create -g $RG -n pe-blob --vnet-name vnet-spoke --subnet workload \
  --private-connection-resource-id $SA_ID --group-id blob --connection-name blob-conn
az network private-dns zone create -g $RG -n privatelink.blob.core.windows.net
az network private-dns link vnet create -g $RG -z privatelink.blob.core.windows.net -n link-hub -v vnet-hub -e false
az network private-dns link vnet create -g $RG -z privatelink.blob.core.windows.net -n link-spoke -v vnet-spoke -e false
az network private-endpoint dns-zone-group create -g $RG --endpoint-name pe-blob -n default \
  --private-dns-zone privatelink.blob.core.windows.net --zone-name blob
echo $SA
```

The DNS zone group adds an **A** record for the account to the zone. Open the zone **privatelink.blob.core.windows.net** > **Recordsets** to see it pointing to a `10.1.1.x` address.

## 3. Create the VM and connect with Bastion

```bash
read -s -p "VM password: " PW; echo
az vm create -g $RG -n vm-spoke --image Ubuntu2404 --size Standard_B1s \
  --vnet-name vnet-spoke --subnet workload --public-ip-address "" --nsg "" \
  --admin-username azureuser --authentication-type password --admin-password "$PW"
```

1. In the portal, open **vm-spoke** and select **Connect** > **Connect via Bastion**.
2. If asked, choose to deploy **Bastion Developer** (free, no extra subnet). Enter `azureuser` and your password and select **Connect**. A terminal opens in a browser tab.

If Bastion Developer isn't offered in your region, turn on boot diagnostics with `az vm boot-diagnostics enable -g $RG -n vm-spoke`, then use **Help** > **Serial console** on the VM instead.

## 4. Compare DNS answers inside and outside the network

1. In the VM terminal, run (replace the name with your `$SA` value):

   ```bash
   nslookup staz305netNNNN.blob.core.windows.net
   ```

   The answer is a CNAME to `staz305netNNNN.privatelink.blob.core.windows.net` and an address in `10.1.1.0/24`: the private endpoint.

2. In Cloud Shell, run the same lookup. The name chain still includes `privatelink`, but it ends in a **public** address, because Cloud Shell can't see your private DNS zone.
3. Still in Cloud Shell, try the data plane from outside the network:

   ```bash
   az storage container list --account-name $SA --auth-mode key -o table
   ```

   The request is refused with an **AuthorizationFailure** error: public network access is disabled.

## 5. Add a NAT Gateway for outbound access

1. In the VM terminal, run `curl -m 10 ifconfig.me`. It times out: the private subnet has no outbound path.
2. In Cloud Shell, add a NAT Gateway with a static public IP:

   ```bash
   az network public-ip create -g $RG -n pip-nat --sku Standard
   az network nat gateway create -g $RG -n nat-spoke --public-ip-addresses pip-nat --idle-timeout 4
   az network vnet subnet update -g $RG --vnet-name vnet-spoke -n workload --nat-gateway nat-spoke
   az network public-ip show -g $RG -n pip-nat --query ipAddress -o tsv
   ```

3. Back in the VM, run `curl -m 10 ifconfig.me` again. It prints the same address as `pip-nat`. That's the one static address a partner would allow-list.

## Check your work

- From the VM, the blob host name resolved to the private endpoint's `10.1.1.x` address.
- From Cloud Shell, the storage account refused access because public network access is disabled.
- The VM's outbound IP matched the NAT Gateway's static public IP.

## Clean up

Nothing from this lab is needed later. The VM, NAT Gateway and private endpoint bill by the hour, so delete everything now:

```bash
az group delete -n $RG --yes
```

This removes the VNets and peerings, the VM, the private endpoint, the DNS zone, the NAT Gateway and its IP, and the Bastion Developer host. The lab costs about one US dollar.
