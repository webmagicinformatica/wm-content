# Deploying to AKS with manifest files: clusters, ACR integration and kubectl apply

Your team has a container image in Azure Container Registry and a request: run three copies behind a public address, and update them without downtime. Azure Kubernetes Service (AKS) gives you a managed Kubernetes cluster, and a few manifest files describe everything else. This page walks from an empty resource group to a rolling update.

## What AKS manages for you

In AKS, Azure runs the **control plane** (the API server, scheduler and etcd store). You never see those machines. You manage the **node pools**: groups of virtual machines that run your Pods.

- **System node pool**: runs critical cluster Pods such as CoreDNS. Every cluster needs at least one.
- **User node pools**: run your applications. You can add pools with different VM sizes, for example a GPU pool.

| Pricing tier | What it adds |
|---|---|
| **Free** | Managed control plane, no uptime SLA; for learning and tests |
| **Standard** | A financially backed uptime SLA and more control plane capacity; for production |
| **Premium** | Standard plus long-term support for selected Kubernetes versions |

**AKS Automatic** is a more managed way to run AKS: Azure preconfigures node management, scaling, networking and security defaults, so you mostly bring manifests. Check the current documentation for what it includes.

## Create a cluster that can pull from ACR

```bash
az group create --name rg-aks --location eastus
az acr create --resource-group rg-aks --name myregistry --sku Basic
az aks create --resource-group rg-aks --name aks-demo \
  --tier free --node-count 2 --generate-ssh-keys --attach-acr myregistry
az aks get-credentials --resource-group rg-aks --name aks-demo
kubectl get nodes
```

`--attach-acr` assigns the **AcrPull** role on the registry to the cluster's **kubelet identity**, the managed identity the nodes use to pull images. No image pull secret is needed. For an existing cluster, use `az aks update --attach-acr`. `az aks get-credentials` merges the cluster into your kubeconfig file, so `kubectl` talks to it.

## The manifests

A namespace keeps the app's objects together. The Deployment asks for three replicas of an image from the registry, with a fixed tag:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: web, namespace: shop}
spec:
  replicas: 3
  selector: {matchLabels: {app: web}}
  template:
    metadata: {labels: {app: web}}
    spec:
      containers:
      - name: web
        image: myregistry.azurecr.io/web:1.0.0
        ports: [{containerPort: 8000}]
        envFrom: [{configMapRef: {name: web-config}}]
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {memory: 256Mi}
        readinessProbe: {httpGet: {path: /healthz, port: 8000}}
        livenessProbe: {httpGet: {path: /healthz, port: 8000}, initialDelaySeconds: 10}
---
apiVersion: v1
kind: Service
metadata: {name: web, namespace: shop}
spec:
  type: LoadBalancer
  selector: {app: web}
  ports: [{port: 80, targetPort: 8000}]
```

A Service of type **LoadBalancer** makes AKS create a rule on the Azure Load Balancer with a public IP address. Watch for it with `kubectl get service web -n shop --watch` until `EXTERNAL-IP` changes from `<pending>` to an address.

## Configuration and secrets

- A **ConfigMap** holds plain settings. `envFrom` turns every key into an environment variable.
- A **Secret** holds sensitive values, read with `secretKeyRef`. Secret values are only base64-encoded, so never commit them to Git.
- For production, keep secrets in **Azure Key Vault**. The **Azure Key Vault provider for the Secrets Store CSI Driver** (the `azure-keyvault-secrets-provider` add-on) mounts vault secrets as files and can sync them to Kubernetes Secrets.
- **Workload identity** lets a Pod use a Microsoft Entra identity through a Kubernetes service account and a federated credential, so the app calls Key Vault or Cosmos DB with no stored key. Turn it on with `az aks update --enable-oidc-issuer --enable-workload-identity`.

## Apply, update, roll back

```bash
kubectl create namespace shop
kubectl apply -f k8s/
kubectl rollout status deployment/web -n shop
```

To release version 1.1.0, change the image tag in the manifest file, then preview and apply:

```bash
kubectl diff -f k8s/deployment.yaml
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/web -n shop
kubectl rollout undo deployment/web -n shop    # if the new version misbehaves
```

The Deployment performs a **rolling update**: it starts new Pods, waits until each passes its readiness probe, then removes old ones. Keeping the file as the source of truth, rather than running `kubectl set image`, means Git always shows what runs.

## Resources, probes and scaling

- **Requests** reserve CPU and memory for scheduling; **limits** cap them. A container over its memory limit is killed.
- A **readiness probe** decides whether a Pod receives traffic. A **liveness probe** restarts a container that stops responding.
- The **cluster autoscaler** adds or removes nodes when Pods can't be scheduled or nodes sit idle: `az aks update --enable-cluster-autoscaler --min-count 1 --max-count 5` on a single-pool cluster.
- The **KEDA add-on** (`az aks update --enable-keda`) scales Deployments on events such as queue length.

## Try it

You need an Azure subscription and Cloud Shell. Nodes, the load balancer and the public IP cost money while they exist; check the current pricing page.

1. Run the cluster commands above, with your own registry name.
2. Import a sample image: `az acr import --name myregistry --source mcr.microsoft.com/azuredocs/aks-helloworld:v1 --image web:1.0.0`.
3. Save the manifests with `containerPort` and `targetPort` set to 80, remove the probes and `envFrom` lines, and apply them.
4. Open the external IP address in a browser.
5. Change the replica count to 4, run `kubectl diff`, then apply.
6. Clean up: `az group delete --name rg-aks --yes --no-wait`.

## Exam tips

- "Let AKS pull from ACR with no secrets" points to `--attach-acr`, which grants **AcrPull** to the kubelet identity.
- A public address for a Deployment comes from a Service of type **LoadBalancer**.
- Update by changing the image tag in the manifest and running `kubectl apply`; undo with `kubectl rollout undo`.
- A readiness probe controls traffic; a liveness probe controls restarts.
- Secrets from Key Vault in AKS use the Secrets Store CSI Driver provider, often with workload identity.

## Key terms

- **Kubelet identity**: the managed identity AKS nodes use to pull images.
- **Node pool**: a group of nodes with the same VM size and configuration.
- **Rolling update**: replacing Pods gradually so the app stays available.
- **Workload identity**: a way for Pods to use Microsoft Entra identities without secrets.
