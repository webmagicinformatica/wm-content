# Lab: Grant temporary and narrow access with IAM conditions, and test it by impersonation

**Goal:** go beyond plain role bindings. You give a service account access that expires on its own, and access that applies only to buckets whose names start with a prefix. You test both by impersonating the service account, then read the conditions back from the project's policy.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 25 minutes. IAM and a few empty buckets cost nothing.

**Before you start:** watch the lesson "Guardrails: organization policies, IAM conditions, deny policies and Privileged Access Manager". Continue in the project from the first lab. Your user account is an Owner of the project. You need the **Service Account Token Creator** role on the service account to impersonate it; step 1 grants it.

## Step 1: Create a service account you can impersonate

```bash
export PROJECT_ID=$(gcloud config get-value project)
gcloud services enable iamcredentials.googleapis.com
gcloud iam service-accounts create contractor --display-name="Contractor for the reports project"
export SA=contractor@${PROJECT_ID}.iam.gserviceaccount.com
gcloud iam service-accounts add-iam-policy-binding $SA \
  --member="user:$(gcloud config get-value account)" \
  --role=roles/iam.serviceAccountTokenCreator
```

The last command prints the service account's policy with your user as **Service Account Token Creator**. The service account plays the contractor; impersonating it lets you see exactly what the contractor could do.

## Step 2: Create buckets with two name prefixes

```bash
gcloud storage buckets create gs://${PROJECT_ID}-reports-2026 gs://${PROJECT_ID}-finance-2026 \
  --location=us-central1 --uniform-bucket-level-access
echo "quarterly report" > report.txt
gcloud storage cp report.txt gs://${PROJECT_ID}-reports-2026/
gcloud storage cp report.txt gs://${PROJECT_ID}-finance-2026/
```

## Step 3: Grant access only to the reports buckets

Grant **Storage Object Viewer** at the project level, but with a condition on the resource name. Bucket and object names in conditions have the form `projects/_/buckets/BUCKET/objects/OBJECT`.

```bash
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${SA}" --role=roles/storage.objectViewer \
  --condition="expression=resource.name.startsWith('projects/_/buckets/${PROJECT_ID}-reports-'),title=reports-buckets-only,description=Only buckets whose names start with reports"
```

The command prints the project's policy. The new binding has a `condition` block with the title `reports-buckets-only`.

**UI alternative:** **IAM & Admin > IAM > Grant access**, enter the service account, choose **Storage Object Viewer**, select **Add IAM condition**, and build the condition with **Condition type: Resource > Name**, **Operator: Starts with**.

Wait about a minute for the change to apply, then test as the contractor:

```bash
gcloud storage cat gs://${PROJECT_ID}-reports-2026/report.txt --impersonate-service-account=$SA
gcloud storage cat gs://${PROJECT_ID}-finance-2026/report.txt --impersonate-service-account=$SA
```

The first command prints `quarterly report`, with a warning that it is impersonating. The second fails with `403` and `does not have storage.objects.get access`. The same role, granted once, reaches only the buckets that match.

## Step 4: Grant access that expires

A contractor needs to write to the reports bucket for the next 15 minutes only. Grant **Storage Object Creator** on that bucket with a time condition:

```bash
export EXPIRY=$(date -u -d "+15 minutes" +%Y-%m-%dT%H:%M:%SZ)
echo $EXPIRY
gcloud storage buckets add-iam-policy-binding gs://${PROJECT_ID}-reports-2026 \
  --member="serviceAccount:${SA}" --role=roles/storage.objectCreator \
  --condition="expression=request.time < timestamp('${EXPIRY}'),title=expires-in-15-min"
```

The first command prints a UTC time 15 minutes from now. Wait a minute, then write as the contractor:

```bash
echo "draft" > draft.txt
gcloud storage cp draft.txt gs://${PROJECT_ID}-reports-2026/ --impersonate-service-account=$SA
```

The upload succeeds. Note the time. **After the expiry time**, run the same `cp` command again with a new file name:

```bash
gcloud storage cp draft.txt gs://${PROJECT_ID}-reports-2026/draft-2.txt --impersonate-service-account=$SA
```

It fails with `403`. Nobody had to remember to remove the access. The binding stays in the policy until you delete it, but it no longer grants anything. You can do step 5 while you wait.

## Step 5: Read the conditions back

```bash
gcloud projects get-iam-policy $PROJECT_ID --flatten="bindings[].members" \
  --filter="bindings.members:${SA}" \
  --format="table(bindings.role,bindings.condition.title,bindings.condition.expression)"
gcloud storage buckets get-iam-policy gs://${PROJECT_ID}-reports-2026 --format=json | grep -A3 condition
```

The first table shows the role with the condition `reports-buckets-only`. The second shows the time condition on the bucket.

Write down for your notes when you would use each tool: IAM conditions for narrow or temporary grants you design in advance, Privileged Access Manager for access people request and others approve, and deny policies to block permissions whatever roles grant them.

## Check your work

- As the contractor, you could read the reports bucket and not the finance bucket.
- The upload worked before the expiry time and failed after it.
- `get-iam-policy` shows both conditions with their titles.

## Clean up

```bash
gcloud projects remove-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${SA}" --role=roles/storage.objectViewer --all
gcloud storage rm -r gs://${PROJECT_ID}-reports-2026 gs://${PROJECT_ID}-finance-2026
gcloud iam service-accounts delete $SA --quiet
rm -f report.txt draft.txt
```

`--all` removes the binding whatever its condition. The bucket binding goes with the bucket.

## Troubleshooting

- **`Adding a binding with a condition to a policy... requires version 3`** or a prompt about conditions. Add `--condition` exactly as shown; gcloud then writes a version 3 policy for you.
- **The first read fails with `403` too.** Wait a minute: IAM changes take time to apply. Check the condition's bucket name with the table in step 5.
- **`Permission 'iam.serviceAccounts.getAccessToken' denied`.** The Token Creator grant in step 1 is missing or hasn't applied yet. Wait a minute and try again.
- **`IAM Service Account Credentials API has not been used in project ...`.** Impersonation needs that API. Run `gcloud services enable iamcredentials.googleapis.com`, wait a minute and try again.
- **The upload still works after the expiry.** Compare the current UTC time (`date -u`) with `$EXPIRY`; the condition uses UTC.
