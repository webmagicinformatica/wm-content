# Lab: Inject a secret into Cloud Run at runtime

**Goal:** Store a greeting in Secret Manager. Give `hello-devops` its own runtime identity that can read only that secret, and inject the secret as an environment variable. Then see what pinning a version means when a new value appears.

**Where and cost:** your `devops-lab-<initials>` project, in Cloud Shell and the console. About 12 minutes. Secret Manager charges a very small amount for active secret versions and access operations, and the free tier usually covers a lab this size. Cloud Run scales to zero when idle.

## Before you start

Continue in Cloud Shell from the canary lab. `hello-devops` runs in `us-central1`, and `PROJECT_ID` and `REGION` are set in `~/.bashrc`. The app already returns `GREETING` from its environment (default `hello`), so you don't need to change any code. Cloud Deploy first deployed this service, so the next Cloud Deploy release would replace the changes you make here with gcloud.

## Create the secret

1. In the console, open **Security > Secret Manager** and click **Create secret**.
2. Name: `greeting`. Secret value: `hello from Secret Manager`. Leave replication on automatic and click **Create secret**.

CLI fallback (`printf` adds no trailing newline):

```bash
printf 'hello from Secret Manager' | gcloud secrets create greeting \
  --replication-policy=automatic --data-file=-
```

## Create the runtime identity and grant access to this secret only

3. Create the service account:

```bash
gcloud iam service-accounts create hello-runtime \
  --display-name="hello-devops runtime"
```

4. Grant it access on the secret only, not on the project:

```bash
gcloud secrets add-iam-policy-binding greeting \
  --member="serviceAccount:hello-runtime@$PROJECT_ID.iam.gserviceaccount.com" \
  --role=roles/secretmanager.secretAccessor
```

In the console you can do the same on the **greeting** secret: open its **Permissions** tab, click **Grant access**, and enter the service account with the role **Secret Manager Secret Accessor**.

## Inject version 1 into the service

5. Update the service. The canary lab's clean-up already put the service back on the v2 image without `ERROR_RATE`; this command sets both again anyway, so it works even if you skipped that clean-up:

```bash
gcloud run services update hello-devops --region us-central1 \
  --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v2 \
  --remove-env-vars ERROR_RATE \
  --service-account hello-runtime@$PROJECT_ID.iam.gserviceaccount.com \
  --set-secrets GREETING=greeting:1
```

6. Make sure the newest revision serves all traffic. This does nothing if it already does, and fixes it if traffic is still pinned to an older revision from the canary lab:

```bash
gcloud run services update-traffic hello-devops --region us-central1 --to-latest
```

7. Call the service:

```bash
URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
curl -s $URL
```

Expected output: `hello from Secret Manager from hello-devops v2`. If an organization policy blocks public access, use `curl -s -H "Authorization: Bearer $(gcloud auth print-identity-token)" $URL`.

8. In the console, open **Cloud Run > hello-devops > Revisions**, select the newest revision and look at its **Containers** tab. `GREETING` is listed as a secret reference to `greeting`, version `1`, not as a plain value. The **Security** tab shows `hello-runtime` as the service account.

## Add version 2 and compare pinned and latest

9. Add a new value:

```bash
printf 'namaste from Secret Manager' | gcloud secrets versions add greeting --data-file=-
```

10. Run `curl -s $URL` a few times. You still get `hello from Secret Manager`, because the service is pinned to version 1.
11. Switch the reference to `latest`:

```bash
gcloud run services update hello-devops --region us-central1 \
  --update-secrets GREETING=greeting:latest
curl -s $URL
```

This creates a new revision, and the response is now `namaste from Secret Manager from hello-devops v2`.

12. Think about the next change. If you added a version 3 now, running instances would keep version 2. Environment variables are read only when an instance starts, so only new instances would pick up version 3. This is why pinned versions are recommended for environment variables. A secret mounted as a volume would follow `latest` on every read.

## Optional: see who read the secret

13. Open **IAM & Admin > Audit Logs**, find **Secret Manager API**, tick **Data Read** and click **Save**.
14. Deploy a new revision so that new instances read the secret: `gcloud run services update hello-devops --region us-central1 --update-labels lab=secrets`. Then call the URL once.
15. In **Logging > Logs Explorer**, run:

```
protoPayload.serviceName="secretmanager.googleapis.com"
protoPayload.methodName:"AccessSecretVersion"
```

The entries can take a few minutes to appear. They show `hello-runtime@...` as the caller. When you're done, untick **Data Read** again so you don't keep the extra logs.

## Check your work

- `curl -s $URL` returns the secret value (`namaste from Secret Manager from hello-devops v2`).
- `gcloud secrets get-iam-policy greeting` lists one binding: `roles/secretmanager.secretAccessor` for `hello-runtime`. Project-level roles such as Owner still apply, which is one reason production projects keep basic roles away from people.
- You can explain why version 2 appeared only after you changed the reference to `latest`. You can also explain when a later version would appear: only in instances that start after it was added.

## Clean up

Keep the `greeting` secret and the `hello-runtime` service account. Later labs use `hello-runtime` as the service's identity. If you want to remove the secret now, run `gcloud secrets delete greeting`. If you do, also remove the reference with `gcloud run services update hello-devops --region us-central1 --remove-secrets GREETING`, or new instances will fail to start.
