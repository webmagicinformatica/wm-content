# Lab: Create a kind cluster and tour the control plane

**Goal:** create a three-node Kubernetes cluster with kind, find every control plane component running in it, and use kubectl to explore the API, namespaces and labels.

**Where and cost:** a GitHub Codespace in your browser (or your own computer with Docker). kind runs each Kubernetes node as a Docker container, so you need no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page. About 20 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic command-line skills: `cd`, `ls`, copying and pasting commands.

## 1. Open a Codespace and install the tools

1. If you did the container image lab, open that Codespace from github.com/codespaces and go to step 2. Otherwise, go to github.com/codespaces and select **Explore templates** (or **Templates** in the left menu). Choose **Blank** and select **Use this template**. VS Code opens in the browser after a minute or so. The blank template's image already includes Docker. The default 2-core machine is enough for these labs; creating the cluster just takes a little longer than on a larger machine.
2. If no terminal is open, use **Terminal > New Terminal** from the menu (the three-line icon at the top left). Make the lab folder and check that Docker works:

   ```bash
   mkdir -p kcna-lab && cd kcna-lab
   docker version --format '{{.Server.Version}}'
   ```

   The second command prints a Docker Engine version number. Run every command in these labs from the `kcna-lab` folder.
3. Install kind v0.33.0 and kubectl v1.38.0:

   ```bash
   curl -fsSLo /tmp/kind "https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64"
   curl -fsSLo /tmp/kubectl "https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/kubectl"
   sudo install -m 0755 /tmp/kind /tmp/kubectl /usr/local/bin/
   kind version
   kubectl version --client
   ```

   You see `kind v0.33.0` and `Client Version: v1.38.0`. On your own computer, use the install steps for your system on kind.sigs.k8s.io and kubernetes.io instead.

## 2. Create the cluster

4. Write the cluster configuration:

   ```bash
   cat > kind.yaml <<'YAML'
   kind: Cluster
   apiVersion: kind.x-k8s.io/v1alpha4
   nodes:
     - role: control-plane
     - role: worker
     - role: worker
   YAML
   ```

5. Create the cluster and list its nodes:

   ```bash
   kind create cluster --name kcna --config kind.yaml
   kubectl wait --for=condition=Ready nodes --all --timeout=120s
   kubectl get nodes -o wide
   ```

   Creation takes one to two minutes. You see three nodes, `kcna-control-plane`, `kcna-worker` and `kcna-worker2`, all `Ready`. kind v0.33.0's default node image runs Kubernetes v1.37, so the VERSION column shows v1.37.x; a v1.38 kubectl is within the supported skew of one minor version. The INTERNAL-IP column shows each node's address on the Docker network. `docker ps` shows the three nodes as containers.

## 3. Find the control plane

6. List the system Pods with the node each one runs on:

   ```bash
   kubectl get pods -n kube-system -o wide
   ```

   Match each Pod to its job:

   | Pod | Runs on | Job |
   |---|---|---|
   | `kube-apiserver-kcna-control-plane` | control plane | the front door: every request goes through it |
   | `etcd-kcna-control-plane` | control plane | the key-value store that holds the cluster's state |
   | `kube-scheduler-kcna-control-plane` | control plane | picks a node for each new Pod |
   | `kube-controller-manager-kcna-control-plane` | control plane | runs the controllers that reconcile desired and actual state |
   | `coredns-...` (two) | any node | DNS names for Services and Pods |
   | `kube-proxy-...` (one per node) | every node | programs the node so Service IPs reach Pods |
   | `kindnet-...` (one per node) | every node | kind's CNI plugin: Pod networking between nodes |

   The kubelet and the container runtime (containerd) are not Pods: they run as services inside each node container.

## 4. Explore the API

7. Find short names and scope:

   ```bash
   kubectl api-resources | grep -E '^(pods|deployments|namespaces|nodes) '
   ```

   Pods (`po`) and Deployments (`deploy`, APIVERSION `apps/v1`, that is group `apps`, version `v1`) show `true` in the NAMESPACED column; Namespaces (`ns`) and Nodes (`no`) show `false`, because they belong to the whole cluster.
8. Read a field's documentation straight from the API:

   ```bash
   kubectl explain deployment.spec.replicas
   ```

   It prints the field type (`integer`) and a description: the number of desired Pods, defaulting to 1.

## 5. Namespaces, labels and annotations

9. Create a namespace and make it the default for your current context:

   ```bash
   kubectl create namespace kcna
   kubectl config set-context --current --namespace=kcna
   kubectl config view --minify | grep namespace
   ```

   The last command prints `namespace: kcna`.
10. Write and apply a Pod with two labels and an annotation:

    ```bash
    cat > hello-pod.yaml <<'YAML'
    apiVersion: v1
    kind: Pod
    metadata:
      name: hello
      labels:
        app: hello
        tier: demo
      annotations:
        kcna.example.com/owner: "lab-team"
    spec:
      containers:
        - name: hello
          image: nginx:1.28
    YAML
    kubectl apply -f hello-pod.yaml
    kubectl wait --for=condition=Ready pod/hello --timeout=90s
    kubectl get pods -l app=hello --show-labels
    kubectl get pods -l 'tier in (demo,test)'
    kubectl describe pod hello | grep -A1 Annotations
    ```

    Both selectors return `hello`. Labels are for selecting objects; the annotation is extra information that selectors ignore.

## Check your work

- `kubectl get nodes` shows three `Ready` nodes.
- You can name the job of every Pod in `kube-system`.
- `kubectl get pods -l app=hello` in the `kcna` namespace returns your Pod.

## Clean up

Delete the test Pod and keep the namespace:

```bash
kubectl delete pod hello
```

Keep the cluster for the next lab. Stop the Codespace when you take a break (**Codespaces** page, **...** next to it, **Stop codespace**). When you come back, start the kind node containers again with `docker start kcna-control-plane kcna-worker kcna-worker2`. If the nodes don't come back `Ready` within a couple of minutes, recreate the cluster: `kind delete cluster --name kcna`, then `kind create cluster --name kcna --config kind.yaml`, `kubectl create namespace kcna` and `kubectl config set-context --current --namespace=kcna`. In later labs, also run `kubectl apply -f web.yaml` and `kubectl expose deployment web --port=80` where a lab expects them.
