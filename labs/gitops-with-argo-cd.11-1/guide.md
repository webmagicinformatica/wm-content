# Lab: Notifications: tell a webhook when a sync succeeds or fails

**Goal.** Make Argo CD tell someone when things happen. You run a small request catcher in the cluster, configure Argo CD Notifications with a webhook service, a message template and three triggers from the official catalog, and subscribe `podinfo-dev` to them. Then you send a test message, sync a good change and a broken one, and read each notification as it arrives.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. The notifications controller is already part of your Argo CD install, and the request catcher is a public image; no cloud account and no cost. Time: about 25 minutes, including a few minutes of waiting while Argo CD retries a failing sync.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get podinfo-dev | grep -E "Sync Status|Health Status"
kubectl -n argocd get deployment argocd-notifications-controller
```

`podinfo-dev` should be `Synced` and `Healthy`, and the notifications controller `1/1` ready. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Run a request catcher

A **webhook** is an HTTP request that one system sends to another when something happens. To see exactly what Argo CD sends, run an echo server: it accepts any request and writes it to its log. `mendhak/http-https-echo` listens on port 8080; `LOG_WITHOUT_NEWLINE` makes it log each request on one line.

```bash
mkdir -p apps/notify-echo
cat > apps/notify-echo/echo.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: echo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: echo
  template:
    metadata:
      labels:
        app: echo
    spec:
      containers:
        - name: echo
          image: mendhak/http-https-echo:44
          env:
            - name: LOG_WITHOUT_NEWLINE
              value: "true"
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: 5m
              memory: 32Mi
---
apiVersion: v1
kind: Service
metadata:
  name: echo
spec:
  selector:
    app: echo
  ports:
    - name: http
      port: 80
      targetPort: 8080
EOF

cat > clusters/gitops-lab/notify-echo.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: notify-echo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/notify-echo
  destination:
    server: https://kubernetes.default.svc
    namespace: notify-echo
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF

git add apps/notify-echo clusters/gitops-lab/notify-echo.yaml
git commit -m "Add an echo server to catch notifications"
git push
argocd app get root --refresh > /dev/null
sleep 40
argocd app get notify-echo | grep -E "Sync Status|Health Status"
```

The app is `Synced` and `Healthy`. Inside the cluster, the echo server's address is `http://echo.notify-echo.svc.cluster.local`.

## 2. Services, templates and triggers

Argo CD Notifications is configured in the ConfigMap `argocd-notifications-cm`, with three kinds of keys:

| Key | What it defines |
|---|---|
| `service.<type>.<name>` | Where messages go: Slack, email, a webhook and so on |
| `template.<name>` | What a message says, written with Go templates; `.app` is the Application |
| `trigger.<name>` | When to send: a condition on the Application, and which templates to send |

Argo CD publishes a **catalog** of ready-made triggers and templates. Its templates are written for chat services such as Slack, so you'll keep the catalog's three triggers exactly as published and write templates of the same names with a webhook body. Compare with the source if you like:

```bash
curl -fsSL https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/notifications_catalog/install.yaml \
  | grep -A6 -E "^  trigger.on-(sync-succeeded|sync-failed|health-degraded):"
```

Each trigger has a `when` condition and `oncePer: app.status.operationState?.syncResult?.revision`, which sends the message only once per synced commit, however often the condition is checked.

Write the configuration as a file in `platform/argocd/`, next to the user and RBAC files:

```bash
cat > platform/argocd/argocd-notifications-cm.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-notifications-cm
data:
  service.webhook.echo: |
    url: http://echo.notify-echo.svc.cluster.local
    headers:
      - name: Content-Type
        value: application/json
  template.app-sync-succeeded: |
    webhook:
      echo:
        method: POST
        path: /argocd/sync-succeeded
        body: |
          {"event": "sync-succeeded", "app": "{{.app.metadata.name}}", "revision": "{{.app.status.sync.revision}}", "syncStatus": "{{.app.status.sync.status}}", "health": "{{.app.status.health.status}}"}
  template.app-sync-failed: |
    webhook:
      echo:
        method: POST
        path: /argocd/sync-failed
        body: |
          {"event": "sync-failed", "app": "{{.app.metadata.name}}", "revision": "{{.app.status.sync.revision}}", "syncStatus": "{{.app.status.sync.status}}", "phase": "{{.app.status.operationState.phase}}"}
  template.app-health-degraded: |
    webhook:
      echo:
        method: POST
        path: /argocd/health-degraded
        body: |
          {"event": "health-degraded", "app": "{{.app.metadata.name}}", "revision": "{{.app.status.sync.revision}}", "syncStatus": "{{.app.status.sync.status}}", "health": "{{.app.status.health.status}}"}
  trigger.on-sync-succeeded: |
    - description: Application syncing has succeeded
      oncePer: app.status.operationState?.syncResult?.revision
      send:
      - app-sync-succeeded
      when: app.status.operationState != nil and app.status.operationState.phase in ['Succeeded']
  trigger.on-sync-failed: |
    - description: Application syncing has failed
      oncePer: app.status.operationState?.syncResult?.revision
      send:
      - app-sync-failed
      when: app.status.operationState != nil and app.status.operationState.phase in ['Error', 'Failed']
  trigger.on-health-degraded: |
    - description: Application has degraded
      oncePer: app.status.operationState?.syncResult?.revision
      send:
      - app-health-degraded
      when: app.status.health.status == 'Degraded'
EOF
```

- `service.webhook.echo` defines a webhook service called `echo` and the header every request carries.
- Each template has a `webhook.echo` section: the method, a path added to the service URL, and a JSON body with the app's name, the commit it's synced to (`.app.status.sync.revision`), the sync status and the health or operation phase.
- The triggers are the catalog's, unchanged. Their `when` lines use a small expression language on the Application's fields.

Apply it with a merge patch and check what Argo CD now knows:

```bash
kubectl -n argocd patch configmap argocd-notifications-cm --type merge \
  --patch-file platform/argocd/argocd-notifications-cm.yaml
argocd admin notifications trigger get -n argocd
argocd admin notifications template get -n argocd
```

The first table lists `on-health-degraded`, `on-sync-failed` and `on-sync-succeeded` with their templates and conditions; the second lists the three templates with the start of their webhook bodies. The controller reloads the ConfigMap by itself.

## 3. Subscribe podinfo-dev

An app receives notifications when it has a **subscription** annotation: `notifications.argoproj.io/subscribe.<trigger>.<service>: <recipient>`. A webhook has no recipient list (the URL is the destination), so the value is an empty string.

`podinfo-dev` is generated by your `podinfo-envs` ApplicationSet, which would overwrite an annotation added by hand. Add the annotations in the ApplicationSet's `templatePatch`, only for dev. This command inserts the block straight after the `templatePatch: |` line:

```bash
sed -i '/^  templatePatch: |$/r /dev/stdin' clusters/gitops-lab/podinfo-appset.yaml <<'EOF'
    {{- if eq .path.basename "dev" }}
    metadata:
      annotations:
        notifications.argoproj.io/subscribe.on-sync-succeeded.echo: ""
        notifications.argoproj.io/subscribe.on-sync-failed.echo: ""
        notifications.argoproj.io/subscribe.on-health-degraded.echo: ""
    {{- end }}
EOF
sed -n '/templatePatch/,$p' clusters/gitops-lab/podinfo-appset.yaml
```

The `templatePatch` now starts with the `if eq .path.basename "dev"` block, followed by your existing block that turns on automated sync for everything except prod. If you see the new block twice, or not at all, fix the file in the editor before you continue.

```bash
git add platform/argocd/argocd-notifications-cm.yaml clusters/gitops-lab/podinfo-appset.yaml
git commit -m "Notifications: echo webhook, catalog triggers, podinfo-dev subscribed"
git push
argocd app get root --refresh > /dev/null
sleep 30
kubectl -n argocd get application podinfo-dev -o jsonpath='{.metadata.annotations}{"\n"}'
kubectl -n argocd get application podinfo-staging -o jsonpath='{.metadata.annotations}{"\n"}'
```

`podinfo-dev` has the three `subscribe` annotations; `podinfo-staging` has none of them.

## 4. Send a test notification

`argocd admin notifications template notify` renders a template for an app and sends it right away. Run it **inside the notifications controller's pod**: the echo server's address is a cluster DNS name, which the Codespace terminal can't resolve.

```bash
kubectl -n argocd exec deploy/argocd-notifications-controller -- \
  argocd admin notifications template notify app-sync-succeeded podinfo-dev --recipient echo
```

The output shows the request (`POST /argocd/sync-succeeded` with your JSON body) and the response `HTTP/1.1 200 OK`. `--recipient echo` names the service; for a webhook there's no recipient after it. Read the echo server's log:

```bash
kubectl -n notify-echo logs deploy/echo | grep -o '"json":{[^}]*}'
```

You see one line: `"json":{"event":"sync-succeeded","app":"podinfo-dev","revision":"<commit>","syncStatus":"Synced","health":"Healthy"}`. The echo server parsed the body because of the `Content-Type: application/json` header.

## 5. Sync a good change

Change dev's message:

```bash
sed -i 's/value: "Hello from dev"/value: "Hello from dev, with notifications"/' apps/podinfo/overlays/dev/message.yaml
git diff --stat
git commit -am "podinfo-dev: new message"
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 30
argocd app get podinfo-dev | grep -E "Sync Status|Health Status"
kubectl -n notify-echo logs deploy/echo | grep -o '"json":{[^}]*}'
```

If `git diff --stat` shows no change, your message is different: open `apps/podinfo/overlays/dev/message.yaml` and change the `PODINFO_UI_MESSAGE` value by hand. The automated sync runs, and a second line appears in the log: `"event":"sync-succeeded"`, `"app":"podinfo-dev"` and the new commit's revision. Check it against Git:

```bash
git rev-parse HEAD
```

It's the same commit ID. This message came from the controller, not from you.

## 6. Sync a broken change

Push something the API server will reject, a negative replica count:

```bash
sed -i 's/replicas: 1$/replicas: -1/' apps/podinfo/overlays/dev/replicas.yaml
git diff
git commit -am "podinfo-dev: broken replica count"
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 30
argocd app get podinfo-dev --show-operation | grep -E "Sync Status|Health Status|Phase|Message"
```

The app is `OutOfSync`. `--show-operation` adds the current sync operation: its **Phase** is `Running`, and its **Message** contains `spec.replicas: Invalid value: -1: must be greater than or equal to 0`. Automated sync retries a failed sync up to five times, waiting longer each time, so it takes three to four minutes before the operation finally ends `Failed`. That's when the trigger `on-sync-failed` fires. Wait, then look:

```bash
sleep 180
argocd app get podinfo-dev --show-operation | grep -E "Phase"
kubectl -n notify-echo logs deploy/echo | grep -o '"json":{[^}]*}'
```

When the phase is `Failed` (run the two commands again if it's still `Running`), a new line shows `"event":"sync-failed"`, `"app":"podinfo-dev"`, the broken commit's revision and `"phase":"Failed"`. The running pod was never changed, so the app's health stays `Healthy`; that's why `on-health-degraded` didn't fire. It fires when something becomes unhealthy, for example a Rollout that aborts.

## 7. See the notifications history on the app

The controller records what it has sent in an annotation on the app, so it never sends the same notification twice:

```bash
kubectl -n argocd get application podinfo-dev \
  -o jsonpath='{.metadata.annotations.notified\.notifications\.argoproj\.io}{"\n"}'
```

You see one entry per notification: the commit, the trigger (`on-sync-succeeded` or `on-sync-failed`), the service `echo`, and a timestamp. The test from step 4 isn't there, because it didn't come from a trigger.

## Check your work

- The echo server's log shows a `sync-succeeded` line for your good commit and a `sync-failed` line for the broken one, each with `"app":"podinfo-dev"` and the commit's revision.
- `argocd admin notifications trigger get -n argocd` lists the three catalog triggers.
- `podinfo-dev` carries the three `subscribe` annotations and `podinfo-staging` doesn't.

## Clean up

Fix the broken change in Git with a revert:

```bash
git revert --no-edit HEAD
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 20
argocd app get podinfo-dev --show-operation | grep -E "Sync Status|Health Status|Phase"
```

The app is `Synced` and `Healthy` straight away, but the last operation still says `Failed`: the live Deployment already matched the fixed Git, because the broken change was never applied, so there was nothing for automated sync to do. Run one sync to record a successful operation (and receive one more `sync-succeeded` notification):

```bash
argocd app sync podinfo-dev | grep -E "Phase"
```

Keep the echo server, the notifications configuration and the subscription for the next labs. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
