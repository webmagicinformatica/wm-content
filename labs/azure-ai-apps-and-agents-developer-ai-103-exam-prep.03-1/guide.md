# Lab: Script a model deployment with the Azure CLI and pin its version

**Goal:** create a model deployment from the command line with an explicit model version, deployment type and capacity, pin it so it never upgrades on its own, and call it from Python.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Microsoft Foundry portal. About 20 minutes. Creating a Global Standard deployment is free; you pay only for the tokens of one test call. You delete the extra deployment at the end.

**Before you start:** continue with `rg-ai103-labs`, your Foundry resource and `ready.py` from the lab that set up your environment. In Cloud Shell, run `source ~/ai103/bin/activate`, and check that `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` are set (`echo $PROJECT_ENDPOINT`); export them again if not.

## 1. Find your resource and its deployments

1. Set variables (replace the resource name with yours; it is the Foundry resource you created, not the project):

   ```bash
   RG=rg-ai103-labs
   AI=ai103-xx-foundry
   ```

   If you don't remember the name, list the Foundry resources in the group:

   ```bash
   az cognitiveservices account list -g $RG --query "[].name" -o tsv
   ```

2. List the existing deployments:

   ```bash
   az cognitiveservices account deployment list -g $RG -n $AI \
     --query "[].{name:name, model:properties.model.name, version:properties.model.version, sku:sku.name, capacity:sku.capacity}" -o table
   ```

   Expect your `gpt-5.4-mini` and `text-embedding-3-small` deployments with their versions, `GlobalStandard` and a capacity.

## 2. Find the model version to pin

List the versions of the chat model your resource can deploy:

```bash
az cognitiveservices account list-models -g $RG -n $AI \
  --query "[?name=='gpt-5.4-mini'].{name:name, version:version, format:format}" -o table
```

Note the `version` value (a date-like string) and the `format` (`OpenAI`). If you used a different chat model in the first lab, change the name in the query. Store the version:

```bash
VERSION=<the version you noted>
```

## 3. Create a pinned deployment

1. Create a second deployment of the same model with an explicit version, deployment type and a small capacity. For Global Standard, capacity is in thousands of tokens per minute, so `10` means 10,000 tokens per minute:

   ```bash
   az cognitiveservices account deployment create -g $RG -n $AI \
     --deployment-name chat-pinned \
     --model-name gpt-5.4-mini --model-version "$VERSION" --model-format OpenAI \
     --sku-name GlobalStandard --sku-capacity 10
   ```

   Expect JSON ending with `"provisioningState": "Succeeded"`. If you see a quota error, lower the capacity to `5`.

2. The Azure CLI has no flag for the version update policy, so set it in the portal. In https://ai.azure.com, open your project, select **Build** > **Models**, select `chat-pinned` and choose **Edit** (or the settings for the deployment). Under **Version update policy** (or **Model version upgrade**), choose the option that keeps the current version (**No automatic version upgrade** or similar wording) and save. In Bicep or the REST API this is the `versionUpgradeOption` property with the value `NoAutoUpgrade`.

## 4. Check the deployment

```bash
az cognitiveservices account deployment show -g $RG -n $AI --deployment-name chat-pinned \
  --query "{version:properties.model.version, sku:sku.name, capacity:sku.capacity, upgrade:properties.versionUpgradeOption}" -o table
```

Expect your version, `GlobalStandard`, `10` and `NoAutoUpgrade`. If `upgrade` still shows another value, wait a minute and run it again.

Why this matters: in production you pin the version you tested, and test a newer version in a separate deployment before switching. Retirement dates for each version are on the model's page, so you can plan upgrades instead of being surprised.

## 5. Call the pinned deployment

Point the script from the first lab at the new deployment and run it:

```bash
MODEL_DEPLOYMENT=chat-pinned python ready.py
```

Expect the same kind of reply containing `ready`, with token counts. Your code didn't change: only the deployment name did. That is why apps should read the deployment name from configuration.

## Check your work

You're done when `az cognitiveservices account deployment show` reports `chat-pinned` with the version you chose, `GlobalStandard`, your capacity and `NoAutoUpgrade`, and `ready.py` gets an answer from it.

## Clean up

Delete the extra deployment, and keep the original two for later labs:

```bash
az cognitiveservices account deployment delete -g $RG -n $AI --deployment-name chat-pinned
```

Run the `deployment list` command again and check that only `gpt-5.4-mini` and `text-embedding-3-small` remain.
