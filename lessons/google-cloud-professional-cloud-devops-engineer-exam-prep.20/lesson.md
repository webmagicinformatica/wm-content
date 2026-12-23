# Build-time vs runtime secrets, and short-lived credentials

A team stores an API key in Secret Manager, which is a good start. Then the Dockerfile copies it into the image "just for the build", and the image is pushed to a registry that forty people can pull. The secret was managed well and leaked anyway. The question is not only where a secret is stored, but **when** it is handed to the code that needs it.

## Two moments to inject a secret

| | Build time | Runtime |
|---|---|---|
| When | While Cloud Build runs a step | When the service starts or reads it |
| Who reads it | The build's service account | The service's own identity |
| Good for | Private package registries, integration test keys | Database passwords, API keys the app calls with |
| Danger | Ending up inside the artifact or the log | Little, if IAM is tight |

The rule: a build may **use** a secret, but must never **store** it in what the build produces.

## Build-time secrets in Cloud Build

```yaml
steps:
  - name: python:3.12-slim
    entrypoint: bash
    args: ["-c", "pip install -r requirements-test.txt && pytest tests/integration"]
    secretEnv: ["API_KEY"]
availableSecrets:
  secretManager:
    - versionName: projects/$PROJECT_ID/secrets/test-api-key/versions/latest
      env: API_KEY
```

- `availableSecrets` lists the secret versions the build may read and a variable name for each.
- `secretEnv` on a step passes that variable to that step only. Here the tests read `API_KEY` from the environment.
- Inside `args`, refer to the variable as `$$API_KEY`, because a single `$` means a substitution.
- The build's service account needs `roles/secretmanager.secretAccessor` on the secret.

**Risks of baking secrets into artifacts:**

- A value passed with `docker build --build-arg` shows in the image history.
- A file copied into an image stays in its layer, even if a later step deletes it, and anyone who can pull the image can read every layer.
- Every environment gets the same baked value, so production can't have its own secret.
- A build log that prints a secret keeps it as long as the logs are kept.

If a Dockerfile step really needs a secret (for example, to download from a private registry), use a BuildKit secret mount (`RUN --mount=type=secret,...`), which doesn't write the secret into a layer.

## Runtime secrets on Cloud Run

Cloud Run reads secrets as the service's identity, so the runtime service account needs `secretAccessor` on the secret.

```bash
# As an environment variable, pinned to version 3
gcloud run services update my-service --region us-central1 \
  --set-secrets API_KEY=api-key:3

# As a file in a mounted volume, following latest
gcloud run services update my-service --region us-central1 \
  --set-secrets /secrets/api-key=api-key:latest
```

| | Environment variable | Mounted volume |
|---|---|---|
| Value is read | Once, when the instance starts | Each time the file is read |
| Version | Pin a number (recommended) | `latest` works well |
| A new version appears | Used only by instances that start later | The next read returns it |

With an environment variable set to `latest`, instances that started at different times can hold different values. That is why you pin a version for environment variables. Changing the pin creates a new revision, but needs no rebuild.

## Runtime secrets on Google Kubernetes Engine (GKE)

The **Secret Manager add-on for GKE** mounts secrets into Pods as files. It is a Google-managed version of the open-source **Secrets Store CSI driver** with the Google Cloud provider.

- Enable it on a cluster, for example `gcloud container clusters update CLUSTER --location LOCATION --enable-secret-manager`.
- Describe the secrets in a `SecretProviderClass` and mount it as a volume in the Pod.
- The Pod reads secrets as its Kubernetes service account through **Workload Identity Federation for GKE**, so grant that principal `secretAccessor` on the secret.

You can also install the open-source driver yourself, or have the app call the Secret Manager API. Check the current documentation for the add-on's rotation options.

## Short-lived credentials

A downloaded service account key works until someone deletes it, from anywhere, for anyone who copies it. Short-lived credentials remove that risk:

- **Attached service accounts**: Cloud Run, GKE and Compute Engine get access tokens from the metadata server. They expire after about an hour and refresh themselves.
- **Impersonation**: a principal with `roles/iam.serviceAccountTokenCreator` requests a token for a service account (`gcloud auth print-access-token --impersonate-service-account=...`). The default lifetime is one hour; an organization policy can allow up to 12 hours.
- **Workload Identity Federation**: an external system such as GitHub Actions, GitLab, AWS or Azure presents its own signed token, and Google's Security Token Service exchanges it for a short-lived Google credential. No key is stored.

## Rotating a secret without a redeploy

1. Add a new secret version while the old credential still works, so the two overlap.
2. Consumers pick it up: mounted volumes on the next read, apps that call the API on their next fetch, pinned environment variables when you move the pin.
3. When nothing uses the old value, revoke the old credential and disable the old version. Destroy it later.

## Try it

1. In your lab project, create a secret: `printf 'demo-value-123' | gcloud secrets create demo-api-key --data-file=-`.
2. Grant `ci-builder@$PROJECT_ID.iam.gserviceaccount.com` the `roles/secretmanager.secretAccessor` role on `demo-api-key` with `gcloud secrets add-iam-policy-binding`.
3. Save this as `secret-demo.yaml`:

```yaml
steps:
  - name: ubuntu
    entrypoint: bash
    args: ["-c", "echo \"API_KEY has $${#API_KEY} characters\""]
    secretEnv: ["API_KEY"]
availableSecrets:
  secretManager:
    - versionName: projects/$PROJECT_ID/secrets/demo-api-key/versions/latest
      env: API_KEY
options:
  logging: CLOUD_LOGGING_ONLY
```

4. Run `gcloud builds submit --no-source --config secret-demo.yaml --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com`. The log shows the length, never the value.
5. Clean up: `gcloud secrets delete demo-api-key`.

## Exam tips

- "The secret must not be in the image" points to runtime injection, or to `availableSecrets` for build-only use.
- Cloud Run environment variables are read at startup, so pin a version; mounted volumes can follow `latest`, which suits rotation.
- Secrets as files on GKE point to the Secret Manager add-on (Secrets Store CSI driver) with Workload Identity Federation for GKE.
- An external CI system deploying to Google Cloud points to Workload Identity Federation, not a stored key.
- Impersonation tokens last one hour by default; longer needs an organization policy.

## Key terms

- **`availableSecrets` / `secretEnv`**: Cloud Build fields that pass Secret Manager values to build steps.
- **Runtime injection**: the running service reads the secret with its own identity.
- **Version pinning**: referencing a fixed secret version number instead of `latest`.
- **Secrets Store CSI driver**: mounts external secrets as files in Pods.
- **Short-lived credential**: an access token that expires within hours.
