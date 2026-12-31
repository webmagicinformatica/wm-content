# Lab: A namespace with a quota, defaults and a custom resource

**Goal:** give a team's namespace a resource budget, see how the budget blocks Pods that don't declare resources, fix that with namespace defaults, hit the budget on purpose and read the error, then extend the API with a CustomResourceDefinition and create an object of the new kind.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab11 && cd ~/ckad/lab11
```

## Step 1: A namespace with a ResourceQuota

```bash
k create namespace team-a
k config set-context --current --namespace=team-a
k create quota team-quota --hard=requests.cpu=1,requests.memory=1Gi,limits.memory=2Gi,pods=5
k describe quota team-quota
```

The table shows four resources, each with `Used` 0 and the `Hard` value you set. From now on, every Pod in `team-a` must declare the resources the quota tracks: CPU and memory requests, and a memory limit.

## Step 2: A Deployment with no resources, then a LimitRange

1. Create a Deployment without any resources:

   ```bash
   k create deployment api --image=nginx:1.27 --replicas=2
   k get deploy api
   k get pods
   ```

   The Deployment shows `0/2` and there are no Pods at all. Nothing is Pending, because the Pods were never created. Find out why from the ReplicaSet, which is the object that tries to create them:

   ```bash
   k describe rs -l app=api | tail -5
   ```

   The `FailedCreate` events say the Pods are forbidden by `team-quota` because they must specify `limits.memory`, `requests.cpu` and `requests.memory`.

2. Add defaults for the namespace. Save as `limitrange.yaml`:

   ```yaml
   apiVersion: v1
   kind: LimitRange
   metadata:
     name: defaults
   spec:
     limits:
     - type: Container
       defaultRequest:
         cpu: 100m
         memory: 128Mi
       default:
         cpu: 200m
         memory: 256Mi
   ```

   `defaultRequest` fills in requests and `default` fills in limits for any container that doesn't set its own. A LimitRange only acts when a Pod is created; it never changes Pods that already exist.

   ```bash
   k apply -f limitrange.yaml
   k get pods -w
   ```

   The ReplicaSet retries with a growing delay, so the two Pods appear within a minute or so and reach `Running`. Press Ctrl+C. (To skip the wait, run `k rollout restart deployment/api`.) See what was injected:

   ```bash
   k get pod -l app=api -o jsonpath='{.items[0].spec.containers[0].resources}{"\n"}'
   ```

   It prints limits of `200m` CPU and `256Mi` memory and requests of `100m` and `128Mi`.

## Step 3: Scale until the quota stops you

Each Pod now asks for 100m CPU and 128Mi memory, with a 256Mi memory limit. Work out which limit you hit first: 5 Pods is the smallest budget (memory requests would allow 8).

```bash
k scale deployment api --replicas=8
sleep 10
k get deploy api
k describe rs -l app=api | grep -i exceeded | tail -2
k describe quota team-quota
```

- The Deployment shows `5/8`.
- The ReplicaSet event reads `exceeded quota: team-quota, requested: pods=1, used: pods=5, limited: pods=5`.
- The quota shows `pods 5/5`, `requests.cpu 500m/1`, `requests.memory 640Mi/1Gi` and `limits.memory 1280Mi/2Gi`: every used value at or under its hard value.

## Step 4: A custom resource

1. Save the CronTab CustomResourceDefinition (the example from the Kubernetes documentation) as `crd.yaml`:

   ```yaml
   apiVersion: apiextensions.k8s.io/v1
   kind: CustomResourceDefinition
   metadata:
     name: crontabs.stable.example.com
   spec:
     group: stable.example.com
     scope: Namespaced
     names:
       plural: crontabs
       singular: crontab
       kind: CronTab
       shortNames:
       - ct
     versions:
     - name: v1
       served: true
       storage: true
       schema:
         openAPIV3Schema:
           type: object
           properties:
             spec:
               type: object
               properties:
                 cronSpec:
                   type: string
                 image:
                   type: string
                 replicas:
                   type: integer
   ```

   ```bash
   k apply -f crd.yaml
   ```

2. Find the new type the way you would find any unfamiliar resource on the exam:

   ```bash
   sleep 10
   k api-resources --api-group=stable.example.com
   k explain crontab.spec
   ```

   `api-resources` lists `crontabs` with the short name `ct`, the API version `stable.example.com/v1`, `NAMESPACED true` and kind `CronTab`. `explain` lists the fields `cronSpec`, `image` and `replicas` with their types, read from the schema.

3. Create an object. Save as `crontab.yaml`:

   ```yaml
   apiVersion: stable.example.com/v1
   kind: CronTab
   metadata:
     name: nightly-backup
   spec:
     cronSpec: "0 2 * * *"
     image: example.com/backup:1.0
     replicas: 1
   ```

   ```bash
   k apply -f crontab.yaml
   k get crontabs
   k get ct nightly-backup -o yaml | grep -A3 '^spec'
   ```

   `nightly-backup` is listed. The API server stores and validates it, but nothing acts on it: running work from a CronTab would need a controller, which is what an operator provides.

## Check your work

- `k describe quota team-quota` shows every used value at or under its hard value.
- `k describe rs -l app=api` shows the `exceeded quota` event.
- `k get crontabs` lists `nightly-backup`.

## Clean up

```bash
k delete namespace team-a
k delete crd crontabs.stable.example.com
k config set-context --current --namespace=default
```

The CRD is cluster-scoped, so deleting the namespace does not remove it; deleting the CRD also deletes every CronTab object. Keep the `ckad` cluster for the next lab.
