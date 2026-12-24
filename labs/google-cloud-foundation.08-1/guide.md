# Lab: Deploy your Cloud Run image to a GKE Autopilot cluster and scale it

**Goal**: run the same `hello` image you deployed to Cloud Run on a GKE Autopilot cluster, expose it with a load balancer, and watch a HorizontalPodAutoscaler add Pods under load.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 40 minutes. **This lab costs money while the cluster runs.** Autopilot bills for the resources your Pods request, and the Service creates an external load balancer; expect a few cents to some tens of cents an hour in total. The GKE free tier may cover the cluster management fee for one cluster, so check the current GKE pricing page. Do the clean-up as soon as you finish.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID $REGION` to check your variables.
- You need the image `us-central1-docker.pkg.dev/$PROJECT_ID/apps/hello:v2` from the Cloud Run lab. Check it with `gcloud artifacts docker images list us-central1-docker.pkg.dev/$PROJECT_ID/apps --include-tags`; the `hello` image shows the tags `v1` and `v2`.
- `kubectl` is already installed in Cloud Shell.

## 1. Create the Autopilot cluster

In **Autopilot** mode, Google manages the nodes: you describe Pods, and GKE provisions and scales the machines for them.

1. In the console, open **Kubernetes Engine > Clusters** and choose **Create**. If asked, enable the Kubernetes Engine API.
2. Keep **Autopilot** selected. **Name**: `lab-autopilot`. **Region**: `us-central1`. Leave the other settings at their defaults and choose **Create**.

Or in Cloud Shell:

```bash
gcloud services enable container.googleapis.com
gcloud container clusters create-auto lab-autopilot --region=us-central1
```

Creation takes several minutes. The command ends with a table showing `lab-autopilot`, `us-central1` and `STATUS` `RUNNING`. Then point `kubectl` at the cluster:

```bash
gcloud container clusters get-credentials lab-autopilot --region=us-central1
kubectl get nodes
```

`get-credentials` prints `kubeconfig entry generated for lab-autopilot`. `get nodes` may list a few nodes or none yet; Autopilot adds nodes when Pods need them.

## 2. Write the Deployment and the Service

A **Deployment** keeps a number of identical Pods running. A **Service** of type `LoadBalancer` gives them one external IP address.

```bash
mkdir -p ~/gke && cd ~/gke
cat > hello.yaml <<EOF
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
        image: us-central1-docker.pkg.dev/${PROJECT_ID}/apps/hello:v2
        ports:
        - containerPort: 8080
        resources:
          requests:
            cpu: 100m
            memory: 256Mi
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
grep image: hello.yaml
```

The heredoc fills in your project ID; `grep` shows the full image path with it. The CPU and memory **requests** tell Autopilot what each Pod needs, and what you're billed for. A small CPU request makes the autoscaler easy to see in action; if Autopilot needs a different minimum, it adjusts the request and records the change in an annotation on the Pods. The app listens on port 8080 because no `PORT` variable is set outside Cloud Run.

## 3. Apply and test

```bash
kubectl apply -f hello.yaml
kubectl get pods -w
```

`apply` prints `deployment.apps/hello created` and `service/hello created`. The Pods go from `Pending` (while Autopilot adds capacity) to `ContainerCreating` to `Running`, which can take a few minutes. Press **Ctrl+C** when both show `1/1 Running`.

If a Pod shows `ImagePullBackOff`, the nodes' service account can't read Artifact Registry. Grant the Compute Engine default service account the **Artifact Registry Reader** role, then restart the Deployment:

```bash
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role=roles/artifactregistry.reader
kubectl rollout restart deployment hello
```

If logs or metrics from the nodes are missing too, that account also needs the **Kubernetes Engine Default Node Service Account** role (`roles/container.defaultNodeServiceAccount`).

Now wait for the external IP:

```bash
kubectl get service hello -w
```

`EXTERNAL-IP` shows `<pending>` for a minute or two, then an address. Press **Ctrl+C** and test it:

```bash
EXTERNAL_IP=$(kubectl get service hello -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl http://$EXTERNAL_IP
```

`curl` prints `Hello from Cloud Run, version 2`. It's the same image; only the platform has changed.

## 4. Add an autoscaler and generate load

1. Create a HorizontalPodAutoscaler that keeps average CPU near 50% of the request, with 2 to 5 replicas:

   ```bash
   cat > hpa.yaml <<'EOF'
   apiVersion: autoscaling/v2
   kind: HorizontalPodAutoscaler
   metadata:
     name: hello
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: hello
     minReplicas: 2
     maxReplicas: 5
     metrics:
     - type: Resource
       resource:
         name: cpu
         target:
           type: Utilization
           averageUtilization: 50
   EOF
   kubectl apply -f hpa.yaml
   kubectl get hpa hello
   ```

   It prints `horizontalpodautoscaler.autoscaling/hello created`. The `TARGETS` column shows the current CPU against `50%`; it may say `<unknown>` for the first minute until metrics arrive.
2. Start a short-lived Pod that calls the Service in a loop:

   ```bash
   kubectl run load --image=busybox:1.36 --restart=Never -- \
     /bin/sh -c "while true; do wget -q -O- http://hello > /dev/null; done"
   ```

   It prints `pod/load created`. Inside the cluster, the name `hello` resolves to the Service.
3. Watch the autoscaler:

   ```bash
   kubectl get hpa hello -w
   ```

   Over a few minutes the CPU value climbs above `50%` and `REPLICAS` rises to 3, 4 or 5. New Pods may wait in `Pending` briefly while Autopilot adds nodes. Press **Ctrl+C** when you've seen it scale.
4. Stop the load:

   ```bash
   kubectl delete pod load
   ```

   After about five minutes without load, the autoscaler scales back to 2.

## 5. Look around

```bash
kubectl get nodes
kubectl get pods -o wide
kubectl get services
```

You see the nodes Autopilot created, each Pod with the node it runs on, and the `hello` Service with its external IP.

In the console, open **Kubernetes Engine > Workloads**: the `hello` Deployment is listed with its Pods. Click it to see CPU and memory charts and the autoscaler. **Kubernetes Engine > Gateways, Services & Ingress** shows the `hello` Service and its endpoint.

## Check your work

- `curl http://$EXTERNAL_IP` returns the app's message.
- `kubectl get hpa hello` showed more than 2 replicas while the load Pod ran.

## Clean up

Delete the Service first, so its load balancer is removed, then the cluster:

```bash
kubectl delete service hello
gcloud container clusters delete lab-autopilot --region us-central1
```

Deleting the Service prints `service "hello" deleted`. The cluster delete asks you to confirm (answer `Y`) and takes several minutes. Check nothing is left with `gcloud container clusters list`, which should list no clusters. Keep the `hello` Cloud Run service, the `apps` repository and `~/hello` for the operations section. Keep the lab project for the next lab; the last lab deletes it.
