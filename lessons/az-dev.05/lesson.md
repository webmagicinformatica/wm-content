# Container Apps in practice: environments, revisions, traffic splitting and secrets

Version 1.5.0 of your API is ready. You want 20% of users on it first, a private address where testers can try it before that, and the database password nowhere in the image. Azure Container Apps does all three with revisions, traffic weights, labels and secrets. This page goes beyond the basics of environments and ingress to the commands and rules you use when you ship updates.

## Environments, briefly

An app lives in a **Container Apps environment**: a secure boundary with its own virtual network and Log Analytics workspace, shared by the apps in it. Its **workload profiles** decide the compute: **Consumption** (serverless, pay for use) or **Dedicated** (reserved compute of a chosen size). For quick experiments, `az containerapp up` creates the environment, a registry if needed, and the app in one command, from an image or from source code.

## Deploying from Azure Container Registry

Pull private images with a managed identity that holds **AcrPull** on the registry. With a user-assigned identity, the role can exist before the app does:

```bash
az containerapp create --name web --resource-group rg-aca \
  --environment cae-demo --image myregistry.azurecr.io/web:1.4.2 \
  --registry-server myregistry.azurecr.io \
  --user-assigned $IDENTITY_ID --registry-identity $IDENTITY_ID \
  --ingress external --target-port 8000 --revision-suffix v142
```

`--registry-identity system` uses the system-assigned identity instead.

## What creates a revision

A **revision** is an immutable snapshot of the app's **template**.

| Revision scope (new revision) | Application scope (no new revision) |
|---|---|
| Container image, command, arguments | Ingress settings and traffic weights |
| Environment variables | Secrets |
| CPU and memory | Registry credentials |
| Scale rules, min and max replicas | Revision mode, Dapr settings |

Application-scope changes apply to every revision. One catch: when you change a **secret**, running revisions keep the old value until you restart them (`az containerapp revision restart`) or deploy a new revision.

A revision is named `<app>--<suffix>`. Set the suffix with `--revision-suffix` so names are readable, such as `web--v150`.

## Revision modes

- **Single** (the default): a new revision replaces the old one; traffic moves when the new one is ready.
- **Multiple**: several revisions stay active and you set the traffic weights.
- **Labels**: a newer mode that routes traffic by label rather than by revision name. Check the current documentation for its status.

```bash
az containerapp revision set-mode --name web --resource-group rg-aca --mode multiple
az containerapp update --name web --resource-group rg-aca \
  --image myregistry.azurecr.io/web:1.5.0 --revision-suffix v150
```

## Traffic splitting and labels

For a **canary release**, send a small share of traffic to the new revision:

```bash
az containerapp ingress traffic set --name web --resource-group rg-aca \
  --revision-weight web--v142=80 web--v150=20
```

If errors rise, set the new weight to 0; nothing is redeployed. When it looks good, move it to 100 and deactivate the old revision.

A **label** gives a revision its own stable address, `<app>---<label>.<environment domain>`, even with 0% of the main traffic:

```bash
az containerapp revision label add --name web --resource-group rg-aca \
  --label staging --revision web--v150
```

For **blue-green**, keep two labels, `blue` and `green`, test the idle one at its label address, then move all traffic with `--label-weight blue=0 green=100`.

## Configuration and secrets

- **Environment variables** hold plain configuration: `--env-vars LOG_LEVEL=info`.
- **Secrets** are stored at the app level. A secret holds a value, or a **Key Vault reference** read with the app's managed identity (which needs Key Vault Secrets User).
- An environment variable points at a secret with **`secretref:`**, so the value never appears in the template.
- Secrets can also be **mounted as a volume** (`--secret-volume-mount /mnt/secrets`), where each secret is a file.

```bash
az containerapp secret set --name web --resource-group rg-aca \
  --secrets "db-pass=keyvaultref:https://my-vault.vault.azure.net/secrets/db-password,identityref:$IDENTITY_ID"
az containerapp update --name web --resource-group rg-aca \
  --set-env-vars "DB_PASSWORD=secretref:db-pass"
```

## Dapr and jobs, in brief

- **Dapr** adds a sidecar with building blocks such as service invocation, state and publish/subscribe, turned on per app with `--enable-dapr`.
- **Jobs** run to completion instead of serving requests. A job is triggered **manually**, on a **schedule** (cron) or by **events** such as queue messages: `az containerapp job create --trigger-type Schedule --cron-expression "0 2 * * *" ...`.

## Try it

You need an Azure subscription and Cloud Shell (Bash). The Consumption profile bills for use, and the Log Analytics workspace bills for data ingested; check the current pricing page.

1. Create a resource group and an environment:
   ```bash
   az extension add --name containerapp --upgrade
   az group create --name rg-aca --location eastus
   az containerapp env create --name cae-demo --resource-group rg-aca --location eastus
   ```
2. Create an app from a public sample image:
   ```bash
   az containerapp create --name web --resource-group rg-aca --environment cae-demo \
     --image mcr.microsoft.com/k8se/quickstart:latest --ingress external --target-port 80 \
     --revision-suffix one
   ```
3. Switch to multiple mode with `az containerapp revision set-mode --name web --resource-group rg-aca --mode multiple`, then create a second revision by changing an environment variable: `az containerapp update --name web --resource-group rg-aca --set-env-vars COLOR=green --revision-suffix two`.
4. Split traffic: `az containerapp ingress traffic set --name web --resource-group rg-aca --revision-weight web--one=50 web--two=50`.
5. Add a label to `web--two` with `az containerapp revision label add --name web --resource-group rg-aca --label staging --revision web--two`, and list the revisions: `az containerapp revision list --name web --resource-group rg-aca -o table`.
6. Clean up: `az group delete --name rg-aca --yes`.

## Exam tips

- Changing the image, an environment variable or a scale rule creates a **new revision**; changing ingress or a secret does not.
- In the exam, "send 10% of traffic to the new version" needs **multiple revision mode** plus `--revision-weight`.
- "Test a revision at its own URL before it gets traffic" points to a **revision label**.
- Secrets are referenced from environment variables with **`secretref:`**; Key Vault secrets use `keyvaultref:` plus an identity.
- Run-to-completion work belongs in a **Container Apps job**, not an app with min replicas 0.

## Key terms

- **Revision**: an immutable snapshot of a container app's template.
- **Revision label**: a name that gives one revision a stable address.
- **secretref**: the prefix that points an environment variable at an app secret.
- **Container Apps job**: a container that runs to completion on demand, on a schedule or on events.
