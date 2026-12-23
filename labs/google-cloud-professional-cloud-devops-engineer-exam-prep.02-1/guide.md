# Lab: Deploy as a service account with impersonation, not keys

## Goal

Create a `deployer` service account with only the roles a deployment pipeline needs, run `gcloud` commands as it through impersonation without any key file, inspect the short-lived token, and find the token request in Cloud Audit Logs.

## Where and cost

- **Where**: your DevOps lab project, in Cloud Shell and the Google Cloud console.
- **Time**: about 12 minutes.
- **Cost**: service accounts, IAM changes and impersonation are free. Turning on Data Access audit logs for IAM and Cloud Run adds a small amount of log ingestion; you turn it off again at the end.

## Before you start

Continue in Cloud Shell in your lab project from the previous lab. Check that your variables are set:

```bash
echo "$PROJECT_ID $REGION"
gcloud config get-value project
```

Both should show your `devops-lab-...` project. Also save the service account address and your own account in variables for this session:

```bash
SA=deployer@$PROJECT_ID.iam.gserviceaccount.com
ME=$(gcloud config get-value account)
```

## Turn on audit logging for token requests

Token requests are recorded as Data Access audit logs, which are off by default for IAM. Read calls such as listing Cloud Run services are Data Access logs too (Admin read), so turn on both services first so the later steps are logged.

1. In the console, go to **IAM & Admin > Audit Logs**.
2. In the **Data Access audit logs configuration** table, filter for `Identity and Access Management (IAM) API` and tick its checkbox. Then filter for `Cloud Run Admin API` and tick that one too.
3. In the panel on the right, on the **Log types** tab, tick **Admin read**, **Data read** and **Data write**, then click **Save**.

Changes can take a few minutes to apply.

## Create the service account

4. Go to **IAM & Admin > Service accounts** and click **Create service account**.
   - **Service account name**: `deployer`
   - **Service account ID**: `deployer` (filled in for you)
   - **Description**: `Deploys hello-devops; used through impersonation only`
5. Click **Create and continue**. Under **Permissions**, add two roles:
   - **Cloud Run Admin** (`roles/run.admin`)
   - **Artifact Registry Writer** (`roles/artifactregistry.writer`)
6. Click **Continue**, then **Done**. Do not open the **Keys** tab: no key is needed in this lab or later.

CLI fallback for steps 4 to 6:

```bash
gcloud iam service-accounts create deployer \
  --display-name="deployer" \
  --description="Deploys hello-devops; used through impersonation only"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$SA" --role="roles/run.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$SA" --role="roles/artifactregistry.writer"
```

Each binding command prints the project's updated policy.

## Let only yourself impersonate it

Grant Token Creator on this one service account, not on the project.

7. In **IAM & Admin > Service accounts**, click `deployer`, open the **Principals with access** tab, and click **Grant access**.
8. **New principals**: your own email address. **Role**: **Service Account Token Creator**. Click **Save**.

CLI fallback:

```bash
gcloud iam service-accounts add-iam-policy-binding $SA \
  --member="user:$ME" \
  --role="roles/iam.serviceAccountTokenCreator"
```

As a project owner you could already do a lot directly; the point of this grant is that the pipeline identity, not your own, does the deploying, and every use is recorded.

## Run commands as deployer

9. List Cloud Run services as `deployer`:

```bash
gcloud run services list --region $REGION \
  --impersonate-service-account $SA
```

gcloud prints a warning that this command is using impersonation, then `Listed 0 items.` because nothing is deployed yet. If you see a permission error about `iam.serviceAccounts.getAccessToken`, wait a minute for the grant from step 8 to take effect and try again.

10. Print a short-lived access token and inspect it with Google's tokeninfo endpoint:

```bash
TOKEN=$(gcloud auth print-access-token --impersonate-service-account $SA)
curl -s "https://oauth2.googleapis.com/tokeninfo?access_token=$TOKEN"
```

The JSON response includes `expires_in`, the number of seconds the token has left: at most 3600, which is one hour. It also shows the token's scopes. Treat the token like a password and don't paste it anywhere.

11. Confirm no user-managed key exists:

```bash
gcloud iam service-accounts keys list --iam-account $SA --managed-by user
gcloud iam service-accounts keys list --iam-account $SA
```

The first command lists nothing. The second shows only keys that Google manages internally for the account; you can't download those.

## Find the impersonation in the logs

12. Go to **Logging > Logs Explorer**, set the time range to **Last 1 hour**, and run this query:

```text
protoPayload.serviceName="iamcredentials.googleapis.com"
protoPayload.methodName="GenerateAccessToken"
```

13. Expand an entry. Under `protoPayload.authenticationInfo.principalEmail` you see **your own account**: the person who asked for a token. The `resourceName` and `resource.labels.email_id` name the `deployer` service account.

14. Now look at the Cloud Run call itself:

```text
protoPayload.serviceName="run.googleapis.com"
protoPayload.authenticationInfo.principalEmail="deployer@PROJECT_ID.iam.gserviceaccount.com"
```

Replace `PROJECT_ID` with your project ID. In the entry, `principalEmail` is `deployer`, and `serviceAccountDelegationInfo` names you as the person behind it. If nothing appears, the audit log setting from step 3 may not have applied yet: run step 9 again and wait a few minutes.

## Check your work

- `gcloud run services list --impersonate-service-account $SA` works without a key file.
- `gcloud iam service-accounts keys list --iam-account $SA --managed-by user` lists nothing: only system-managed keys exist.
- You found a `GenerateAccessToken` entry in Logs Explorer and noted that it shows your account as the principal and `deployer` as the resource.

## Clean up

Keep `deployer` and its roles: later labs use it. To limit log volume, go back to **IAM & Admin > Audit Logs**, select **Identity and Access Management (IAM) API** and **Cloud Run Admin API**, untick the three log types and click **Save**. When you finish the course, remove the service account with:

```bash
gcloud iam service-accounts delete deployer@$PROJECT_ID.iam.gserviceaccount.com
```
