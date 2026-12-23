# Lab: Pods, labels and namespaces the exam way

**Goal:** create Pods the fast way and the generated-YAML way, find them with label selectors, change labels and annotations with single commands, and replace a Pod whose image you need to change.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 15 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1, with the `k` alias and the `$do` and `$now` variables loaded (`echo $do` prints `--dry-run=client -o yaml`).

## Step 1: A namespace and a Pod from one command

1. Create the namespace, make it the default and work in a fresh folder:

   ```bash
   mkdir -p ~/ckad/lab02 && cd ~/ckad/lab02
   k create namespace team-a
   k config set-context --current --namespace=team-a
   ```

2. Run the Pod `web` with its labels and port in one command:

   ```bash
   k run web --image=nginx:1.27 --labels=app=web,tier=frontend --port=80
   k get pod web --show-labels
   ```

   After a few seconds the Pod is `Running` and the LABELS column shows `app=web,tier=frontend`. `--port` only declares `containerPort: 80` in the Pod spec; it does not open anything by itself.

## Step 2: A Pod from generated YAML with an annotation

1. Generate the YAML for `api` instead of creating it:

   ```bash
   k run api --image=nginx:1.27 --labels=app=api $do > api.yaml
   ```

2. Open `api.yaml` in vim and add an `annotations` block under `metadata`, at the same indent as `labels`. The finished file looks like this (you can also paste it over the generated one):

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     labels:
       app: api
     annotations:
       owner: team-a
     name: api
   spec:
     containers:
     - image: nginx:1.27
       name: api
       resources: {}
     dnsPolicy: ClusterFirst
     restartPolicy: Always
   status: {}
   ```

   Annotations hold information for people and tools; unlike labels, you cannot select objects by them.

3. Create it and check:

   ```bash
   k apply -f api.yaml
   k get pod api -o jsonpath='{.metadata.annotations.owner}{"\n"}'
   ```

   The second command prints `team-a`.

## Step 3: Select and relabel

1. List Pods by label in three ways:

   ```bash
   k get pods -l app=web
   k get pods -l 'app in (web,api)' --show-labels
   k get pods -l tier --show-labels
   ```

   The first shows only `web`. The second shows both Pods. The third uses an "exists" selector and shows only `web`, the only Pod with a `tier` label.

2. Add `env=dev` to both Pods with one command, then remove `tier` from `web` with the minus form:

   ```bash
   k label pod web api env=dev
   k label pod web tier-
   k get pods --show-labels
   ```

   `web` now shows `app=web,env=dev` and `api` shows `app=api,env=dev`. Both commands print `labeled` or `unlabeled` for each Pod.

## Step 4: Change the image with replace --force

Most of a running Pod's spec cannot be edited. The image is one of the few fields you can change in place, but the exam habit worth practising is the general one: export, edit, replace.

1. Export the live Pod:

   ```bash
   k get pod web -o yaml > web.yaml
   ```

2. Open `web.yaml` in vim, find the line `- image: nginx:1.27` under `spec.containers`, and change it to `- image: nginx:1.28`. Leave the `status` section alone; the API server ignores it.

3. Delete the old Pod and create the new one in a single step:

   ```bash
   k replace --force -f web.yaml
   ```

   You see `pod "web" deleted` followed by `pod/web replaced`. The labels you set in Step 3 come back with it, because they are in the exported file.

4. Watch it start:

   ```bash
   k get pod web -w
   ```

   Press Ctrl+C when it shows `Running`.

## Check your work

```bash
k get pods -n team-a -l env=dev --show-labels
k get pod web -n team-a -o jsonpath='{.spec.containers[0].image}{"\n"}'
k get pod api -n team-a -o jsonpath='{.metadata.annotations.owner}{"\n"}'
```

- The first command lists both `web` and `api`, and `web` has no `tier` label.
- The second prints `nginx:1.28`, the new image.
- The third prints `team-a`.

## Clean up

```bash
kubectl delete namespace team-a
k config set-context --current --namespace=default
```

Deleting the namespace deletes both Pods. Keep the `ckad` cluster and your shell settings for the next lab.
