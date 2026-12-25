# Lab: Deploy from Git with Argo CD and watch it undo drift

**Goal:** install Argo CD, point an `Application` at a public Git repository, let Argo CD sync it into the cluster, then change the live state by hand and watch GitOps reconcile it back to what Git says.

**Where and cost:** your Codespace and the `kcna` kind cluster. The app comes from the public Argo CD example repository on GitHub. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "GitOps principles" and "GitOps tools compared: Argo CD and Flux" first.

## 1. Install Argo CD

1. Install the non-HA Argo CD manifest into its own namespace, as the Argo CD Getting Started guide shows (if the guide shows different flags today, use the guide's version):

   ```bash
   kubectl create namespace argocd
   kubectl apply -n argocd --server-side --force-conflicts \
     -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
   kubectl wait --for=condition=Ready pods --all -n argocd --timeout=300s
   kubectl get pods -n argocd
   ```

   The apply ends with many `serverside-applied` lines. After a few minutes every Pod is `Running`: the API server, the repo server (which reads Git), the application controller (which compares and syncs), Redis, Dex and the notifications controller and the ApplicationSet controller.

## 2. An Application

2. An `Application` is a custom resource: where the desired state lives in Git, and where it should go in the cluster. This one uses the `guestbook` folder of the public example repository, creates its namespace, and syncs automatically with pruning and self-healing. The finalizer makes Argo CD delete the app's resources when you delete the Application:

   ```bash
   cat > guestbook-app.yaml <<'YAML'
   apiVersion: argoproj.io/v1alpha1
   kind: Application
   metadata:
     name: guestbook
     namespace: argocd
     finalizers:
       - resources-finalizer.argocd.argoproj.io
   spec:
     project: default
     source:
       repoURL: https://github.com/argoproj/argocd-example-apps.git
       targetRevision: HEAD
       path: guestbook
     destination:
       server: https://kubernetes.default.svc
       namespace: guestbook
     syncPolicy:
       automated:
         prune: true
         selfHeal: true
       syncOptions:
         - CreateNamespace=true
   YAML
   kubectl apply -f guestbook-app.yaml
   ```

3. Watch it sync:

   ```bash
   kubectl get applications -n argocd -w
   ```

   Within a minute or two the SYNC STATUS becomes `Synced` and HEALTH `Healthy`. Press **Ctrl+C**, then look at what it created:

   ```bash
   kubectl get deploy,svc -n guestbook
   ```

   You see the `guestbook-ui` Deployment (1 replica) and Service. You never ran `kubectl apply` on them: the controller pulled them from Git.

## 3. Drift and self-healing

4. Change the live state by hand, the way someone might during an incident:

   ```bash
   kubectl -n guestbook scale deployment guestbook-ui --replicas=3
   kubectl -n guestbook get deployment guestbook-ui -w
   ```

   READY briefly heads towards 3, then the Deployment goes back to 1 replica within seconds. Press **Ctrl+C**. Argo CD saw the live state differ from Git and, with `selfHeal: true`, synced it back. Git is the single source of truth; the way to change replicas is a commit to the repository.
5. See the history Argo CD kept:

   ```bash
   kubectl -n argocd get application guestbook -o jsonpath='{.status.sync.revision}{"\n"}'
   kubectl -n argocd get application guestbook -o jsonpath='{range .status.history[*]}{.id} {.revision} {.deployedAt}{"\n"}{end}'
   ```

   The first command prints the Git commit SHA that is deployed. The history lists each sync with the commit it deployed, which is your audit trail.

## 4. The web UI

6. Forward a port to the Argo CD server and read the initial admin password:

   ```bash
   kubectl port-forward svc/argocd-server -n argocd 8080:443 > /tmp/pf-argocd.log 2>&1 &
   kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
   ```

   Argo CD serves HTTPS only. In the Codespace, open the **Ports** tab, right-click port 8080, choose **Change Port Protocol > HTTPS**, then open its browser link (on your own computer, open `https://localhost:8080` and accept the self-signed certificate warning). Sign in as `admin` with the password. Select the **guestbook** tile: you see the tree of Application, Service, Deployment, ReplicaSet and Pod, all green.

## Check your work

- `kubectl get applications -n argocd` shows `guestbook` as `Synced` and `Healthy`.
- Scaling `guestbook-ui` to 3 by hand was undone within seconds.
- The UI shows the guestbook resource tree.

## Clean up

Argo CD is large, so remove it before the next labs:

```bash
kill %1 2>/dev/null
kubectl delete -f guestbook-app.yaml
kubectl get ns guestbook
kubectl delete -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl delete namespace argocd guestbook --ignore-not-found
```

Deleting the Application removes the guestbook Deployment and Service (the finalizer); the empty `guestbook` namespace stays until the last command. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **SYNC STATUS stays `Unknown` or shows `ComparisonError`.** The repo server can't reach GitHub yet. Run `kubectl -n argocd logs deploy/argocd-repo-server | tail` and wait a minute; the Application is retried automatically.
- **`kubectl wait` times out.** Images are still being pulled on a small Codespace. Run `kubectl get pods -n argocd` and wait until all are `Running`.
- **The browser shows too many redirects.** The port is forwarded as HTTP. Change the port's protocol to HTTPS in the **Ports** tab, as in step 6.
- **Deleting the Application hangs.** The finalizer is waiting for the resources to go. If Argo CD was removed first, clear it with `kubectl -n argocd patch application guestbook --type merge -p '{"metadata":{"finalizers":null}}'`.
