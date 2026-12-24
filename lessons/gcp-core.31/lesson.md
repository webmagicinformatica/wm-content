# Running apps on GKE: Artifact Registry, Services, Pod autoscaling and Workload Identity Federation for GKE

You have a container image in Artifact Registry and a GKE cluster ready. Now the app has to run as Pods, get a public address, grow when traffic rises, and read files from a Cloud Storage bucket. The last part is where many teams go wrong, by copying a service account key into a Kubernetes Secret. GKE has a better way.

## Pulling images from Artifact Registry

GKE nodes can pull images from **Artifact Registry** repositories in the **same project** by default, as long as the nodes' service account keeps its default roles; if pulls fail, grant it **Artifact Registry Reader**. If the repository is in another project, grant the **nodes' service account** the **Artifact Registry Reader** role on that repository. Use the full image path, such as `us-central1-docker.pkg.dev/my-project/apps/hello:v1`.

## Deploying with a manifest

A **Deployment** describes the Pods you want: the image, how many **replicas**, and the **resource requests** each Pod needs.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: shop
spec:
  replicas: 2
  selector:
    matchLabels: {app: web}
  template:
    metadata:
      labels: {app: web}
    spec:
      serviceAccountName: web-ksa
      containers:
      - name: web
        image: us-central1-docker.pkg.dev/my-project/apps/hello:v1
        ports:
        - containerPort: 8080
        resources:
          requests: {cpu: 250m, memory: 256Mi}
```

Apply it with `kubectl apply -f deployment.yaml`, then check with `kubectl get pods -n shop` and `kubectl get nodes`. The console's **Kubernetes Engine > Workloads** pages show the same Deployments and Pods, with their events and logs.

## Exposing the app

- A **Service** of type **LoadBalancer** gets an external IP address from a **passthrough Network Load Balancer**. It passes TCP or UDP traffic straight to your Pods. Simple and quick.
- The **GKE Gateway controller** (using the Kubernetes **Gateway API**) or an **Ingress** creates an **Application Load Balancer**, which understands HTTP: path- and host-based routing, TLS certificates, and integration with Cloud Armor. The Gateway API can also **split traffic** between versions by weight.

## Scaling Pods and nodes

- The **HorizontalPodAutoscaler (HPA)** adds or removes Pod replicas to keep a metric near a target, such as 60% CPU use, or a custom metric such as requests per second.
- The **VerticalPodAutoscaler (VPA)** recommends, or applies, better CPU and memory requests based on actual use.
- When new Pods don't fit, the **cluster autoscaler** (Standard) or **Autopilot** adds nodes.

In **Autopilot**, set resource requests carefully, because **requests are what you pay for**. Requests that are too high waste money; too low, and Pods may be slow or evicted.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web
  namespace: shop
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: web}
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target: {type: Utilization, averageUtilization: 60}
```

## Workload Identity Federation for GKE

Pods often need to call Google Cloud APIs, for example to read a bucket. **Workload Identity Federation for GKE** (formerly Workload Identity) lets a **Kubernetes service account** act as an identity that IAM understands. It is like a staff badge that works in both buildings: the Kubernetes one and the Google Cloud one.

- Grant IAM roles **directly** to the Kubernetes service account, using its **principal identifier**, which names the project's workload identity pool, the namespace and the service account.
- Or link the Kubernetes service account to an **IAM service account** and let it impersonate that account.

Either way, there are **no keys** to download, store in Secrets or rotate. It is enabled by default on Autopilot clusters and can be enabled on Standard clusters.

```bash
gcloud storage buckets add-iam-policy-binding gs://example-data-2731 \
    --role=roles/storage.objectViewer \
    --member=principal://iam.googleapis.com/projects/123456789012/locations/global/workloadIdentityPools/my-project.svc.id.goog/subject/ns/shop/sa/web-ksa
```

Here `123456789012` is the project number and `my-project` the project ID.

## Also built in

- **StatefulSets** give Pods stable names and their own persistent disks through the **Compute Engine Persistent Disk CSI driver**, for stateful apps.
- **Observability**: container logs go to **Cloud Logging**, and **Managed Service for Prometheus** collects metrics, without extra setup.

## Worked example

```bash
kubectl create namespace shop
kubectl create serviceaccount web-ksa -n shop
kubectl apply -f deployment.yaml
kubectl expose deployment web -n shop --type=LoadBalancer --port=80 --target-port=8080
kubectl get service web -n shop
kubectl apply -f hpa.yaml
kubectl get hpa -n shop
```

The Service's `EXTERNAL-IP` appears after a minute or two. Under load, `kubectl get hpa` shows CPU rising and replicas growing towards ten. The Pods read the bucket as `web-ksa`, with the IAM binding above and no key.

## Try it

1. On a test cluster, create the namespace and service account above, and apply the Deployment with Google's sample image `us-docker.pkg.dev/google-samples/containers/gke/hello-app:1.0` (it listens on port 8080).
2. Expose it with a LoadBalancer Service and open the external IP in a browser.
3. Apply the HPA and watch it with `kubectl get hpa -n shop --watch`.
4. Clean up: `kubectl delete namespace shop` (this deletes the Service and its load balancer), then delete the cluster if you created it for this.

## Exam tips

- Pods calling Google Cloud APIs without keys: Workload Identity Federation for GKE.
- A Service of type LoadBalancer creates a passthrough Network Load Balancer; HTTP routing needs Gateway or Ingress and an Application Load Balancer.
- Scale Pods with the HPA; add nodes with the cluster autoscaler or Autopilot.
- Pulling from another project's repository: grant Artifact Registry Reader to the nodes' service account.

## Key terms

- **Deployment**: a desired set of identical Pods.
- **Service**: a stable address for a set of Pods.
- **HPA**: scales replicas on metrics.
- **Kubernetes service account**: a Pod's identity inside the cluster.
- **Principal identifier**: how IAM names a Kubernetes service account.
