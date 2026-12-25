# Lab: Deploy a container from Artifact Registry to a GKE Autopilot cluster

**Goal:** build an image into Artifact Registry, run it on a GKE Autopilot cluster, expose it to the internet and read the cluster's inventory.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. Autopilot bills for the Pods' requests, plus a cluster management fee and a load balancer while they exist (check the current GKE pricing page; free trial credit covers this lab). Delete the cluster at the end.

**Before you start:** use the project and region from the first lab. The examples use `us-central1`; replace `PROJECT_ID` with your project ID.

## Create the cluster

1. Enable the APIs and start the cluster (it takes several minutes, so continue while it runs):

   ```bash
   gcloud services enable container.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com
   gcloud container clusters create-auto ace-autopilot --location=us-central1 --async
   ```

   In the console: **Kubernetes Engine > Clusters > Create**, choose **Autopilot**, name `ace-autopilot`, region `us-central1`.

## Build the image

2. Create a Docker repository:

   ```bash
   gcloud artifacts repositories create ace-repo \
     --repository-format=docker --location=us-central1
   ```

3. Create a small web app and build it with Cloud Build:

   ```bash
   mkdir hello && cd hello
   cat > main.py <<'PY'
   import os, socket
   from http.server import BaseHTTPRequestHandler, HTTPServer
   class H(BaseHTTPRequestHandler):
       def do_GET(self):
           self.send_response(200); self.end_headers()
           self.wfile.write(f"Hello from {socket.gethostname()}\n".encode())
   HTTPServer(("", int(os.environ.get("PORT", 8080))), H).serve_forever()
   PY
   cat > Dockerfile <<'DOCKER'
   FROM python:3.12-slim
   COPY main.py .
   CMD ["python", "main.py"]
   DOCKER
   gcloud builds submit --tag us-central1-docker.pkg.dev/PROJECT_ID/ace-repo/hello:v1
   cd ..
   ```

   If the build fails on permissions, grant `roles/cloudbuild.builds.builder` to `PROJECT_NUMBER-compute@developer.gserviceaccount.com` and run it again: in newer organizations that account no longer gets the Editor role automatically.

   The build ends with `SUCCESS`, and the image appears in **Artifact Registry > ace-repo**. Nodes in the same project can pull it with the default node service account; for a repository in another project you would grant Artifact Registry Reader.

## Connect and deploy

4. When the cluster status is `RUNNING` (`gcloud container clusters list`), get credentials:

   ```bash
   gcloud container clusters get-credentials ace-autopilot --location=us-central1
   kubectl get nodes
   ```

   Autopilot may show few or no nodes until Pods are scheduled.
5. Create the Deployment and Service:

   ```bash
   cat > hello.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: hello
   spec:
     replicas: 2
     selector:
       matchLabels: {app: hello}
     template:
       metadata:
         labels: {app: hello}
       spec:
         containers:
         - name: hello
           image: us-central1-docker.pkg.dev/PROJECT_ID/ace-repo/hello:v1
           ports: [{containerPort: 8080}]
           resources:
             requests: {cpu: 250m, memory: 512Mi}
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: hello
   spec:
     type: LoadBalancer
     selector: {app: hello}
     ports: [{port: 80, targetPort: 8080}]
   YAML
   kubectl apply -f hello.yaml
   ```

## Test it

6. Wait for an external IP, then press Ctrl+C and call it:

   ```bash
   kubectl get service hello -w
   curl http://EXTERNAL_IP
   ```

   The reply is `Hello from hello-xxxx`. Repeat the call to see the other Pod's name.

## Read the inventory

7. Run:

   ```bash
   kubectl get pods,services,deployments
   ```

   Then open **Kubernetes Engine > Workloads** and **Gateways, Services & Ingress** in the console and find the same objects.

## Check your work

- `curl` to the Service's external IP returns the app's reply.
- `kubectl get deploy hello` shows `2/2` ready.

## Clean up

Delete the Service first so the load balancer is removed, then the cluster. If you go straight on to the Workload Identity Federation lab, delete only the Service and keep the cluster: that lab uses it and deletes it at the end.

```bash
kubectl delete service hello
gcloud container clusters delete ace-autopilot --location=us-central1 --quiet
```

Keep `ace-repo` if you'll use your image in the next lab; otherwise delete it with `gcloud artifacts repositories delete ace-repo --location=us-central1 --quiet`.
