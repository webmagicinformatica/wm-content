# Securing AKS clusters: Microsoft Entra ID and Azure RBAC, private clusters, network policies, workload identity and Azure Policy

A team asks for an Azure Kubernetes Service (AKS) cluster for a payments service. Out of the box, the API server has a public endpoint, any pod can talk to any other pod, and the first developer will probably put a database password in a Kubernetes secret. Securing AKS means adding controls in layers: who can reach and use the API server, how pods talk, how workloads get secrets, what may be deployed, and how nodes stay patched.

## Layer 1: who can use the API server

- **Microsoft Entra ID integration** makes users sign in to the cluster with their Entra accounts.
- For authorization, choose **Azure RBAC for Kubernetes authorization** (built-in roles such as Azure Kubernetes Service RBAC Reader, Writer, Admin and Cluster Admin, assigned at cluster or namespace scope), or **Kubernetes RBAC** with Role and RoleBinding objects that reference Entra groups.
- **Disable local accounts** so the static cluster-admin certificate (`az aks get-credentials --admin`) can't be used. Every action then traces back to an Entra identity.

## Layer 2: where the API server can be reached

| Option | Effect |
|---|---|
| **Private cluster** | The API server has only a private IP, reached through a private endpoint in your VNet |
| **API Server VNet Integration** | The API server is projected into a delegated subnet in your VNet; node-to-API traffic stays private; works for public or private clusters |
| **Authorized IP ranges** | A public API server that only accepts listed source ranges |

Private clusters need private DNS and a way in, such as a jump box, Azure Bastion, a VPN or `az aks command invoke`. API Server VNet Integration is generally available and is preconfigured on AKS Automatic clusters.

## Layer 3: pod-to-pod traffic

By default, every pod can talk to every other pod. **Kubernetes network policies** restrict that with rules on labels, namespaces and ports. AKS supports three engines:

- **Cilium**, with **Azure CNI powered by Cilium**: the recommended engine, eBPF-based, with extra features such as FQDN filtering and Layer 7 policy.
- **Azure Network Policy Manager (NPM)**: retired on Windows nodes on 30 September 2026, and retiring on Linux nodes on 30 September 2028. Migrate to Cilium.
- **Calico**: supported for standard Kubernetes network policies, including Windows node pools.

For egress, send outbound traffic through **Azure Firewall** with a user-defined route (outbound type `userDefinedRouting`), and allow only the required FQDNs.

## Layer 4: workload identity and secrets

**Microsoft Entra Workload ID** lets a pod get Entra tokens without any secret: the cluster's **OIDC issuer** issues a token for the pod's Kubernetes service account, and a **federated identity credential** on a managed identity trusts that service account. The pod then calls Azure Key Vault, Storage or SQL as that managed identity. Pod-managed identity is retired, so use workload identity.

The **Azure Key Vault provider for Secrets Store CSI Driver** (add-on `azure-keyvault-secrets-provider`) mounts Key Vault secrets into pods as files, optionally synced to Kubernetes secrets, using workload identity to authenticate.

## Layer 5: what may be deployed

**Azure Policy for AKS** extends the open-source **Gatekeeper** admission controller. Assign built-in initiatives such as **Kubernetes cluster pod security baseline standards for Linux-based workloads** or the **restricted** standards, in audit or deny.

**Deployment safeguards** package a set of best-practice policies (resource requests, no `latest` tag, probes) at **Warn** or **Enforce** level, and can turn on **Pod Security Standards** at Baseline or Restricted. They need the Azure Policy add-on. On AKS Automatic they're on by default in Enforce mode with baseline Pod Security Standards.

## Layer 6: the nodes

- **Auto-upgrade channels** keep Kubernetes current (`patch`, `stable`, `rapid`, `node-image`), and the **node OS upgrade channel** (`SecurityPatch` or `NodeImage`) keeps the node OS patched.
- Use **Azure Linux** as a small, hardened node OS.
- Avoid SSH to nodes; AKS can disable SSH access on node pools (check the current documentation).
- **Image Cleaner** removes unused, vulnerable images from nodes.
- Run the **Defender for Containers** sensor for runtime threat detection, and **Container insights** for monitoring and logs.

## Worked example

Contoso builds its payments cluster with three commands:

```bash
az aks create -g rg-payments -n aks-payments \
  --enable-aad --enable-azure-rbac --disable-local-accounts \
  --enable-private-cluster --network-plugin azure \
  --network-plugin-mode overlay --network-dataplane cilium \
  --network-policy cilium --enable-oidc-issuer \
  --enable-workload-identity --no-ssh-key

az aks enable-addons -g rg-payments -n aks-payments \
  --addons azure-keyvault-secrets-provider,azure-policy

az aks update -g rg-payments -n aks-payments \
  --auto-upgrade-channel stable --node-os-upgrade-channel NodeImage \
  --enable-image-cleaner
```

Then:

1. Assign the Entra group `payments-devs` the **Azure Kubernetes Service RBAC Writer** role on the `payments` namespace.
2. Apply a network policy that lets only `app=frontend` pods reach `app=api` on port 8080.
3. Create a managed identity with a federated credential for the `payments/api` service account, and give it **Key Vault Secrets User** on the vault.
4. Turn on deployment safeguards: `az aks safeguards create -g rg-payments -n aks-payments --level Enforce`.

## Try it

1. Create a small test cluster with `--enable-aad --enable-azure-rbac --disable-local-accounts --network-dataplane cilium --network-policy cilium --network-plugin azure --network-plugin-mode overlay` (cluster nodes cost money; check the current pricing page).
2. Try `az aks get-credentials --admin` and see it refused.
3. Deploy two pods, apply a deny-all network policy, and confirm they can't connect.
4. Clean up: delete the resource group.

## Exam tips

- Every action traced to a user: **Entra ID + Azure RBAC + disable local accounts**.
- No public API endpoint: **private cluster**; public but restricted: **authorized IP ranges**.
- Secretless access from pods to Azure: **workload identity** with a federated credential.
- Pod security rules at admission: **Azure Policy for AKS** (Gatekeeper) or deployment safeguards.
- Azure NPM is retiring; use **Cilium** network policies.

## Key terms

- **Federated identity credential**: trust between a managed identity and an external token issuer, here the cluster's OIDC issuer.
- **Gatekeeper**: the policy admission controller used by Azure Policy for AKS.
- **Network policy**: Kubernetes rules for pod-to-pod traffic.
