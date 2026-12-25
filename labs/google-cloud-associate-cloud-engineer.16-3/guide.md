# Lab: Control who can attach a service account to a VM, and find the service agents

**Goal:** understand the permission that trips up most deployments: to create a resource that runs as a service account, you need permission to act as that service account. You act as a deployer identity with Compute Instance Admin only, see VM creation refused, grant Service Account User on one runtime service account, and see it succeed. Then you find the Google-managed service agents in your project.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 25 minutes. One `e2-micro` VM for a few minutes costs well under a cent. Delete it at the end.

**Before you start:** watch the lesson "Google-managed service accounts and service agents, and managing who can use a service account". Continue in the project from the first lab, with the Compute Engine API enabled. Your user account is an Owner of the project.

## Step 1: Create a deployer and a runtime service account

```bash
export PROJECT_ID=$(gcloud config get-value project)
export ZONE=us-central1-a
gcloud services enable iamcredentials.googleapis.com
gcloud iam service-accounts create vm-deployer --display-name="Deploys VMs"
gcloud iam service-accounts create web-runtime --display-name="Identity of the web VMs"
export DEPLOYER=vm-deployer@${PROJECT_ID}.iam.gserviceaccount.com
export RUNTIME=web-runtime@${PROJECT_ID}.iam.gserviceaccount.com
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${DEPLOYER}" --role=roles/compute.instanceAdmin.v1 --condition=None
gcloud iam service-accounts add-iam-policy-binding $DEPLOYER \
  --member="user:$(gcloud config get-value account)" --role=roles/iam.serviceAccountTokenCreator
```

`vm-deployer` can manage VMs. You can impersonate it, so you can test exactly what it can do.

## Step 2: Try to create a VM that runs as `web-runtime`

Wait a minute for the grants to apply, then act as the deployer:

```bash
gcloud compute instances create web-1 --zone=$ZONE --machine-type=e2-micro \
  --image-family=debian-12 --image-project=debian-cloud \
  --service-account=$RUNTIME --scopes=cloud-platform \
  --impersonate-service-account=$DEPLOYER
```

It fails with an error like `The user does not have access to service account 'web-runtime@...'. User: 'vm-deployer@...'. Ask a project owner to grant you the iam.serviceAccountUser role on the service account`. That is the `iam.serviceAccounts.actAs` check: `vm-deployer` may not act as `web-runtime`. Compute Instance Admin lets it create VMs, but not choose an identity for them: otherwise anyone who can create a VM could borrow any service account's access.

## Step 3: Allow the deployer to use that one service account

Grant **Service Account User** on `web-runtime` only, not on the project:

```bash
gcloud iam service-accounts add-iam-policy-binding $RUNTIME \
  --member="serviceAccount:${DEPLOYER}" --role=roles/iam.serviceAccountUser
```

Wait a minute, then run the same create command as in step 2. This time it succeeds and lists `web-1` as `RUNNING`.

Confirm the VM's identity:

```bash
gcloud compute instances describe web-1 --zone=$ZONE --format="value(serviceAccounts[0].email)"
```

It prints `web-runtime@...`. The deployer still can't attach any other service account, such as the Compute Engine default one: granting on the service account, not the project, keeps that power narrow.

## Step 4: Find the service agents

Service agents are Google-managed service accounts that Google services use to act in your project, for example to create VM disks or run Cloud Build. They appear in the project's policy with `gcp-sa-` or other Google domains:

```bash
gcloud projects get-iam-policy $PROJECT_ID --flatten="bindings[].members" \
  --filter="bindings.members~serviceAccount:service-" \
  --format="table(bindings.members.sub('serviceAccount:',''),bindings.role)"
```

The table lists accounts such as `service-PROJECT_NUMBER@compute-system.iam.gserviceaccount.com` with **Compute Engine Service Agent**. You don't create these; they appear when you enable APIs. Removing their roles breaks the service, which is a common cause of mysterious failures.

**UI alternative:** **IAM & Admin > IAM**, tick **Include Google-provided role grants** to see service agents.

Write down for your notes the three kinds of service accounts: user-managed (you create them, like `web-runtime`), default (created by some APIs, such as the Compute Engine default service account), and service agents (managed by Google).

## Check your work

- VM creation as `vm-deployer` failed before the Service Account User grant and worked after.
- `web-1` runs as `web-runtime`.
- You found at least one service agent and its role.

## Clean up

```bash
gcloud compute instances delete web-1 --zone=$ZONE --quiet
gcloud projects remove-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${DEPLOYER}" --role=roles/compute.instanceAdmin.v1 --condition=None
gcloud iam service-accounts delete $DEPLOYER --quiet
gcloud iam service-accounts delete $RUNTIME --quiet
```

## Troubleshooting

- **Step 2 fails with `getAccessToken` denied instead of `does not have access to service account`.** Your Token Creator grant on `vm-deployer` hasn't applied yet. Wait a minute.
- **`IAM Service Account Credentials API has not been used in project ...`.** Impersonation needs that API. Run `gcloud services enable iamcredentials.googleapis.com`, wait a minute and try again.
- **Step 3 still fails with `does not have access to service account`.** Wait another minute for the grant to apply, and check it with `gcloud iam service-accounts get-iam-policy $RUNTIME`.
- **The service agent table is empty.** Check the filter text, or open the console view with Google-provided grants included.
