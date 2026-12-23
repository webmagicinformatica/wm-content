# Service connections and workload identity federation

A pipeline deploys to Azure with a client secret that someone pasted into Azure DevOps a year ago. One Friday the secret expires and every deployment fails. Or worse, it leaks in a log or a laptop backup. Service connections keep credentials out of your YAML, and workload identity federation removes the stored secret altogether.

## What a service connection is

A **service connection** stores how Azure Pipelines signs in to an outside service. A pipeline refers to it by name; the credential stays in Azure DevOps and never appears in the YAML. You manage them under **Project settings > Service connections**.

| Type | Connects to |
|---|---|
| **Azure Resource Manager** | Azure subscriptions, resource groups and management groups |
| **Docker Registry** | Azure Container Registry, Docker Hub or another registry |
| **Kubernetes** | A cluster, through a kubeconfig, a service account or an Azure subscription |
| **GitHub** | GitHub repositories |
| **Generic** | Any service with a URL and a user name and password or token |

There are more types, such as npm, NuGet and SSH. A connection belongs to one project, and you can share it with other projects that need the same access.

## How workload identity federation works

**Workload identity federation** means Microsoft Entra ID trusts tokens that Azure DevOps signs, so no secret is stored anywhere.

1. A job starts and runs a task that names an Azure Resource Manager service connection.
2. Azure Pipelines creates a short-lived token. Its **issuer** identifies your Azure DevOps organization, and its **subject** names the organization, the project and the service connection, for example `sc://my-org/my-project/octo-app-prod`.
3. Microsoft Entra ID looks for a **federated credential** on an app registration or a managed identity. The token's issuer and subject must match what that credential expects.
4. If they match, Microsoft Entra ID returns a short-lived access token, and the task calls Azure with it.

There is no secret to store, nothing to rotate and nothing useful to leak.

## Automatic or manual creation

- **Automatic**: Azure DevOps creates the app registration, the federated credential and a role assignment for you. You need rights to create app registrations in Microsoft Entra ID and to assign roles on the scope you choose.
- **Manual**: when someone else manages identities. An administrator creates an app registration or a user-assigned managed identity, adds a federated credential with the issuer and subject that the new service connection shows, and assigns a role. You then finish the connection.
- **Converting**: an existing Azure Resource Manager connection that uses a secret can be converted to federation from its page. For a limited time after converting you can revert if something breaks; check the current documentation for the details.

## Securing a service connection

A service connection is a key to your cloud, so treat it like one.

- **Pipeline permissions**: leave **Grant access permission to all pipelines** off. Each pipeline then has to be authorised on its first run, and the connection's page lists the pipelines that use it.
- **User permissions**: roles on the connection's **Security** page control who can use, manage or create connections.
- **Approvals and checks**: add them to the connection itself. They run before any job that uses it, in any pipeline. A **branch control** check can allow only `refs/heads/main` to use the production connection.
- **Least privilege**: give the identity a role on one resource group, not the whole subscription, and use a separate connection for each environment.

## Personal access tokens

A **personal access token** (PAT) lets a script or tool call Azure DevOps as you.

- It is **scoped**: pick only what is needed, such as **Code (Read)**.
- It **expires** on a date you set, and you can **revoke** it at any time.
- Organization administrators can set **policies** that restrict creating tokens, block full-access tokens and cap how long tokens last. Check the current documentation for which policies apply to your organization.
- A PAT is tied to a person. For automation, prefer **Microsoft Entra tokens** from a service principal or managed identity.

## Worked example

A team has two federated connections, `octo-app-dev` and `octo-app-prod`, each with Contributor on its own resource group. Grant access to all pipelines is off, and the production connection has an approval and a branch control check for `main`.

```yaml
steps:
- task: AzureCLI@2
  inputs:
    azureSubscription: octo-app-prod
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: az group show --name rg-octo-app-prod --output table
```

GitHub Actions uses the same pattern with OpenID Connect (OIDC). The job asks for the `id-token: write` permission, and `azure/login` exchanges the GitHub token for an Azure token:

```yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - run: az group show --name rg-octo-app-prod --output table
```

In Microsoft Entra ID, the federated credential's subject names the repository and the environment: `repo:my-org/octo-app:environment:production`.

## Try it

1. In a test project, open **Project settings > Service connections > New service connection > Azure Resource Manager** and choose workload identity federation with automatic creation. Scope it to a test resource group, name it `test-wif`, and leave Grant access to all pipelines off.
2. Run a pipeline with the `AzureCLI@2` step above, pointing at `test-wif` and your test resource group. Approve the permission request on the first run.
3. On the connection, open **Approvals and checks** and add a **Branch control** check that allows only `refs/heads/main`.
4. Clean up: delete the service connection, delete the app registration it created in Microsoft Entra ID if it remains, and delete the test resource group.

## Exam tips

- Workload identity federation removes stored secrets: Microsoft Entra ID trusts a short-lived token whose issuer and subject match a federated credential.
- Automatic creation needs rights to create app registrations and assign roles; otherwise an administrator prepares the identity and you use the manual option.
- Secure connections with pipeline permissions (Grant access to all pipelines off), approvals and checks, and least-privilege roles.
- PATs are scoped, expiring and revocable, but tied to a person; prefer Microsoft Entra identities for automation.
- In GitHub Actions, OIDC needs `id-token: write` and `azure/login` with client, tenant and subscription IDs.

## Key terms

- **Service connection**: a stored, named way for Azure Pipelines to authenticate to an outside service.
- **Workload identity federation**: trust between Microsoft Entra ID and an external token issuer, with no secret.
- **Federated credential**: the issuer and subject an identity accepts tokens from.
- **Personal access token (PAT)**: a scoped, expiring token that acts as a user.
