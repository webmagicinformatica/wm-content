# Securing Azure Container Registry, Container Instances and Container Apps

A team stores its images in a registry that still has the admin user turned on, and the password is pasted into three pipelines and a container app. The registry is open to the internet, and nobody can say whether the image running in production is the one the build produced. Each of these is a separate gap: identity, network and image integrity. This topic closes them for **Azure Container Registry (ACR)** and for two places that run its images, **Azure Container Instances (ACI)** and **Azure Container Apps**.

## Registry identity: no shared passwords

- **Disable the admin user.** It's a single username and password with full push and pull rights, and it can't be scoped or traced to a person. It's off by default on new registries; keep it off.
- Use **Microsoft Entra ID** identities with Azure RBAC. In the classic mode, the roles are **AcrPull**, **AcrPush** and **AcrDelete**.
- For per-repository access, set the registry's role assignment permissions mode to **RBAC Registry + ABAC Repository Permissions** (`--role-assignment-mode rbac-abac`). Then use the ABAC-enabled roles **Container Registry Repository Reader**, **Container Registry Repository Writer** and **Container Registry Repository Contributor**, with conditions on the repository name or prefix. **Container Registry Repository Catalog Lister** lists repositories. In this mode AcrPull, AcrPush and AcrDelete aren't honoured, so assign the new roles before you switch. Microsoft plans to make this mode the default.
- Let workloads pull with a **managed identity**: attach the registry to AKS (`az aks update --attach-acr`), and give Container Apps and ACI an identity with pull rights.

## Registry network

| Control | Notes |
|---|---|
| **Private endpoint** | Premium SKU; clients reach the registry on a private IP |
| **Dedicated data endpoints** | Premium; image layers come from `<registry>.<region>.data.azurecr.io` instead of a wide storage domain, so firewall rules can be tight |
| **Public network access: Disabled** | Only private endpoints work |
| **IP firewall rules** | Premium; allow listed public ranges only |
| **Trusted services** | Lets selected Azure services (such as ACR Tasks or Defender scanning) reach a locked-down registry |

## Image integrity

- **Sign images** with **Notation**, the Notary Project tool, and verify signatures before deployment (for example with Ratify on AKS). Signatures are stored as OCI artifacts next to the image, with keys in Azure Key Vault.
- **Docker Content Trust is deprecated**: it can't be enabled on registries that haven't used it before (from 31 May 2026), and it's removed on 31 March 2028. Move to Notary Project signatures.
- **Defender for Containers** scans images for vulnerabilities after push.
- **Retention policies** remove untagged manifests after a set time. **Soft delete** (preview) lets you restore deleted artifacts for 1 to 90 days; it can't be combined with a retention policy.

## Azure Container Instances

- **Deploy into a virtual network subnet** so the container group has only a private IP.
- Use a **managed identity** to pull images and to call Key Vault, instead of credentials.
- Pass secrets as **secure environment variables** (`secureValue`), which aren't shown in the container's properties, or mount a secret volume.
- **Confidential containers** run in a hardware-based trusted execution environment, with a confidential computing enforcement (CCE) policy that controls what can run; check the current documentation for regions and sizes.

## Azure Container Apps

- **Environment type**: an **internal** environment has only a private IP in your VNet; an **external** one has a public endpoint.
- **Ingress**: restrict callers with **IP restrictions** (allow or deny rules), require **client certificates** (mutual TLS), and keep HTTPS only.
- **Built-in authentication** (Easy Auth) signs users in with Microsoft Entra ID before requests reach your code.
- **Managed identities** for registry pulls, and **Key Vault secret references** so secrets aren't stored in the app.
- With **workload profiles** environments, you can send outbound traffic through a firewall with a **user-defined route** or use a **NAT gateway** for a fixed outbound IP.

## Azure Policy

Built-in definitions include **Container registries should have local admin account disabled**, **Container registries should not allow unrestricted network access**, **Container registries should use private link**, and Container Apps definitions for managed identity and HTTPS-only ingress. Assign them to keep new registries and apps in line.

## Worked example

Contoso locks down `contosoacr` (Premium) and its consumers:

```bash
az acr update -n contosoacr --admin-enabled false \
  --public-network-enabled false --data-endpoint-enabled true

az containerapp registry set -n orders -g rg-apps \
  --server contosoacr.azurecr.io --identity system

az containerapp ingress access-restriction set -n orders -g rg-apps \
  --rule-name office --ip-address 203.0.113.0/24 --action Allow
```

A private endpoint connects the registry to the apps' VNet. The release pipeline signs each image with Notation, and the Container App pulls the signed image over the private endpoint with its system-assigned identity, which has pull rights on the registry. A batch job in ACI runs in a subnet of the same VNet and pulls with a user-assigned identity.

## Try it

1. Create a Basic registry and run `az acr show -n <name> --query adminUserEnabled`; confirm `false`.
2. Create a Container App with a system-assigned identity, give it pull rights on the registry, and use `az containerapp registry set` with `--identity system`.
3. Add an IP restriction and test from an address outside the range.
4. Clean up: delete the resource group.

## Exam tips

- Shared admin credentials on a registry: **disable the admin user**, use Entra ID and managed identities.
- Per-repository permissions: **ABAC mode** with the Container Registry Repository roles; AcrPull isn't honoured there.
- Private endpoints, dedicated data endpoints and IP firewall rules need **Premium**.
- Image signing: **Notation / Notary Project**; Docker Content Trust is deprecated.
- Container Apps with no public endpoint: an **internal environment**.

## Key terms

- **Admin user**: a registry-wide shared credential; keep it disabled.
- **ABAC condition**: a rule on a role assignment, here limiting it to named repositories.
- **Notation**: the Notary Project command-line tool for signing and verifying OCI artifacts.
