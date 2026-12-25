# Lab: Let a GKE workload read Cloud Storage with Workload Identity Federation, no keys

**Goal:** give a Pod access to a Google Cloud API the secure way. You grant an IAM role directly to a Kubernetes service account through Workload Identity Federation for GKE, run a Pod that uses it to read a bucket, and show that a Pod with another Kubernetes service account is refused. No service account key is created at any point.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 30 minutes, plus about 10 if you need to create the cluster. The GKE free tier credit covers one Autopilot cluster's management fee; you pay for two small Pods and a tiny bucket for under an hour, a few cents. Delete the cluster at the end.

**Before you start:** watch the lesson "Running apps on GKE: Artifact Registry, Services, Pod autoscaling and Workload Identity Federation for GKE". This lab uses the Autopilot cluster `ace-autopilot` from the previous lab, which has Workload Identity Federation for GKE turned on by default. If you already deleted it, create it again:

```bash
gcloud container clusters create-auto ace-autopilot --location=us-central1
```

## Step 1: Connect to the cluster and create a bucket

```bash
export PROJECT_ID=$(gcloud config get-value project)
export PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
export REGION=us-central1
export BUCKET=${PROJECT_ID}-gke-wif
gcloud container clusters get-credentials ace-autopilot --location=$REGION
gcloud container clusters describe ace-autopilot --location=$REGION \
  --format="value(workloadIdentityConfig.workloadPool)"
```

The last command prints `PROJECT_ID.svc.id.goog`: the cluster's workload identity pool. Each Kubernetes service account in the cluster is an identity in that pool.

Create a bucket with one file:

```bash
gcloud storage buckets create gs://$BUCKET --location=$REGION --uniform-bucket-level-access
echo "hello from Cloud Storage" > note.txt
gcloud storage cp note.txt gs://$BUCKET/
```

## Step 2: Create a namespace and a Kubernetes service account

```bash
kubectl create namespace reports
kubectl create serviceaccount report-reader --namespace=reports
```

You see `namespace/reports created` and `serviceaccount/report-reader created`.

## Step 3: Grant the role to the Kubernetes service account

The principal identifier names the project number, the pool, the namespace and the Kubernetes service account:

```bash
gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
  --role=roles/storage.objectViewer \
  --member="principal://iam.googleapis.com/projects/${PROJECT_NUMBER}/locations/global/workloadIdentityPools/${PROJECT_ID}.svc.id.goog/subject/ns/reports/sa/report-reader"
```

The output shows the bucket policy with the `principal://` member. You granted the role on the bucket, not the project, so this workload can read this bucket only.

## Step 4: Run a Pod as that service account

```bash
cat > reader.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: reader
  namespace: reports
spec:
  serviceAccountName: report-reader
  restartPolicy: Never
  containers:
  - name: gcloud
    image: google/cloud-sdk:slim
    command: ["sleep", "3600"]
    resources:
      requests:
        cpu: 250m
        memory: 512Mi
EOF
kubectl apply -f reader.yaml
kubectl wait --for=condition=Ready pod/reader -n reports --timeout=300s
```

The Pod can take two or three minutes on Autopilot. When it is ready, read the bucket from inside it:

```bash
kubectl exec -n reports reader -- gcloud storage cat gs://$BUCKET/note.txt
kubectl exec -n reports reader -- gcloud auth list
```

The first command prints `hello from Cloud Storage`. The second shows the active account as `PROJECT_ID.svc.id.goog`: the Pod got a short-lived token from the GKE metadata server for its Kubernetes identity.

## Step 5: Show that other workloads are refused

Run the same Pod with the namespace's `default` Kubernetes service account:

```bash
sed -e 's/name: reader$/name: intruder/' -e '/serviceAccountName/d' reader.yaml | kubectl apply -f -
kubectl wait --for=condition=Ready pod/intruder -n reports --timeout=300s
kubectl exec -n reports intruder -- gcloud storage cat gs://$BUCKET/note.txt
```

The read fails with `403` and `does not have storage.objects.get access`. Only `report-reader` in `reports` was granted access.

Write down for your notes why this is better than a key: there is no long-lived secret to leak or rotate, and access is tied to a namespace and service account that cluster RBAC controls.

## Check your work

- The `reader` Pod printed the file's contents.
- The `intruder` Pod got `403`.
- `gcloud storage buckets get-iam-policy gs://BUCKET` shows the `principal://` member with **Storage Object Viewer**.

## Clean up

```bash
kubectl delete namespace reports
gcloud storage rm -r gs://$BUCKET
gcloud container clusters delete ace-autopilot --location=$REGION --quiet
rm -f reader.yaml note.txt
```

Deleting the namespace deletes both Pods and the Kubernetes service account. Keep the Artifact Registry repository `ace-repo` if you plan to reuse it in section 7, or delete it now.

## Troubleshooting

- **`403` from the `reader` Pod too.** IAM changes can take a minute or two. Check the principal string: the project number (not id) after `projects/`, and `ns/reports/sa/report-reader` at the end.
- **The Pod stays `Pending`.** Autopilot is adding capacity. Run `kubectl describe pod reader -n reports` and read the events.
- **`gcloud auth list` shows the Compute Engine default service account.** The cluster doesn't have Workload Identity Federation for GKE. On Standard clusters, turn it on with `--workload-pool=PROJECT_ID.svc.id.goog` and enable the GKE metadata server on the node pool.
