# Lab: Read Key Vault secrets in Azure Pipelines and GitHub Actions without storing credentials

## Goal

Read one Key Vault secret from Azure Pipelines and from GitHub Actions, both signing in without a stored credential, and use a secure file in a pipeline.

## Where and cost

- Your Azure subscription, `az401-lab` and `az401-app`, in the browser.
- About 30 minutes. The Key Vault operations here cost less than a US cent.
- Use a fake secret value only.

## Before you start

You need the `az401-rg-only` service connection from the service connection lab and the `az401-github-deploy` app registration from the OIDC lab.

## Create the vault and secret

1. In the Azure portal, select **Create a resource > Key Vault**:
   - **Resource group:** `rg-az401-labs`
   - **Key vault name:** `az401-kv-<your initials>` (unique)
   - **Pricing tier:** **Standard**
   - On the **Access configuration** tab, **Permission model:** **Azure role-based access control**
2. Select **Review + create > Create**.
3. Give yourself access to add secrets: on the vault, **Access control (IAM) > Add role assignment > Key Vault Secrets Officer**, assigned to your own account.
4. Open **Objects > Secrets > + Generate/Import**. Name `demo-secret`, value `not-a-real-secret-123`. Select **Create**.
5. Back in **Access control (IAM)**, add **Key Vault Secrets User** for:
   - the app registration behind `az401-rg-only` (find its name in the service connection under **Manage App registration**)
   - `az401-github-deploy`

## Read the secret in Azure Pipelines

1. Add a stage to `azure-pipelines.yml`:

   ```yaml
     - stage: Secrets
       dependsOn: Test
       jobs:
         - job: ReadSecret
           steps:
             - task: AzureKeyVault@2
               inputs:
                 azureSubscription: az401-rg-only
                 KeyVaultName: az401-kv-<your initials>
                 SecretsFilter: demo-secret
                 RunAsPreJob: false
             - script: |
                 echo "The secret has ${#DEMO_SECRET} characters"
                 echo "Trying to print it: $DEMO_SECRET"
               env:
                 DEMO_SECRET: $(demo-secret)
               displayName: 'Use the secret safely'
   ```

2. Commit, run the pipeline and approve the service connection check.
3. In the step log, the length line shows `21`, and the second line shows `***` instead of the value.

## Read the secret in GitHub Actions

1. In `az401-app`, create `.github/workflows/secret-demo.yml`:

   ```yaml
   name: Secret demo

   on: workflow_dispatch

   permissions:
     id-token: write
     contents: read

   jobs:
     read:
       runs-on: ubuntu-latest
       steps:
         - uses: azure/login@v2
           with:
             client-id: ${{ vars.AZURE_CLIENT_ID }}
             tenant-id: ${{ vars.AZURE_TENANT_ID }}
             subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
         - name: Read the secret
           run: |
             value=$(az keyvault secret show --vault-name az401-kv-<your initials> --name demo-secret --query value -o tsv)
             echo "::add-mask::$value"
             echo "The secret has ${#value} characters"
   ```

2. Commit it to `main` (by pull request if needed). Go to **Actions > Secret demo > Run workflow** on `main`.
3. The log shows `The secret has 21 characters`, and no value.

## Use a secure file

1. In Cloud Shell, create a throwaway test certificate:

   ```bash
   openssl req -x509 -newkey rsa:2048 -nodes -keyout test-key.pem -out test-cert.pem -days 1 -subj "/CN=az401-test"
   ```

   Download `test-cert.pem` with **Manage files > Download**.
2. In `az401-lab`, go to **Pipelines > Library > Secure files > + Secure file** and upload `test-cert.pem`.
3. Add these steps to the `ReadSecret` job:

   ```yaml
             - task: DownloadSecureFile@1
               name: cert
               inputs:
                 secureFile: test-cert.pem
             - script: ls -l "$(cert.secureFilePath)"
               displayName: 'Show where the secure file landed'
   ```

4. Run the pipeline. Select **Permit** when it asks to use the secure file. The log shows the file in the agent's temporary folder; it is deleted when the job ends.

## Check your work

- Both runs print the secret's length without revealing the value.
- The secure file downloads to a temporary path.

## Clean up

- Delete the vault: **Overview > Delete**. It stays soft-deleted for its retention period; purge it from **Key vaults > Manage deleted vaults** if you want to reuse the name.
- Delete the secure file in **Library > Secure files**, and `test-key.pem` and `test-cert.pem` in Cloud Shell.
- Remove the `Secrets` stage and the `secret-demo.yml` workflow, or keep them as examples.
