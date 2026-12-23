# Lab: Create a workload identity federation service connection and scope its access

## Goal

Create a secretless Azure service connection scoped to one resource group, limit it to one pipeline with an approval, and use it to list resources.

## Where and cost

- Your Azure subscription and the `az401-lab` project, in the browser.
- About 25 minutes. Nothing here costs money.

## Before you start

You need Project Administrator in `az401-lab`, permission to create app registrations in Microsoft Entra ID, and Owner (or User Access Administrator) on `rg-az401-labs`, because the setup creates an app registration and a role assignment.

## Create the service connection

1. In `az401-lab`, go to **Project settings > Service connections > New service connection > Azure Resource Manager > Next**.
2. Set **Identity type** to **App registration (automatic)** and **Credential** to **Workload identity federation**.
3. Set **Scope level** to **Subscription**, pick your subscription, then pick **Resource group: rg-az401-labs**.
4. Name it `az401-rg-only`. Leave **Grant access permission to all pipelines** cleared. Select **Save**.

## Inspect the identity in Microsoft Entra ID

1. Open the new connection and select **Manage App registration** (or **Manage service connection roles**).
2. In the app registration, open **Certificates & secrets > Federated credentials**. One credential is listed, with an **issuer** and a **subject identifier** that point to this service connection. New connections use the Microsoft Entra issuer (`https://login.microsoftonline.com/<tenant-id>/v2.0`); older ones show the Azure DevOps issuer (`https://vstoken.dev.azure.com/...`), which is being retired.
3. Open **Client secrets**: the list is empty.
4. On `rg-az401-labs`, open **Access control (IAM) > Role assignments**: the app has **Contributor** on this resource group only.

## Restrict the connection

1. Back on the connection, select **More actions (...)** > **Security**.
2. Under **Pipeline permissions**, make sure open access is off, then select **+** and add only your `az401-app` pipeline.
3. Select **More actions (...)** > **Approvals and checks > + > Approvals**, add yourself as approver and select **Create**.

## Use the connection

1. Add a stage to `azure-pipelines.yml` (after Test is fine):

   ```yaml
     - stage: ListResources
       dependsOn: Test
       jobs:
         - job: List
           steps:
             - task: AzureCLI@2
               inputs:
                 azureSubscription: az401-rg-only
                 scriptType: bash
                 scriptLocation: inlineScript
                 inlineScript: |
                   az resource list --resource-group rg-az401-labs --output table
   ```

2. Commit and run the pipeline.
3. The **ListResources** stage waits for your approval on the service connection. Approve it.
4. Open the **AzureCLI** step log. Near the top it signs in with a federated token (look for the line about the federated or OIDC token), and then it prints a table of resources in `rg-az401-labs`.

## Check your work

- The pipeline lists the resource group's resources through `az401-rg-only`.
- The connection has no client secret, is limited to one pipeline and needs an approval.

## Clean up

Keep the connection for later labs. Nothing here costs money.
