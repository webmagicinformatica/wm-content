# Lab: Run a container on GKE Autopilot and let it scale on load

**Goal:** see what a managed Kubernetes platform does for you. You create a GKE Autopilot cluster, deploy a sample app with resource requests, expose it with a load balancer, add a Horizontal Pod Autoscaler and put load on it. Autopilot adds pods and the capacity for them without you managing a single node.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 40 minutes, of which about 10 are waiting for the cluster. The GKE free tier gives each billing account a monthly credit that covers the cluster management fee of one Autopilot cluster. You pay for the pods' requested CPU and memory and for the load balancer, a few cents for the time this lab takes. Delete the cluster at the end.

**Before you start:** watch the lesson "Google Kubernetes Engine: Autopilot and Standard, regional and private clusters, node pools". Continue in the project from the first lab. `kubectl` is installed in Cloud Shell.

## Step 1: Create the Autopilot cluster

1. Enable the API and set your region:

   ```bash
   export REGION=us-central1
   gcloud services enable container.googleapis.com
   ```

2. Create the cluster. Autopilot clusters are always regional, so the control plane and pods spread across zones:

   ```bash
   gcloud container clusters create-auto pca-autopilot --location=$REGION
   ```

   This takes about 10 minutes. It ends with a table that shows `pca-autopilot` and the status `RUNNING`, and it writes credentials for `kubectl`.

3. Check that `kubectl` talks to the cluster:

   ```bash
   kubectl get nodes
   ```

   You may see `No resources found` or one or two nodes. Autopilot adds nodes only when pods need them.

## Step 2: Deploy an app with resource requests

On Autopilot you pay for what pods request, so every container should state its CPU and memory.

1. Write the deployment and service:

   ```bash
   cat > hello.yaml <<'EOF'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: hello
   spec:
     replicas: 1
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
           image: us-docker.pkg.dev/google-samples/containers/gke/hello-app:1.0
           ports:
           - containerPort: 8080
           resources:
             requests:
               cpu: 250m
               memory: 512Mi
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
   EOF
   kubectl apply -f hello.yaml
   ```

   You see `deployment.apps/hello created` and `service/hello created`.

2. Watch the pod start. The first pod can take two or three minutes, because Autopilot provisions a node for it:

   ```bash
   kubectl get pods -w
   ```

   When the pod shows `1/1` and `Running`, press Ctrl+C.

3. Get the load balancer's address and call the app:

   ```bash
   kubectl get service hello
   ```

   Repeat until `EXTERNAL-IP` shows an address instead of `<pending>`. Then:

   ```bash
   export APP_IP=$(kubectl get service hello -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
   curl http://$APP_IP
   ```

   The reply says `Hello, world!`, the version `1.0.0` and the pod's hostname.

## Step 3: Add a Horizontal Pod Autoscaler

1. Scale between 1 and 5 pods to keep average CPU near 20% of the request (a low target, because the sample app is very light):

   ```bash
   kubectl autoscale deployment hello --cpu-percent=20 --min=1 --max=5
   kubectl get hpa
   ```

   The `TARGETS` column shows something like `cpu: 1%/20%` after a minute. Until metrics arrive it shows `<unknown>/20%`. If `kubectl` prints a deprecation warning about `--cpu-percent`, the autoscaler is still created; the warning names the newer flag.

2. In a second Cloud Shell tab (select **+**), start a load generator with three pods inside the cluster:

   ```bash
   kubectl create deployment load --image=busybox:1.36 --replicas=3 -- \
     /bin/sh -c "while true; do wget -q -O- http://hello > /dev/null; done"
   ```

   You see `deployment.apps/load created`.

3. Back in the first tab, watch the autoscaler react:

   ```bash
   kubectl get hpa hello -w
   ```

   Within a few minutes, CPU rises above 20% and `REPLICAS` climbs from 1 towards 5. Press Ctrl+C when it has grown.

4. See what Autopilot did underneath:

   ```bash
   kubectl get pods -o wide
   kubectl get nodes
   ```

   There are more pods, and there may be more nodes than before. You didn't create or size any node: that is the Autopilot operating model.

5. Stop the load:

   ```bash
   kubectl delete deployment load
   ```

   Over the next 5 to 10 minutes the autoscaler scales back down to 1 pod. You don't need to wait.

## Step 4: Note the design points

Write down for your notes: Autopilot bills per pod request, so requests are a cost decision; the cluster is regional, so a zone failure doesn't stop it; and you would choose Standard instead if you needed node-level control, such as specific machine types you manage yourself or privileged workloads that Autopilot doesn't allow.

## Check your work

- `gcloud container clusters list` shows `pca-autopilot` with mode Autopilot in `us-central1`.
- `curl http://APP_IP` returns `Hello, world!`.
- `kubectl get hpa hello` showed more than one replica while the load ran.

## Clean up

Delete the service first, so its load balancer is removed, then the cluster:

```bash
kubectl delete -f hello.yaml
kubectl delete deployment load --ignore-not-found
kubectl delete hpa hello
gcloud container clusters delete pca-autopilot --location=$REGION --quiet
rm -f hello.yaml
```

Deleting the cluster takes a few minutes.

## Troubleshooting

- **The pod stays `Pending` for more than five minutes.** Run `kubectl describe pod -l app=hello` and read the events. A quota message means your project has reached a CPU or address quota; request less or try another region.
- **`EXTERNAL-IP` stays `<pending>`.** Wait a few more minutes. If it never appears, check `kubectl describe service hello` for quota errors on forwarding rules or IP addresses.
- **`TARGETS` stays `<unknown>`.** Metrics take a minute or two after the pod starts. The deployment must set a CPU request, which this one does.
- **`kubectl` says it can't connect.** Fetch credentials again with `gcloud container clusters get-credentials pca-autopilot --location=us-central1`.
