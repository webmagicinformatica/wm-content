# Lab: Copy data with an Azure Data Factory pipeline that uses a managed identity

**Goal:** build the simplest data integration an architect is asked about: an Azure Data Factory pipeline that copies CSV files from a landing container to a curated container, signing in to storage with the factory's managed identity instead of a key, and run it on demand and on a schedule.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and Azure Data Factory Studio. About 35 minutes. A few copy runs cost a few US cents (activity runs and data movement are billed per run and per minute); the storage account costs almost nothing. Delete the schedule trigger and the resource group at the end.

**Before you start:** sign in as Owner of the practice subscription and open Cloud Shell (Bash). Watch the lessons on data integration and analysis in this section.

## 1. Create storage, sample data and the factory

```bash
RG=rg-az305-adf
LOC=westeurope
SA=staz305adf$RANDOM
ADF=adf-az305-$RANDOM
az group create -n $RG -l $LOC
az storage account create -g $RG -n $SA -l $LOC --sku Standard_LRS --allow-blob-public-access false
ME=$(az ad signed-in-user show --query id -o tsv)
SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User --role "Storage Blob Data Contributor" --scope $SA_ID
sleep 60   # let the role assignment apply
az storage container create --account-name $SA -n landing --auth-mode login
az storage container create --account-name $SA -n curated --auth-mode login
printf 'orderId,country,total\n1,IN,40\n2,DE,15\n3,IN,99\n' > orders-2026-12.csv
az storage blob upload --account-name $SA -c landing -f orders-2026-12.csv -n sales/orders-2026-12.csv --auth-mode login
az extension add --name datafactory --upgrade
az datafactory create -g $RG -n $ADF -l $LOC
ADF_PRINCIPAL=$(az datafactory show -g $RG -n $ADF --query identity.principalId -o tsv)
az role assignment create --assignee-object-id $ADF_PRINCIPAL --assignee-principal-type ServicePrincipal \
  --role "Storage Blob Data Contributor" --scope $SA_ID
echo "Storage: $SA  Factory: $ADF"
```

The factory gets a system-assigned managed identity when it's created; the last role assignment lets it read and write blobs. Role assignments can take a few minutes to apply.

## 2. Create a linked service that uses the managed identity

1. In the portal, open the factory and select **Launch studio** (Azure Data Factory Studio).
2. Select **Manage > Linked services > + New > Azure Blob Storage > Continue**.
3. **Name:** `ls_lake`. **Authentication type:** **System-assigned managed identity**. **Account selection method:** **From Azure subscription**, then pick your subscription and the storage account.
4. Select **Test connection**: **Connection successful**. Select **Create**.

No key or connection string is stored in the factory.

## 3. Build the copy pipeline

1. Select **Author > + > Pipeline**. Name it `pl_copy_sales`.
2. From **Move and transform**, drag **Copy data** onto the canvas.
3. **Source** tab > **+ New** dataset > **Azure Blob Storage** > **DelimitedText**. Name `ds_landing`, linked service `ls_lake`, file path container `landing`, directory `sales`, leave the file name empty, **First row as header** ticked. Select **OK**. Back on the **Source** tab, set **File path type** to **Wildcard file path** with wildcard file name `*.csv`.
4. **Sink** tab > **+ New** > **Azure Blob Storage** > **DelimitedText**. Name `ds_curated`, linked service `ls_lake`, container `curated`, directory `sales`, **First row as header** ticked. Select **OK**.
5. Select **Debug**. The run in the **Output** pane shows **Succeeded**, with rows read 3 and rows written 3.
6. Select **Publish all** > **Publish**.

## 4. Check the output and add a schedule

1. In Cloud Shell:

   ```bash
   az storage blob list --account-name $SA -c curated --prefix sales/ --auth-mode login --query "[].name" -o tsv
   ```

   The CSV is in `curated/sales/`.
2. In the studio, open the pipeline > **Add trigger > New/Edit > + New**: **Type** **Schedule**, recurrence every **1 Day**, and a **Start date** 5 minutes from now (a start time in the past means the first run is tomorrow). Select **OK**, then **Publish all**. Wait until the start time, then open **Monitor > Trigger runs** to see it fire, and **Pipeline runs** for each run with its duration. To run it at once instead, use **Add trigger > Trigger now**.

For bigger designs, compare this with a **Mapping Data Flow** (transformations on Spark, billed per vCore-hour) and with Microsoft Fabric Data Factory for new analytics platforms.

## Check your work

- `ls_lake` uses the system-assigned managed identity and its test succeeded.
- `pl_copy_sales` ran successfully and `curated/sales/orders-2026-12.csv` exists.
- The schedule trigger is listed under **Manage > Triggers**.

## Clean up

1. In the studio, open **Manage > Triggers**, select the trigger, **Deactivate** (stop) it and **Publish all**, so no more runs are billed.
2. Delete everything:

   ```bash
   az group delete -n rg-az305-adf --yes
   rm -f orders-2026-12.csv
   ```

## Troubleshooting

- **Test connection fails with `AuthorizationPermissionMismatch`:** the factory's identity role hasn't applied yet. Wait a few minutes and test again.
- **Copy succeeds but writes 0 rows:** check the wildcard path and that the source directory is `sales`.
- **`az datafactory` isn't recognised:** run `az extension add --name datafactory`.
