# Lab: Rolling update, rollback, blue/green and canary

**Goal:** practise the three release strategies the exam asks about using nothing but Deployments, labels and Services: a controlled rolling update with a rollback, a blue/green switch, and a canary that takes about one request in five.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 25 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab06 && cd ~/ckad/lab06
k create namespace rollout-lab
k config set-context --current --namespace=rollout-lab
```

nginx tells you its version in the `Server` response header, which is how you will see which Pods answered.

## Step 1: A Deployment with a careful rolling-update strategy

1. Generate the Deployment:

   ```bash
   k create deployment web --image=nginx:1.26 --replicas=4 $do > web.yaml
   ```

2. In `web.yaml`, replace the line `strategy: {}` with this block (same indent, under `spec`):

   ```yaml
     strategy:
       type: RollingUpdate
       rollingUpdate:
         maxSurge: 1
         maxUnavailable: 0
   ```

   `maxUnavailable: 0` means no old Pod is removed until a new one is ready; `maxSurge: 1` allows one extra Pod during the update.

3. Apply it and record why this revision exists:

   ```bash
   k apply -f web.yaml
   k annotate deployment web kubernetes.io/change-cause="create with nginx:1.26"
   k rollout status deployment/web
   ```

   The status ends with "successfully rolled out".

## Step 2: Update, break and roll back

1. Update the image and record the cause:

   ```bash
   k set image deployment/web nginx=nginx:1.27
   k annotate deployment web kubernetes.io/change-cause="update to nginx:1.27" --overwrite
   k rollout status deployment/web
   ```

   You see Pods replaced one at a time until all four run 1.27.

2. Roll out a tag that does not exist:

   ```bash
   k set image deployment/web nginx=nginx:1.27-broken
   k annotate deployment web kubernetes.io/change-cause="broken tag" --overwrite
   k rollout status deployment/web --timeout=60s
   k get pods
   ```

   The status command times out. `k get pods` shows four old Pods still `Running` and one new Pod in `ErrImagePull` or `ImagePullBackOff`. Because of `maxUnavailable: 0`, the broken update never took capacity away.

3. Look at the history and go back to revision 2:

   ```bash
   k rollout history deployment/web
   k rollout undo deployment/web --to-revision=2
   k rollout status deployment/web
   k rollout history deployment/web
   ```

   The first history lists revisions 1, 2 and 3 with your three change causes. After the undo, revision 2 is renumbered as revision 4 ("update to nginx:1.27"), so the list shows 1, 3 and 4, and the broken Pod is gone.

## Step 3: Blue/green with a selector switch

Save as `bluegreen.yaml`. The Pods use the label `app: bg` so they never overlap with the `web` Deployment's selector:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-blue
spec:
  replicas: 2
  selector:
    matchLabels: {app: bg, version: blue}
  template:
    metadata:
      labels: {app: bg, version: blue}
    spec:
      containers:
      - name: nginx
        image: nginx:1.26
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-green
spec:
  replicas: 2
  selector:
    matchLabels: {app: bg, version: green}
  template:
    metadata:
      labels: {app: bg, version: green}
    spec:
      containers:
      - name: nginx
        image: nginx:1.27
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector: {app: bg, version: blue}
  ports:
  - port: 80
    targetPort: 80
```

```bash
k apply -f bluegreen.yaml
k run probe --image=busybox:1.37 --restart=Never --rm -it -- sh -c 'wget -S -q -O /dev/null http://web 2>&1 | grep -i server'
```

The answer is `Server: nginx/1.26.x`: blue is live. Green is running too, but receives nothing. Now switch all traffic in one change:

```bash
k patch service web -p '{"spec":{"selector":{"app":"bg","version":"green"}}}'
k run probe --image=busybox:1.37 --restart=Never --rm -it -- sh -c 'wget -S -q -O /dev/null http://web 2>&1 | grep -i server'
```

Now the header says `nginx/1.27.x`. Switching back would be the same patch with `blue`.

## Step 4: A canary behind a shared label

Save as `canary.yaml`. Both Deployments share `app: shop`, which is all the Service selects; `track` tells them apart:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop-stable
spec:
  replicas: 4
  selector:
    matchLabels: {app: shop, track: stable}
  template:
    metadata:
      labels: {app: shop, track: stable}
    spec:
      containers:
      - name: nginx
        image: nginx:1.26
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop-canary
spec:
  replicas: 1
  selector:
    matchLabels: {app: shop, track: canary}
  template:
    metadata:
      labels: {app: shop, track: canary}
    spec:
      containers:
      - name: nginx
        image: nginx:1.27
---
apiVersion: v1
kind: Service
metadata:
  name: shop
spec:
  selector: {app: shop}
  ports:
  - port: 80
    targetPort: 80
```

```bash
k apply -f canary.yaml
k rollout status deployment/shop-stable && k rollout status deployment/shop-canary
k run counter --image=busybox:1.37 --restart=Never --rm -it -- sh -c 'for i in $(seq 1 20); do wget -S -q -O /dev/null http://shop 2>&1 | grep -i server; done | sort | uniq -c'
```

You get two counts, for example `16 Server: nginx/1.26.x` and `4 Server: nginx/1.27.x`. Five Pods sit behind the Service and one is the canary, so about one request in five reaches it; the exact split changes from run to run because each connection picks a Pod at random. To shift more traffic, you change replica counts, not the Service.

## Check your work

```bash
k rollout history deployment/web
k get service web -o jsonpath='{.spec.selector}{"\n"}'
```

- The history shows revisions with their change causes, including the rolled-back revision 4.
- The Service `web` selector includes `"version":"green"`.
- The canary count showed roughly one answer in five from `nginx/1.27`.

## Clean up

```bash
k delete deployment web web-blue web-green shop-stable shop-canary
k delete service web shop
k delete namespace rollout-lab
k config set-context --current --namespace=default
```

Keep the `ckad` cluster for the next lab.
