# Configuring model and agent deployments: versions, upgrades, capacity and publishing

On a Monday morning, the bike shop's support bot starts writing longer answers and breaking the JSON format the website expects. Nobody changed the code. What changed was the model version behind the deployment, which upgraded itself over the weekend. A few deployment settings, chosen on purpose, prevent surprises like this.

## A model deployment's settings

When you deploy a model in Microsoft Foundry, you set:

| Setting | What it controls |
|---|---|
| **Deployment name** | The name your code calls, such as `chat-prod`. It can differ from the model name |
| **Model version** | The exact version of the model behind the deployment |
| **Version upgrade policy** | Whether and when the version changes automatically |
| **Deployment type** | Where and how the model is served and billed, such as Global Standard |
| **Capacity** | The tokens-per-minute (TPM) limit for this deployment, within your quota |
| **Guardrail** | The safety controls applied to inputs and outputs, such as `Microsoft.DefaultV2` |

## Version upgrade policy

There are three options:

- **Auto-upgrade to the default version** (`OnceNewDefaultVersionAvailable`): the deployment moves to each new default version when it becomes available.
- **Upgrade when the current version expires** (`OnceCurrentVersionExpired`): it stays on your version until that version retires, then moves.
- **No auto-upgrade** (`NoAutoUpgrade`): it never changes by itself. When the version retires, the deployment stops working until you update it.

In **production, pin a version** and decide when it changes. To try a new version, create a **second deployment** with it, run your tests and evaluations, then switch your app's deployment name. Retirement dates are on the model's page in the catalog, so plan upgrades before them.

## The model router

The **model router** is a single deployment that picks a model for each request. Simple prompts go to a smaller, cheaper model; harder ones go to a stronger model. Your code calls one deployment name, and the router balances quality and cost. It suits mixed workloads where most requests are simple.

## Agents are versioned too

In Foundry Agent Service, each time you save an agent, Foundry creates a **new version**. You can compare versions and **roll back** to an earlier one if a change makes answers worse.

An agent can have its **own guardrail**. When it does, the agent's guardrail **overrides** the guardrail on the model deployment it uses.

## Publishing an agent

**Publishing** an agent version creates:

- a **stable endpoint** that does not change when you save new versions, so client apps keep working;
- an **agent application** with its **own Microsoft Entra identity**, which you grant only the access it needs.

From there you can share the agent to **Microsoft Teams** and **Microsoft 365 Copilot**, or call it from your own code.

## Configuration in code

Clicking through the portal works for one environment. For dev, test and prod, define deployments and agents in code so every environment gets the same settings. A Bicep model deployment:

```bicep
param modelVersion string

resource foundry 'Microsoft.CognitiveServices/accounts@2024-10-01' existing = {
  name: 'my-foundry-resource'
}

resource chat 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: foundry
  name: 'chat-prod'
  sku: {
    name: 'GlobalStandard'
    capacity: 50
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-5.4-mini'
      version: modelVersion
    }
    versionUpgradeOption: 'NoAutoUpgrade'
    raiPolicyName: 'Microsoft.DefaultV2'
  }
}
```

Take the model version from the model card, and check the current documentation for the API version and capacity units. An agent version, created with the Foundry SDK:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())

agent = project.agents.create_version(
    agent_name="support-agent",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions="You help bike shop customers with orders and repairs. Answer in at most three sentences.",
    ),
)
print(agent.name, agent.version)
```

Run it twice with different instructions and you get two versions of the same agent.

## A worked example

The bike shop fixes its Monday problem:

1. `chat-prod` is pinned to one version with **no auto-upgrade**.
2. `chat-next` runs the new version. The team runs its evaluation set against both.
3. The new version passes, so the app's setting switches from `chat-prod` to `chat-next`.
4. The support agent gets a new version with tighter instructions, is tested, and is **published**. The website calls the stable endpoint, so nothing changes on the client.

## Try it

1. In your Foundry project, open a model deployment and find its version, upgrade policy, deployment type, capacity and guardrail.
2. Create a prompt agent, save it, change its instructions, and save again. Open the version list and compare the two.
3. Roll back to the first version.
4. Delete the test agent when you are done.

## Exam tips

- "Behaviour must not change without testing" points to **pinning the version** and testing a new one in a **second deployment**.
- Know the three upgrade options; **no auto-upgrade** stops working when the version retires.
- "One endpoint that balances quality and cost per request" points to the **model router**.
- An agent's own guardrail **overrides** the deployment's guardrail.
- Publishing gives a **stable endpoint** and an agent application with its **own Entra identity**.

## Key terms

- **Deployment name**: the name your code calls; it can differ from the model name.
- **Version upgrade policy**: the rule for when a deployment's model version changes.
- **Capacity (TPM)**: the tokens-per-minute limit given to a deployment.
- **Model router**: one deployment that routes each request to a suitable model.
- **Agent application**: what publishing creates, with a stable endpoint and its own identity.
