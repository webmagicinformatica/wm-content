# Lab: Deploy a model from GitHub Actions with Bicep, keyless sign-in and a smoke test

**Goal:** put a model deployment under CI/CD: describe it in a Bicep file in a GitHub repository, let a GitHub Actions workflow sign in to Azure with workload identity federation (no secret), preview and apply the change, and fail the run if a smoke test against the new deployment doesn't answer.

**Where and cost:** your own Azure subscription and a free GitHub account: Azure Cloud Shell (Bash) and github.com. About 40 minutes. GitHub Actions minutes for a private repository come out of your plan's included minutes and can be billed beyond them; each run takes about two minutes. The small Global Standard deployment costs nothing while idle; the smoke test costs a tiny fraction of a cent.

**Before you start:** finish the deployment lab of this section (you know how a pinned deployment is created). Have `rg-ai103-labs`, your Foundry resource (`ai103-xx-foundry`: use your own name) and the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. You need **Owner** on the subscription (to assign roles) and permission to register applications in Microsoft Entra ID.

## 1. Collect the values the workflow needs

In Cloud Shell:

```bash
source ~/ai103/bin/activate
RG=rg-ai103-labs
AI=ai103-xx-foundry
VERSION=$(az cognitiveservices account deployment show -g $RG -n $AI --deployment-name $MODEL_DEPLOYMENT \
  --query properties.model.version -o tsv)
MODEL=$(az cognitiveservices account deployment show -g $RG -n $AI --deployment-name $MODEL_DEPLOYMENT \
  --query properties.model.name -o tsv)
echo "MODEL=$MODEL VERSION=$VERSION"
echo "TENANT=$(az account show --query tenantId -o tsv)"
echo "SUBSCRIPTION=$(az account show --query id -o tsv)"
echo "PROJECT_ENDPOINT=$PROJECT_ENDPOINT"
```

Keep the output in a text file: you'll enter these values in GitHub. They identify resources but aren't secrets.

## 2. Create the repository

1. On https://github.com select **New repository**. Name `ai103-ci`, **Private**, tick **Add a README file**, then **Create repository**.
2. Note your GitHub user name: the workflow's identity is tied to `repo:<your-user>/ai103-ci`.

## 3. Let the workflow sign in without a secret

GitHub signs each run's token with a **subject** naming the repository and branch, and Microsoft Entra ID trusts only the exact subject you register. Repositories created since mid-2026 use a subject that includes the owner's and repository's numeric IDs (`repo:<user>@<owner-id>/ai103-ci@<repo-id>:ref:refs/heads/main`); older ones use `repo:<user>/ai103-ci:ref:refs/heads/main`. Get the IDs with the GitHub CLI in Cloud Shell (sign in when asked; choose **GitHub.com**, **HTTPS** and **Login with a web browser**):

```bash
gh auth login
GH_USER=<your-user>
OWNER_ID=$(gh api users/$GH_USER --jq .id)
REPO_ID=$(gh api repos/$GH_USER/ai103-ci --jq .id)
echo "$OWNER_ID $REPO_ID"
```

Then create an app registration with federated credentials for both subject forms, for the `main` branch of this repository only:

```bash
APP_ID=$(az ad app create --display-name ai103-ci --query appId -o tsv)
az ad sp create --id $APP_ID -o none
for SUBJECT in "repo:$GH_USER@$OWNER_ID/ai103-ci@$REPO_ID:ref:refs/heads/main" "repo:$GH_USER/ai103-ci:ref:refs/heads/main"; do
  NAME=ai103-ci-main-$(echo -n "$SUBJECT" | md5sum | cut -c1-6)
  az ad app federated-credential create --id $APP_ID -o none --parameters "{
    \"name\": \"$NAME\",
    \"issuer\": \"https://token.actions.githubusercontent.com\",
    \"subject\": \"$SUBJECT\",
    \"audiences\": [\"api://AzureADTokenExchange\"]
  }"
done
az ad app federated-credential list --id $APP_ID --query "[].subject" -o tsv
SP_ID=$(az ad sp show --id $APP_ID --query id -o tsv)
AI_ID=$(az cognitiveservices account show -g $RG -n $AI --query id -o tsv)
az role assignment create --assignee-object-id $SP_ID --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services Contributor" --scope $(az group show -n $RG --query id -o tsv)
az role assignment create --assignee-object-id $SP_ID --assignee-principal-type ServicePrincipal \
  --role "Foundry User" --scope $AI_ID
echo "CLIENT_ID=$APP_ID"
```

The first role lets the workflow run deployments in the resource group and create model deployments; the second lets the smoke test call the model. Neither gives access to anything else.

If `Foundry User` isn't found, use the role you assigned to yourself in the first lab of the course.

## 4. Add the variables in GitHub

In the repository, open **Settings > Secrets and variables > Actions > Variables** and add these **repository variables** (**New repository variable**):

| Name | Value |
|---|---|
| `AZURE_CLIENT_ID` | the `CLIENT_ID` you printed |
| `AZURE_TENANT_ID` | your tenant ID |
| `AZURE_SUBSCRIPTION_ID` | your subscription ID |
| `AI_ACCOUNT` | your Foundry resource name |
| `MODEL_NAME` | the `MODEL` you printed |
| `MODEL_VERSION` | the `VERSION` you printed |
| `PROJECT_ENDPOINT` | your project endpoint |

There's no password or key anywhere: GitHub issues a short-lived token for each run, and Microsoft Entra ID exchanges it because of the federated credential.

## 5. Add the Bicep file, the smoke test and the workflow

In the repository select **Add file > Create new file** for each file below, paste the content, and **Commit changes** to `main`. Commit the workflow last: committing it starts the first run.

`infra/deployment.bicep`:

```bicep
param accountName string
param deploymentName string = 'chat-ci'
param modelName string
param modelVersion string
param capacity int = 5

resource account 'Microsoft.CognitiveServices/accounts@2024-10-01' existing = {
  name: accountName
}

resource deployment 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: account
  name: deploymentName
  sku: {
    name: 'GlobalStandard'
    capacity: capacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: modelName
      version: modelVersion
    }
    versionUpgradeOption: 'NoAutoUpgrade'
  }
}

output deployed string = deployment.name
```

`tests/smoke.py`:

```python
import os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    client = project.get_openai_client()
    reply = client.responses.create(model="chat-ci", input="Reply with the single word ready").output_text
print("reply:", reply)
if "ready" not in reply.lower():
    sys.exit("smoke test failed")
print("smoke test passed")
```

`.github/workflows/deploy-model.yml`:

```yaml
name: deploy-model
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  id-token: write
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - name: Preview the change
        run: >
          az deployment group what-if -g rg-ai103-labs -f infra/deployment.bicep
          -p accountName=${{ vars.AI_ACCOUNT }} modelName=${{ vars.MODEL_NAME }} modelVersion=${{ vars.MODEL_VERSION }}
      - name: Deploy
        run: >
          az deployment group create -g rg-ai103-labs -n chat-ci -f infra/deployment.bicep
          -p accountName=${{ vars.AI_ACCOUNT }} modelName=${{ vars.MODEL_NAME }} modelVersion=${{ vars.MODEL_VERSION }}
          --query properties.provisioningState -o tsv
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: Smoke test
        env:
          PROJECT_ENDPOINT: ${{ vars.PROJECT_ENDPOINT }}
        run: |
          pip install --quiet "azure-ai-projects>=2.1" azure-identity openai
          python tests/smoke.py
```

`permissions: id-token: write` is what allows the job to request the GitHub token for the federated sign-in.

## 6. Watch the run

1. Open the **Actions** tab and select the `deploy-model` run.
2. Expected: the **Run azure/login@v3** step succeeds; **Preview the change** lists `chat-ci` under **Resource changes** as **+ Create**; **Deploy** prints `Succeeded`; **Smoke test** prints `reply: ready` (or similar) and `smoke test passed`. The run is green.
3. In Cloud Shell, check the result:

   ```bash
   az cognitiveservices account deployment show -g $RG -n $AI --deployment-name chat-ci \
     --query "{model:properties.model.name, version:properties.model.version, sku:sku.name, capacity:sku.capacity, upgrade:properties.versionUpgradeOption}" -o json
   ```

   Expect your model and version, `GlobalStandard`, capacity `5` and `NoAutoUpgrade`.

## 7. Change the deployment through a pull request

1. In GitHub, edit `infra/deployment.bicep`, change `param capacity int = 5` to `param capacity int = 8`, and choose **Create a new branch for this commit and start a pull request**. Create the pull request, then **Merge pull request**.
2. The merge to `main` starts a new run. This time **Preview the change** shows `chat-ci` as **~ Modify** with the capacity changing from 5 to 8, and the run deploys it.
3. Run the `deployment show` command again: capacity is `8`.

The repository is now the record of how the deployment is configured, and every change is previewed, reviewed and tested. In a real project you'd add a protected **environment** with required reviewers before the Deploy step, and run the evaluation from the evaluation lab as a quality gate.

## Check your work

- A green `deploy-model` run shows the what-if preview, a successful deployment and `smoke test passed`.
- `chat-ci` exists with `NoAutoUpgrade` and capacity `8` after the merged change.
- The workflow and the repository contain no keys, passwords or client secrets.

## Clean up

```bash
az cognitiveservices account deployment delete -g $RG -n $AI --deployment-name chat-ci
az role assignment delete --assignee $SP_ID --scope $AI_ID
az role assignment delete --assignee $SP_ID --scope $(az group show -n $RG --query id -o tsv)
az ad app delete --id $APP_ID
```

If Cloud Shell has forgotten the variables, set them again from step 1 and `APP_ID=$(az ad app list --display-name ai103-ci --query "[0].appId" -o tsv)` and `SP_ID=$(az ad sp show --id $APP_ID --query id -o tsv)`. In GitHub, disable the workflow (**Actions > deploy-model > ... > Disable workflow**) or delete the repository (**Settings > Delete this repository**). Keep your other deployments for the later labs.

## Troubleshooting

- **Azure Login fails with `AADSTS70021: No matching federated identity record found`:** the subject doesn't match (case matters), or the run isn't on `main`. The error message quotes the subject GitHub presented: add a federated credential with exactly that subject (**App registrations > ai103-ci > Certificates & secrets > Federated credentials > Add credential**, scenario **Other issuer**) and re-run.
- **Azure Login fails asking for a client secret or `id-token`:** the workflow is missing `permissions: id-token: write`.
- **Deploy fails with `AuthorizationFailed`:** the Cognitive Services Contributor assignment hasn't applied yet; wait a few minutes and select **Re-run jobs**.
- **Deploy fails with `InsufficientQuota`:** lower `capacity` to `2` in the Bicep file.
- **The smoke test gets 401 or 403:** the Foundry User assignment for the app hasn't applied yet; wait a few minutes and re-run.
