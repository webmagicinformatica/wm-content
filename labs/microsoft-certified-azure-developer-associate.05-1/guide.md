# Lab: Deploy and update an app on AKS from manifest files

**Goal:** create a small AKS cluster that pulls from your Azure Container Registry, deploy an app with a manifest file, find the cause of a failed rollout from events, and roll it back.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash). About 30 minutes. The AKS Free tier has no control-plane charge, but the node (a virtual machine), its disk and the public load balancer IP are billed by the hour. Delete the cluster as soon as you finish.

**Before you start:**

- You need `rg-ai200-labs` and the registry from the ACR Tasks lab with `hello:v2` in it (`ACR=<your registry name>`). If you used the import fallback, you imported `hello:v2` in the App Service lab; after writing the manifest in step 3, run `sed -i 's/8080/80/g' app.yaml` (this changes the container port, the readiness probe and the target port).
- Register the provider once: `az provider register -n Microsoft.ContainerService --wait`
- `kubectl` is already installed in Cloud Shell.

## 1. Create the cluster with the registry attached

```bash
az aks create -g rg-ai200-labs -n aks-ai200 --tier free \
  --node-count 1 --node-vm-size Standard_B2s \
  --attach-acr $ACR --generate-ssh-keys
```

This takes about 5 minutes. `--attach-acr` gives the cluster's kubelet identity the **AcrPull** role on your registry. If `Standard_B2s` isn't available in your region or subscription, choose another small size listed by `az vm list-skus -l eastus --size Standard_B -o table`.

## 2. Connect kubectl

```bash
az aks get-credentials -g rg-ai200-labs -n aks-ai200
kubectl get nodes
```

One node shows `Ready`.

## 3. Write and apply the manifest

```bash
cat > app.yaml <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello
spec:
  replicas: 2
  selector:
    matchLabels:
      app: hello
  template:
    metadata:
      labels:
        app: hello
    spec:
      containers:
      - name: hello
        image: $ACR.azurecr.io/hello:v2
        ports:
        - containerPort: 8080
        readinessProbe:
          httpGet:
            path: /
            port: 8080
        resources:
          requests:
            cpu: 50m
            memory: 64Mi
---
apiVersion: v1
kind: Service
metadata:
  name: hello
spec:
  type: LoadBalancer
  selector:
    app: hello
  ports:
  - port: 80
    targetPort: 8080
YAML
kubectl apply -f app.yaml
kubectl rollout status deployment/hello
```

The heredoc fills in your registry name. `rollout status` waits until both Pods are ready.

## 4. Reach the app

```bash
kubectl get service hello --watch
```

When `EXTERNAL-IP` changes from `<pending>` to an address, press **Ctrl+C** and open `http://<EXTERNAL-IP>`. The page shows the app's greeting.

## 5. Break a rollout and find the cause

Point the Deployment at a tag that doesn't exist:

```bash
sed -i 's/hello:v2/hello:v99/' app.yaml
kubectl apply -f app.yaml
kubectl get pods
```

A new Pod shows `ErrImagePull` and then `ImagePullBackOff`, while the old Pods keep serving traffic. Find the reason:

```bash
kubectl describe pod -l app=hello | grep -A5 -i "failed"
kubectl get events --sort-by=.lastTimestamp | tail -5
```

The events say the image `hello:v99` was not found.

## 6. Roll back

```bash
kubectl rollout undo deployment/hello
kubectl rollout status deployment/hello
kubectl get pods
```

All Pods run `hello:v2` again. Put the file back too, so it matches what runs: `sed -i 's/hello:v99/hello:v2/' app.yaml`

## Check your work

- The app answered on the Service's external IP.
- You saw `ImagePullBackOff` and the "not found" event for `hello:v99`, and `kubectl rollout undo` brought back healthy Pods.

## Clean up

Delete the cluster now; its node and load balancer are billed by the hour:

```bash
az aks delete -g rg-ai200-labs -n aks-ai200 --yes --no-wait
```

AKS also created a node resource group named `MC_rg-ai200-labs_aks-ai200_eastus`; it is deleted with the cluster. Check later with `az group list -o table`.
