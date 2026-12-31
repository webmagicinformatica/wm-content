# Lab: Deploy Bicep from GitHub Actions with OIDC and a what-if preview

## Goal

Sign in to Azure from GitHub Actions with OpenID Connect (no secret), preview a Bicep change with what-if on a pull request, and deploy it when the pull request merges.

## Where and cost

- Your Azure subscription (portal and Cloud Shell) and the `az401-app` repository on GitHub.
- About 35 minutes. A storage account with no data costs almost nothing; delete it at the end.

## Before you start

You need permission to create app registrations in Microsoft Entra ID and to assign roles on `rg-az401-labs`.

## Create the identity and federated credentials

1. In the Azure portal, open **Microsoft Entra ID > App registrations > + New registration**. Name it `az401-github-deploy`, keep **Single tenant** and select **Register**.
2. On the **Overview**, copy the **Application (client) ID** and the **Directory (tenant) ID**.
3. Open **Certificates & secrets > Federated credentials > + Add credential**:
   - **Federated credential scenario:** **GitHub Actions deploying Azure resources**
   - **Organization:** your GitHub account; **Repository:** `az401-app`
   - **Entity type:** **Branch**; **GitHub branch name:** `main`
   - **Name:** `az401-main`
4. Select **Add**. Add a second credential the same way with **Entity type: Pull request** and name `az401-pr`, so pull request runs can sign in for what-if.

   **Newer repositories use a different subject.** For repositories created, renamed or transferred after 15 July 2026, GitHub adds numeric IDs to the subject, so the two credentials above don't match and sign-in fails with `AADSTS700213` or `AADSTS70021`. Open `https://api.github.com/repos/<your-account>/az401-app` in your browser: `owner` > `id` is the owner ID and the first `id` at the top is the repository ID. If `created_at` is after 15 July 2026, create both credentials with **Federated credential scenario** `Other issuer` instead: **Issuer** `https://token.actions.githubusercontent.com`, **Audience** `api://AzureADTokenExchange`, and these **Subject identifier** values:
   - `az401-main`: `repo:<your-account>@<owner-id>/az401-app@<repo-id>:ref:refs/heads/main`
   - `az401-pr`: `repo:<your-account>@<owner-id>/az401-app@<repo-id>:pull_request`
5. Open **Resource groups > rg-az401-labs > Access control (IAM) > Add > Add role assignment**. On the **Privileged administrator roles** tab, choose **Contributor**, then **Members > Select members**, search for `az401-github-deploy` and assign it.
6. Note that **Certificates & secrets > Client secrets** stays empty.

## Add the repository variables

In `az401-app`, go to **Settings > Secrets and variables > Actions > Variables > New repository variable** and add:

- `AZURE_CLIENT_ID`: the application (client) ID
- `AZURE_TENANT_ID`: the directory (tenant) ID
- `AZURE_SUBSCRIPTION_ID`: your subscription ID (from **Subscriptions** in the portal)

These are identifiers, not secrets.

## Add the Bicep file and the workflow

1. On a new branch `add-infra`, create `infra/main.bicep`:

   ```bicep
   @description('Globally unique storage account name: 3-24 lowercase letters and numbers.')
   param storageName string

   param location string = resourceGroup().location

   resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
     name: storageName
     location: location
     sku: { name: 'Standard_LRS' }
     kind: 'StorageV2'
     properties: {
       minimumTlsVersion: 'TLS1_2'
       allowBlobPublicAccess: false
     }
   }
   ```

2. Create `.github/workflows/infra.yml` (replace `az401st<initials>` with a unique lowercase name):

   ```yaml
   name: Infra

   on:
     pull_request:
       paths: ['infra/**']
     push:
       branches: [main]
       paths: ['infra/**']

   permissions:
     id-token: write
     contents: read

   env:
     RG: rg-az401-labs
     STORAGE_NAME: az401st<initials>

   jobs:
     infra:
       runs-on: ubuntu-latest
       timeout-minutes: 15
       steps:
         - uses: actions/checkout@v7
         - uses: azure/login@v3
           with:
             client-id: ${{ vars.AZURE_CLIENT_ID }}
             tenant-id: ${{ vars.AZURE_TENANT_ID }}
             subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
         - name: What-if (pull requests)
           if: github.event_name == 'pull_request'
           run: az deployment group what-if --resource-group "$RG" --template-file infra/main.bicep --parameters storageName="$STORAGE_NAME"
         - name: Deploy (main)
           if: github.event_name == 'push'
           run: az deployment group create --resource-group "$RG" --template-file infra/main.bicep --parameters storageName="$STORAGE_NAME"
   ```

3. Commit both files, push the branch and open a pull request.

## Review, merge and confirm

1. On the pull request, open the **Infra** run and the **What-if** step. It lists the storage account with a `+ Create` change.
2. Merge the pull request (after approval, if your ruleset needs one). The push to `main` starts a run that deploys.
3. In the portal, open `rg-az401-labs`: the storage account is listed.

## Check your work

- The pull request run showed a what-if preview, and the `main` run deployed the storage account.
- No client secret exists in Entra ID or GitHub.

## Clean up

Delete the storage account:

```bash
az storage account delete --name az401st<initials> --resource-group rg-az401-labs --yes
```

Keep the app registration for later labs, or delete it if you stop.
