# Lab: Add a node pool, autoscale it and scale Pods with an HPA

**Goal:** add a Spot node pool with the cluster autoscaler, place a workload on it, and watch a HorizontalPodAutoscaler add Pods and nodes under load.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 30 minutes. A zonal Standard cluster with a few `e2-medium` nodes costs some cents an hour, plus a load balancer if you add one (this lab doesn't). Delete the cluster at the end.

**Before you start:** use the project and zone from the first lab (`us-central1-a`). The GKE API is enabled from the previous lab; if not, run `gcloud services enable container.googleapis.com`.

## Create the cluster and a Spot pool

1. Create a zonal Standard cluster with one node:

   ```bash
   gcloud container clusters create ace-std --zone=us-central1-a \
     --num-nodes=1 --machine-type=e2-medium
   ```

2. Add a Spot node pool with a label and autoscaling:

   ```bash
   gcloud container node-pools create spot-pool --cluster=ace-std \
     --zone=us-central1-a --machine-type=e2-medium --spot \
     --node-labels=pool=spot --num-nodes=1 \
     --enable-autoscaling --min-nodes=1 --max-nodes=3
   ```

   In the console, open the cluster, then the **Nodes** tab, to see both pools.
3. Get credentials and check the nodes:

   ```bash
   gcloud container clusters get-credentials ace-std --zone=us-central1-a
   kubectl get nodes -L pool
   ```

## Deploy on the Spot pool

4. Deploy the sample app with a node selector and a CPU request, and give it an internal Service:

   ```bash
   cat > web.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
   spec:
     replicas: 1
     selector:
       matchLabels: {app: web}
     template:
       metadata:
         labels: {app: web}
       spec:
         nodeSelector: {pool: spot}
         containers:
         - name: web
           image: us-docker.pkg.dev/google-samples/containers/gke/hello-app:1.0
           ports: [{containerPort: 8080}]
           resources:
             requests: {cpu: 200m}
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: web
   spec:
     selector: {app: web}
     ports: [{port: 80, targetPort: 8080}]
   YAML
   kubectl apply -f web.yaml
   kubectl get pods -o wide
   ```

   The Pod's `NODE` column shows a node from `spot-pool`.

## Add an HPA and generate load

5. Create the autoscaler:

   ```bash
   kubectl autoscale deployment web --cpu=20% --min=1 --max=8
   kubectl get hpa
   ```

   On older kubectl versions, use `--cpu-percent=20` instead of `--cpu=20%`. The target shows `<unknown>/20%` for a minute until metrics arrive. The low target is deliberate: the sample app is very light, so a higher one might never be reached.
6. In a second Cloud Shell tab, start a load generator with four Pods:

   ```bash
   kubectl create deployment load --image=busybox:1.36 --replicas=4 -- \
     /bin/sh -c "while true; do wget -q -O- http://web > /dev/null; done"
   ```

7. Back in the first tab, watch:

   ```bash
   kubectl get hpa,pods -w
   ```

   Replicas rise over a few minutes. Some new Pods may show `Pending` until the cluster autoscaler adds a node; check with `kubectl get nodes -L pool` (press Ctrl+C to stop watching).

## Remove the load

8. Stop the load and watch the replicas fall:

   ```bash
   kubectl delete deployment load
   kubectl get hpa -w
   ```

   The HPA waits about five minutes before scaling down, and the cluster autoscaler removes idle nodes later still.

## Check your work

- `kubectl get hpa` showed replicas rising under load and falling afterwards.
- New Pods ran on `spot-pool` nodes (`kubectl get pods -o wide`).

## Clean up

Delete the cluster, which removes both pools:

```bash
gcloud container clusters delete ace-std --zone=us-central1-a --quiet
```

If you kept `ace-repo` from the previous lab, delete it too: `gcloud artifacts repositories delete ace-repo --location=us-central1 --quiet`.
