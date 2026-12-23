# Azure Container Registry: SKUs, pushing images, tasks and access

Your team has packaged a web app as a container image. It works on a laptop, but Azure Container Instances and Azure Container Apps need somewhere to pull it from, and you don't want it on a public registry. **Azure Container Registry** is a private registry in your subscription for container images and other **OCI artifacts**, such as Helm charts.

## The registry and its login server

When you create a registry, its name must be globally unique, and Azure gives it a **login server**: `<name>.azurecr.io`, for example `myregistry.azurecr.io`. Images are stored in **repositories**, and each image has one or more **tags**, such as `myregistry.azurecr.io/web:v1`.

## SKUs

| SKU | Good for | Notable features |
|---|---|---|
| **Basic** | Learning and small projects | Same core features, lowest included storage and throughput |
| **Standard** | Most production workloads | More included storage and throughput |
| **Premium** | Large or global workloads | **Geo-replication** (copies of the registry in several regions), **private endpoints** (reach it only from your virtual networks), the highest throughput and advanced features |

You can change the SKU later. Check the current pricing page for included storage and costs.

## Pushing images

There are two common ways to get an image into the registry.

**From a machine with Docker:**

```bash
az acr login --name myregistry
docker tag web:v1 myregistry.azurecr.io/web:v1
docker push myregistry.azurecr.io/web:v1
```

**In the cloud with ACR Tasks**, with no local Docker needed:

```bash
az acr build --registry myregistry --image web:v1 .
```

The tag must start with the login server, so Docker knows which registry to push to.

`az acr build` uploads your source folder (with its Dockerfile), builds the image in Azure and pushes it to the registry. **ACR Tasks** can also run builds automatically, for example when code is committed or a base image is updated.

## Access

| Method | Use it for |
|---|---|
| **Microsoft Entra identities with Azure roles** | People and pipelines: **AcrPull** to pull, **AcrPush** to push and pull |
| **Managed identities** | Azure services such as Container Apps and Container Instances pulling images |
| **Repository-scoped tokens** | Limited access to specific repositories, for example for an external system |
| **Admin user** | Quick tests only; **disabled by default** |

The admin user is a single shared user name and password with full push and pull rights, so it can't be tied to a person or limited. Leave it off and use identities and roles instead; if you turn it on for a test, turn it off again afterwards.

## Managing images

- List repositories: `az acr repository list --name myregistry -o table`.
- List tags: `az acr repository show-tags --name myregistry --repository web -o table`.
- Delete an image: `az acr repository delete --name myregistry --image web:v1`.
- **Purge** old images on a schedule with the `acr purge` command in an ACR task.
- A **retention policy** for untagged manifests (Premium, in preview; check the current documentation) deletes them automatically after a number of days.

## Worked example

A developer builds the web app with `az acr build --registry myregistry --image web:v1 .`. The image lands in `myregistry.azurecr.io/web:v1`. Azure Container Instances and Azure Container Apps each run with a **managed identity** that holds the **AcrPull** role on the registry, so they pull the image without any password. The pipeline that builds new versions has **AcrPush**. The admin user stays disabled.

## Try it

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create a registry (the name must be globally unique): `az acr create --resource-group rg-az104-labs --name acrcontoso$RANDOM --sku Basic` and note the name it shows.
3. Make a folder with a one-line Dockerfile: `echo "FROM mcr.microsoft.com/azuredocs/aci-helloworld" > Dockerfile`.
4. Build in the cloud: `az acr build --registry <your-registry> --image hello:v1 .`. (ACR Tasks doesn't run on free-trial, student or credit-only subscriptions; there, use `az acr import --name <your-registry> --source mcr.microsoft.com/azuredocs/aci-helloworld:latest --image hello:v1` instead.)
5. Check it: `az acr repository show-tags --name <your-registry> --repository hello -o table`.
6. Check that the admin user is off: `az acr show --name <your-registry> --query adminUserEnabled`.
7. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Geo-replication and private endpoints need the **Premium** SKU.
- `az acr build` builds in Azure with ACR Tasks; no local Docker is needed.
- Give pulling services **AcrPull** through a managed identity; give pipelines **AcrPush**.
- The admin user is disabled by default and is for quick tests only.

## Key terms

- **Login server**: the registry's address, `<name>.azurecr.io`.
- **Repository**: a group of images with the same name and different tags.
- **Tag**: a label for an image version, such as `v1`.
- **ACR Tasks**: builds and maintenance jobs that run in the registry.
- **AcrPull / AcrPush**: Azure roles to pull, or push and pull, images.
