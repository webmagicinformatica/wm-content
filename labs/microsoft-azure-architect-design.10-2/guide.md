# Lab: Read from the secondary region of geo-redundant storage and check the replication lag

**Goal:** see how storage redundancy supports disaster recovery: create a read-access geo-redundant (RA-GRS) storage account, read a blob from the secondary region's endpoint, check the **Last Sync Time** that tells you your recovery point, and compare the redundancy options.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. A few kilobytes in an RA-GRS account cost a fraction of a cent. Delete it at the end.

**Before you start:** sign in as Owner of the practice subscription (or Contributor plus Role Based Access Control Administrator, to assign yourself a data role) and open Cloud Shell (Bash). Watch the lessons on business continuity and data redundancy in this section.

## 1. Create an RA-GRS account and upload a blob

```bash
RG=rg-az305-geo
LOC=westeurope
SA=staz305geo$RANDOM
az group create -n $RG -l $LOC
az storage account create -g $RG -n $SA -l $LOC --sku Standard_RAGRS --kind StorageV2 \
  --allow-blob-public-access false
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "Storage Blob Data Contributor" --scope $(az storage account show -g $RG -n $SA --query id -o tsv)
az storage account show -g $RG -n $SA \
  --query "{primary:primaryLocation, secondary:secondaryLocation, blobPrimary:primaryEndpoints.blob, blobSecondary:secondaryEndpoints.blob}" -o json
```

Expected: the primary is `westeurope`, the secondary is its region pair `northeurope`, and the secondary blob endpoint ends in `-secondary.blob.core.windows.net`.

Wait a minute for the role, then upload:

```bash
az storage container create --account-name $SA -n dr --auth-mode login
echo "written at $(date -u +%H:%M:%S)" > status.txt
az storage blob upload --account-name $SA -c dr -f status.txt -n status.txt --auth-mode login --overwrite
```

## 2. Read from the secondary

The secondary endpoint is read-only and accepts the same Entra ID token. Read the blob through it with the REST API:

```bash
TOKEN=$(az account get-access-token --resource https://storage.azure.com/ --query accessToken -o tsv)
curl -s -H "Authorization: Bearer $TOKEN" -H "x-ms-version: 2023-11-03" \
  "https://$SA-secondary.blob.core.windows.net/dr/status.txt"
```

Expected: the line you wrote. Replication is asynchronous, so if you get `BlobNotFound` or `ContainerNotFound`, the data hasn't reached the secondary yet: wait a few minutes and try again.

## 3. Check the Last Sync Time

```bash
az storage account show -g $RG -n $SA --expand geoReplicationStats \
  --query "geoReplicationStats.{status:status, lastSyncTime:lastSyncTime, canFailover:canFailover}" -o json
```

Expected: `status` `Live`, a `lastSyncTime` a few minutes ago at most, and `canFailover` `true`. Writes after the Last Sync Time aren't guaranteed to be in the secondary yet: this is your recovery point objective (RPO). Microsoft doesn't give an SLA for it; it's typically under 15 minutes.

In the portal, open the account > **Data management > Redundancy** to see the two regions on a map and the **Last sync time**. The **Prepare for failover** button starts a customer-managed failover: the secondary becomes the primary and the account becomes LRS until you set geo-redundancy again. Don't run it in this lab.

## 4. Compare the options

Use this table in your designs. Fill in the last column for a workload you know.

| Option | Copies | Survives | Read from secondary |
|---|---|---|---|
| LRS | 3 in one datacenter | Disk and rack failures | No |
| ZRS | 3 across zones in one region | A zone outage | No |
| GRS / RA-GRS | LRS + 3 in the paired region | A region outage | RA-GRS only |
| GZRS / RA-GZRS | ZRS + 3 in the paired region | A zone and a region outage | RA-GZRS only |

Change the account back to LRS to see how quickly redundancy can be lowered:

```bash
az storage account update -g $RG -n $SA --sku Standard_LRS
az storage account show -g $RG -n $SA --query sku.name -o tsv
```

Moving from geo-redundant to LRS is instant; moving to ZRS or GZRS is a conversion that Azure performs in the background.

## Check your work

- The blob reads back from the `-secondary` endpoint.
- You recorded the Last Sync Time and can explain what it means for RPO.
- You can say when you'd choose ZRS, GZRS or RA-GZRS for a workload.

## Clean up

```bash
az group delete -n rg-az305-geo --yes
rm -f status.txt
```

## Troubleshooting

- **`AuthorizationPermissionMismatch`:** the Storage Blob Data Contributor role hasn't applied yet; wait a minute and try again.
- **`geoReplicationStats` is `null`:** add `--expand geoReplicationStats`, and check the SKU is still geo-redundant (there are no stats for LRS or ZRS accounts).
- **`status` is `Bootstrap` and `lastSyncTime` is `null`:** the account is new and the first copy to the secondary is still running. Wait a few minutes and run the command again.
- **The secondary returns `AuthenticationFailed`:** the token is for the wrong resource. Use `--resource https://storage.azure.com/`.
