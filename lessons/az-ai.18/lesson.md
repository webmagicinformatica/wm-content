# Infrastructure as code and CI/CD for Foundry: Bicep, azd and GitHub Actions

A team changes an agent's instructions in the portal on Friday afternoon. On Monday, answers in production are worse, and nobody can say exactly what changed or how to undo it. The test environment was set up by hand months ago and no longer matches production either. Infrastructure as code and a CI/CD pipeline fix both problems: every change is in source control, reviewed, tested and deployed the same way every time.

## Infrastructure as code

**Infrastructure as code (IaC)** means describing your Azure resources in files instead of creating them by hand. For a Microsoft Foundry solution, the template usually covers:

- the **Foundry resource** and its **projects**;
- **model deployments**, with version, deployment type, capacity and guardrail;
- **Foundry IQ (Azure AI Search)** for retrieval;
- **Azure Key Vault** for any remaining secrets;
- **Application Insights** for tracing and monitoring;
- role assignments for the app's managed identity.

**Bicep** is Azure's native IaC language; **Terraform** works too. Write **one template** and give each environment its own **parameter file**, so dev, test and prod differ only in values such as names, regions and capacity, never in structure.

```bash
az deployment group create \
  --resource-group rg-app-test \
  --template-file infra/main.bicep \
  --parameters infra/test.bicepparam
```

## The Azure Developer CLI

The **Azure Developer CLI (`azd`)** packages infrastructure and application code together. Start from an AI app template, then run `azd up`: it provisions the resources from the template's Bicep files and deploys the app in one command. Prompt agent definitions can live in the same repository and be deployed with `azd` as well. It is a quick way to get a working, repeatable environment; check the current documentation for the templates available.

## Pipelines that sign in without secrets

**GitHub Actions** or **Azure Pipelines** run the deployment. The pipeline must sign in to Azure, and it should do that with **workload identity federation** (OpenID Connect, OIDC), not a stored client secret:

- You create a Microsoft Entra app registration or user-assigned managed identity and add a **federated credential** that trusts your repository (and, for example, a branch or environment).
- At run time, the pipeline gets a short-lived token from GitHub and exchanges it for an Azure token. There is no secret to store, leak or rotate.

## Agents and prompts as code

Agent definitions belong in source control too: the instructions, the model deployment, the tools. A change to an agent becomes a **pull request** that someone reviews. A deployment step then creates the new agent version with the Foundry SDK (`project.agents.create_version(...)` with a `PromptAgentDefinition`), so the same definition reaches every environment.

## Quality gates

Code tests check code. AI apps also need **evaluation gates**:

1. Keep a **test set** of real questions, with the context the app should use.
2. In the pipeline, run the new version over the test set and score it with evaluators such as **groundedness**, **relevance** and **safety** (the `azure-ai-evaluation` package, or cloud evaluations in Foundry).
3. **Fail the build** if a score drops below your threshold, for example an average groundedness under 4 on its 1-to-5 scale.

```python
import os
import sys
from azure.ai.evaluation import evaluate, GroundednessEvaluator, RelevanceEvaluator

model_config = {
    "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
    "azure_deployment": os.environ["JUDGE_DEPLOYMENT"],
}

result = evaluate(
    data="eval/test_results.jsonl",
    evaluators={
        "groundedness": GroundednessEvaluator(model_config),
        "relevance": RelevanceEvaluator(model_config),
    },
)
score = result["metrics"]["groundedness.groundedness"]
print("groundedness:", score)
sys.exit(0 if score >= 4.0 else 1)
```

Each line of `test_results.jsonl` holds a `query`, the `context` retrieved and the app's `response`. If the judge deployment is a reasoning model, pass `is_reasoning_model=True` to the quality evaluators. A non-zero exit code fails the pipeline step.

## Promotion

Never build twice. Deploy to a **test** project, evaluate, and when the gate passes, **promote the same version** (the same template and the same agent definition) to **production**. Use GitHub environments or Azure Pipelines approvals if a person must sign off before production.

## A worked example

```yaml
name: deploy
on:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    environment: test
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - run: az deployment group create -g rg-app-test -f infra/main.bicep -p infra/test.bicepparam
      - run: pip install azure-ai-projects azure-identity openai azure-ai-evaluation
      - run: python scripts/deploy_agent.py
      - run: python scripts/run_eval.py
```

`id-token: write` lets the job request the OIDC token, and `azure/login` exchanges it, so the IDs are plain variables, not secrets. A second job for production, with `needs: test` and the `production` environment, repeats the same steps against the production parameters.

## Try it

1. Write a small Bicep file that declares one model deployment, and deploy it to a test resource group with `az deployment group create`.
2. Change the capacity in the parameter file and deploy again; note that only that setting changes.
3. Delete the test resource group when you are done.

## Exam tips

- "Pipeline signs in to Azure without stored secrets" points to **workload identity federation (OIDC)**.
- "Same setup in dev, test and prod" points to **one Bicep template with parameter files per environment**.
- "Block a release when answer quality drops" points to an **evaluation gate** with a threshold in the pipeline.
- "Provision and deploy an AI app template in one command" points to **`azd up`**.

## Key terms

- **Infrastructure as code (IaC)**: resources described in files and deployed by tools.
- **Workload identity federation**: a trust that lets a pipeline exchange its own token for an Azure token, with no secret.
- **Evaluation gate**: a pipeline step that fails when evaluation scores fall below a threshold.
- **Promotion**: moving the same tested version from one environment to the next.
