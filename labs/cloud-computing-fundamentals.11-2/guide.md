# Lab: Deploy, change and remove a storage account with infrastructure as code (Bicep) in Azure Cloud Shell

## Goal

Describe a piece of infrastructure in a file instead of clicking it together: write a short Bicep file for an Azure storage account, deploy it, preview a change with what-if, apply it, see the deployment undo a manual change, and remove everything by deleting the resource group.

## Where and cost

- **Where:** your own Azure account (the free account works), in Azure Cloud Shell (Bash) in your browser.
- **Time:** about 25 minutes.
- **Cost:** nothing in practice. An empty storage account costs nothing for storage, and the clean-up deletes it.

## Before you start

Sign in to the Azure portal. Open **Cloud Shell** (the terminal icon in the top bar), choose **Bash**, and wait for the prompt, as in the lab "Explore regions and run your first commands in a cloud shell". Watch the lesson "Infrastructure as code on three clouds" first.

## 1. A resource group

1. Create a resource group in a region near you (use a region code from the earlier lab, such as `centralindia`):

```bash
az group create --name rg-iac-lab --location centralindia
```

It prints JSON with `"provisioningState": "Succeeded"`.

## 2. Write the Bicep file

2. Create `main.bicep`:

```bash
cat > main.bicep <<'EOF2'
param location string = resourceGroup().location

var accountName = 'stiac${uniqueString(resourceGroup().id)}'

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: accountName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
  }
}

output storageName string = storage.name
EOF2
cat main.bicep
```

The file says *what* should exist, not *how* to create it. `uniqueString` builds a name that is the same every time for this resource group, so deploying twice updates the same account instead of making a second one. Storage account names must be globally unique, lowercase and 3 to 24 characters long.

## 3. Deploy

3. Deploy the file into the resource group:

```bash
az deployment group create --resource-group rg-iac-lab --template-file main.bicep --query properties.outputs.storageName.value --output tsv
```

After a minute it prints the account name, such as `stiacx7k2...`. Azure turned the Bicep file into an ARM template and created what it describes.

4. Run the same command again. It finishes with the same name and changes nothing: deployments are **idempotent**. The file is the source of truth, not the steps.

## 4. Preview and apply a change

5. Add two things to the file: tags, and a rule that blobs may never be public. Add a `tags` block after `kind`, and one line inside `properties`:

```bash
sed -i "s/  kind: 'StorageV2'/  kind: 'StorageV2'\n  tags: {\n    env: 'lab'\n    owner: 'cloudfund'\n  }/" main.bicep
sed -i "s/    minimumTlsVersion: 'TLS1_2'/    minimumTlsVersion: 'TLS1_2'\n    allowBlobPublicAccess: false/" main.bicep
cat main.bicep
```

The file now has a `tags` block under `kind` and `allowBlobPublicAccess: false` under `properties`.

6. Preview the change before you apply it:

```bash
az deployment group what-if --resource-group rg-iac-lab --template-file main.bicep
```

The result marks the storage account with `~ Modify` and lists the properties it will change, including the new tags (`+ tags.env: "lab"`). New accounts already block public blob access by default, so that line may not appear: the file now states it explicitly, so it can't drift. What-if may also list a few properties Azure sets by default; that's known "noise" and you can ignore it. Nothing has changed yet. In a team, this preview goes into a pull request for review.

7. Apply it, then check:

```bash
az deployment group create --resource-group rg-iac-lab --template-file main.bicep --output none
az storage account list --resource-group rg-iac-lab --query '[].{name:name, tags:tags, publicBlobs:allowBlobPublicAccess}' --output json
```

The account has the two tags and `"publicBlobs": false`.

## 5. A manual change, and drift

8. Make a change outside the file, the way someone might in the portal:

```bash
NAME=$(az storage account list --resource-group rg-iac-lab --query '[0].name' --output tsv)
az storage account update --name $NAME --resource-group rg-iac-lab --set tags.env=prod --output none
az deployment group what-if --resource-group rg-iac-lab --template-file main.bicep
```

The what-if shows the tag `env` changing back from `"prod"` to `"lab"`: the real resource has **drifted** from the file. Deploy the file again (step 7's first command) and the tag is `lab` again. With infrastructure as code, fixes go into the file, or the next deployment undoes them.

## Check your work

- `az deployment group list --resource-group rg-iac-lab --query '[].properties.provisioningState' --output tsv` shows `Succeeded` for your deployments.
- The storage account has the tags `env: lab` and `owner: cloudfund`, and public blob access is off.

## Clean up

Delete the resource group, which deletes everything in it:

```bash
az group delete --name rg-iac-lab --yes --no-wait
rm main.bicep
```

After a few minutes, `az group exists --name rg-iac-lab` prints `false`. Keep the storage account Cloud Shell uses for your files, if it made one: it's in a separate resource group.

## Troubleshooting

- **`The subscription is not registered to use namespace 'Microsoft.Storage'`.** Run `az provider register --namespace Microsoft.Storage`, wait a minute, and deploy again.
- **`StorageAccountAlreadyTaken`.** Very rare with `uniqueString`. Change `'stiac'` in the file to other letters and deploy again.
- **The `sed` commands didn't change the file.** Check the spacing in `main.bicep` matches step 2 exactly (two spaces before `kind`, four before `minimumTlsVersion`), or open it with `code main.bicep` and add the lines by hand.
- **`az deployment group create` says Bicep isn't installed.** Run `az bicep install` and deploy again.
