# Lab: Audit access: who can do what, who can impersonate whom, and which keys exist

**Goal:** answer the access questions an auditor or a security team asks. You use Cloud Asset Inventory's Policy Analyzer to list who holds a permission on a bucket, find who can act as a service account, search IAM policies for risky roles, and find user-managed service account keys, then remove one.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. Policy Analyzer and IAM policy searches at this scale cost nothing, and the bucket is empty.

**Before you start:** watch the lesson "IAM in practice: reading policies with gcloud and troubleshooting access". Continue in the project from the first lab. Your user account is an Owner of the project. This lab creates a service account key on purpose to find it, then deletes it; never create keys you don't need.

## Step 1: Set up something to audit

```bash
gcloud services enable cloudasset.googleapis.com
export PROJECT_ID=$(gcloud config get-value project)
export BUCKET=${PROJECT_ID}-audit
gcloud storage buckets create gs://$BUCKET --location=us-central1 --uniform-bucket-level-access
gcloud iam service-accounts create batch-runner --display-name="Batch runner"
gcloud iam service-accounts create ci-deployer --display-name="CI deployer"
export RUNNER=batch-runner@${PROJECT_ID}.iam.gserviceaccount.com
export DEPLOYER=ci-deployer@${PROJECT_ID}.iam.gserviceaccount.com
gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
  --member="serviceAccount:${RUNNER}" --role=roles/storage.objectAdmin
gcloud iam service-accounts add-iam-policy-binding $RUNNER \
  --member="serviceAccount:${DEPLOYER}" --role=roles/iam.serviceAccountUser
gcloud iam service-accounts keys create runner-key.json --iam-account=$RUNNER
```

You now have: `batch-runner` with object admin on the bucket, `ci-deployer` allowed to act as `batch-runner`, and a key for `batch-runner`. The key file in Cloud Shell is a live credential: you delete it in step 5.

## Step 2: Who can delete objects in the bucket?

Ask Policy Analyzer for every principal with a given permission on one resource. It reads policies on the resource and everything above it:

```bash
gcloud asset analyze-iam-policy --project=$PROJECT_ID \
  --full-resource-name="//storage.googleapis.com/projects/_/buckets/${BUCKET}" \
  --permissions=storage.objects.delete \
  --format="table(policy.attachedResource.basename(),policy.binding.role,policy.binding.members.flatten())"
```

The result lists `roles/storage.objectAdmin` with `batch-runner`, and the project-level roles that include the permission, such as `roles/owner` with your user. Policy changes can take a few minutes to appear; if `batch-runner` is missing, run it again shortly.

**UI alternative:** **IAM & Admin > Policy Analyzer**, choose **Custom query**, set the resource to the bucket and the permission to `storage.objects.delete`.

## Step 3: Who can act as the service account?

Acting as a service account gives you all its access. Find who has that power:

```bash
gcloud asset analyze-iam-policy --project=$PROJECT_ID \
  --full-resource-name="//iam.googleapis.com/projects/${PROJECT_ID}/serviceAccounts/${RUNNER}" \
  --permissions=iam.serviceAccounts.actAs \
  --format="table(policy.attachedResource.basename(),policy.binding.role,policy.binding.members.flatten())"
```

You see `ci-deployer` through **Service Account User**, and the project's Owners. So anyone who controls `ci-deployer` can effectively delete objects in the bucket. Indirect paths like this are what audits are for.

## Step 4: Search policies for broad roles

Search all IAM policies in the project for basic roles, which are too broad for most uses:

```bash
gcloud asset search-all-iam-policies --scope=projects/$PROJECT_ID \
  --query="policy:(roles/owner OR roles/editor)" \
  --format="table(resource,policy.bindings[].role,policy.bindings[].members.flatten())"
```

The result lists the project with its Owner and Editor members. In a lab project that is your user, and possibly the Compute Engine default service account with Editor. Write down which you would replace with predefined roles.

## Step 5: Find and remove user-managed keys

1. List keys that people created, as opposed to the Google-managed ones every service account has:

   ```bash
   for SA in $(gcloud iam service-accounts list --format="value(email)"); do
     gcloud iam service-accounts keys list --iam-account=$SA --managed-by=user \
       --format="table[no-heading](name.basename(),validAfterTime)" | sed "s|^|$SA  |"
   done
   ```

   One line appears, for `batch-runner`, with the key id and creation time.

2. Delete the key and the file:

   ```bash
   KEY_ID=$(gcloud iam service-accounts keys list --iam-account=$RUNNER --managed-by=user --format="value(name.basename())")
   gcloud iam service-accounts keys delete $KEY_ID --iam-account=$RUNNER --quiet
   rm -f runner-key.json
   ```

   Run the loop in step 5.1 again: nothing is listed.

Write down for your notes what you'd use instead of keys: an attached service account on Google Cloud, Workload Identity Federation outside it, and impersonation for people. An organization can block key creation with the `iam.disableServiceAccountKeyCreation` organization policy.

## Check your work

- Policy Analyzer listed `batch-runner` for `storage.objects.delete` on the bucket.
- It listed `ci-deployer` for `iam.serviceAccounts.actAs` on `batch-runner`.
- No user-managed keys remain.

## Clean up

```bash
gcloud storage rm -r gs://$BUCKET
gcloud iam service-accounts delete $RUNNER --quiet
gcloud iam service-accounts delete $DEPLOYER --quiet
```

## Troubleshooting

- **`PERMISSION_DENIED` from `analyze-iam-policy`.** You need **Cloud Asset Viewer** (Owners have it) and the Cloud Asset API enabled. Wait a minute after enabling it.
- **`Key creation is not allowed on this service account`.** An organization policy blocks keys in your project. That's good practice: skip step 5.2 and read step 5.1's output for other service accounts.
- **The results are empty.** IAM changes take a few minutes to reach Cloud Asset Inventory. Wait and run the query again.
