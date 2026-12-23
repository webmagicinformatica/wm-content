# Review: cluster architecture, installation, workloads and scheduling

This lesson is a fast pass over two domains: Cluster Architecture, Installation and Configuration (25%) and Workloads and Scheduling (15%). For each task type you'll see the fastest command, or the doc page to open, so you can tick it off in your head. Anything you can't do from memory goes on your gap list.

Together these two domains are 40% of the exam, and most of their tasks are short. That makes them the place to bank points quickly: if a task here takes you more than five or six minutes, it's a sign you need more practice, not a harder task. Use this page as a checklist, not as a first explanation; each item links back to a full lesson earlier in the course.

## Cluster architecture, installation and configuration

### kubeadm: install, join, upgrade

Doc pages: **Installing kubeadm**, **Creating a cluster with kubeadm**, **Upgrading kubeadm clusters** (search "kubeadm upgrade").

```bash
sudo kubeadm init --pod-network-cidr 10.244.0.0/16
sudo kubeadm token create --print-join-command # on the control plane
sudo kubeadm upgrade plan
sudo kubeadm upgrade apply v1.37.1             # first control plane node
sudo kubeadm upgrade node                      # every other node
```

Order for every node: upgrade kubeadm, `upgrade apply` (first control plane node) or `upgrade node`, drain, upgrade kubelet and kubectl, `systemctl daemon-reload`, `systemctl restart kubelet`, uncordon.

Two details cost people points. First, the package repository is per minor version, so an upgrade task starts by switching the repository before kubeadm can see the new version. Second, the exam may ask you to upgrade only the control plane, or only one worker: read which nodes the task names and leave the others alone.

### etcd backup and restore

Read the certificate paths from `/etc/kubernetes/manifests/etcd.yaml`, then:

```bash
sudo etcdctl --endpoints https://127.0.0.1:2379 \
  --cacert /etc/kubernetes/pki/etcd/ca.crt \
  --cert /etc/kubernetes/pki/etcd/server.crt \
  --key /etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/backup/etcd.db
sudo etcdutl snapshot restore /opt/backup/etcd.db --data-dir /var/lib/etcd-restore
```

After a restore, point the etcd manifest's `hostPath` at the new data directory.

The task usually gives you the endpoint and certificate paths, or tells you to find them. If it doesn't, the `--cert-file`, `--key-file` and `--trusted-ca-file` flags in the etcd manifest are the answer. Save the snapshot exactly where the task asks: the grader looks for that file. After a restore, the API server may take a minute to settle; check with `kubectl get pods -A` before moving on.

### RBAC from the command line

```bash
kubectl create serviceaccount deployer -n app
kubectl create role pod-reader --verb get,list,watch --resource pods -n app
kubectl create rolebinding deployer-read --role pod-reader --serviceaccount app:deployer -n app
kubectl create clusterrole node-reader --verb get,list --resource nodes
kubectl auth can-i list pods -n app --as system:serviceaccount:app:deployer
```

`auth can-i` is your proof: run it after every RBAC task.

Watch the difference between a Role and a ClusterRole. A Role and its RoleBinding live in one namespace. A ClusterRole can be bound cluster-wide with a ClusterRoleBinding, or reused in one namespace with a RoleBinding, which is a neat way to grant the same permissions in several namespaces. For a service account, the user name in `--as` is always `system:serviceaccount:<namespace>:<name>`.

### Helm, Kustomize and CRDs

```bash
helm repo add podinfo https://stefanprodan.github.io/podinfo && helm repo update
helm install web podinfo/podinfo -n web --create-namespace --set replicaCount=2
helm upgrade web podinfo/podinfo -n web -f values.yaml
helm list -A
kubectl apply -k overlays/prod
kubectl get crd
kubectl explain <kind>.spec
```

Helm tasks often ask you to install a chart into a given namespace with one value changed, or to find which release is installed and upgrade it. `helm show values <chart>` lists the values you can set. For Kustomize, remember that `kubectl apply -k` takes a folder holding a `kustomization.yaml`, and `kubectl kustomize <folder>` prints the result without applying it, which is a quick way to check your work.

### Certificates, static Pods and admission

- `sudo kubeadm certs check-expiration`, `sudo kubeadm certs renew all`.
- Static Pods: the kubelet's `staticPodPath`, normally `/etc/kubernetes/manifests`.
- Pod Security Admission: `kubectl label ns X pod-security.kubernetes.io/enforce=baseline`.

## Workloads and scheduling

### Deployments and rollouts

```bash
kubectl create deployment web --image nginx:1.27 --replicas 3
kubectl set image deployment/web nginx=nginx:1.28
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
kubectl scale deployment web --replicas 5
```

A rollout task is graded on the final image and replica count, so check both with `kubectl get deploy web -o wide`. If a task asks you to record why a change was made, add an annotation with `kubectl annotate`. A rollout that stalls usually means a bad image name: `kubectl rollout status` waits, and `kubectl describe` on the new Pods shows the pull error.

### ConfigMaps and Secrets

```bash
kubectl create configmap app-config --from-literal LOG_LEVEL=debug
kubectl create secret generic db --from-literal password=example
```

Then use `envFrom` or a volume in the Pod spec (doc page: **Configure a Pod to Use a ConfigMap**).

### Autoscaling, requests and limits

```bash
kubectl autoscale deployment web --cpu=70% --min 2 --max 10
kubectl set resources deployment web --requests cpu=100m,memory=128Mi --limits memory=256Mi
kubectl top pods
```

The HPA needs requests set and the metrics server running.

If `kubectl top` returns an error, the metrics server isn't running or isn't ready yet; the HPA will show `<unknown>` targets for the same reason. Requests matter for scheduling too: a Pod whose requests don't fit on any node stays Pending, and its events say `Insufficient cpu` or `Insufficient memory`.

### Placing Pods

```bash
kubectl label node w1 disk=ssd
kubectl taint node w2 dedicated=gpu:NoSchedule
kubectl taint node w2 dedicated=gpu:NoSchedule-    # remove it
```

Node affinity and tolerations are YAML: copy from **Assigning Pods to Nodes** and **Taints and Tolerations**.

## Generating YAML fast

Almost every object starts from an imperative command:

```bash
kubectl create deployment web --image nginx --dry-run=client -o yaml > web.yaml
```

Edit the file, then `kubectl apply -f web.yaml`.

## Self-test before the exam

Can you, from memory and in under five minutes each:

1. Join a new worker and upgrade a node by one minor version?
2. Back up etcd to a given path and restore it?
3. Give a service account read access to Pods in one namespace, and prove it?
4. Install a Helm chart with a changed value?
5. Roll a Deployment forward and back?
6. Add an HPA, and pin a Pod to a labelled node?

Every "no" goes on your gap list.
