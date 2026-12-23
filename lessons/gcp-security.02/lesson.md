# Secret Manager, Parameter Manager and Certificate Manager

A database password sits in a `.env` file. A copy of it is in the Git history, another is in an old container image, and a third was printed to a build log during a debugging session last year. Nobody knows who has read it. Google Cloud has three managed services that stop this from happening, each for a different kind of value: secrets, configuration and certificates.

## Secret Manager: values that must stay secret

Secret Manager stores passwords, API keys and other sensitive values.

- A **secret** is the container: its name, labels, replication policy, IAM policy and optional settings such as rotation and expiry.
- A **version** holds the actual value. Versions are immutable: to change a value you add a new version. Each version is **enabled**, **disabled** or **destroyed**.
- **`latest`** always points to the most recently created version. If that version is disabled, reading `latest` fails rather than falling back to an older one. You can also add your own **version aliases**, for example `prod` pointing to version 3, so a consumer can follow an alias that you move on purpose.
- **Replication**: *automatic* lets Google choose where copies are stored; *user-managed* lets you name the regions, which helps with data residency. Regional secrets, kept in a single location, are also available; check the current documentation for which features they support.
- **Rotation schedules**: you set a rotation period, and Secret Manager publishes a message to a Pub/Sub topic when rotation is due. It does not change the value itself. Your own function, for example on Cloud Run, creates the new credential and adds it as a new version.

Access is controlled **per secret**:

| Role | Allows |
|---|---|
| `roles/secretmanager.secretAccessor` | Read the value of the secret's versions |
| `roles/secretmanager.secretVersionAdder` | Add new versions, without reading them |
| `roles/secretmanager.viewer` | See metadata, not values |
| `roles/secretmanager.admin` | Manage secrets and their IAM |

Grant `secretAccessor` on the one secret a workload needs, not on the whole project.

```bash
printf 'example-password' | gcloud secrets create db-password \
  --replication-policy=automatic --data-file=-

gcloud secrets add-iam-policy-binding db-password \
  --member="serviceAccount:app-runtime@$PROJECT_ID.iam.gserviceaccount.com" \
  --role=roles/secretmanager.secretAccessor

gcloud secrets versions access latest --secret=db-password
```

Using `printf` and `--data-file=-` keeps the value out of your shell history as a command argument, and stops a trailing newline being stored with it.

## Parameter Manager: configuration, versioned

Not every setting is a secret. Feature flags, timeouts, endpoint names and whole configuration files need versions and access control too, but they don't need to be hidden from every engineer.

**Parameter Manager** is an extension of Secret Manager for this kind of configuration:

- A **parameter** has a **format**: unformatted, **JSON** or **YAML**. Parameter Manager checks that JSON and YAML versions are valid.
- Each change is a new **parameter version**, so you can see what changed and roll back.
- A parameter can **reference a secret** version instead of holding the sensitive value. When a workload asks Parameter Manager to **render** the parameter, it fills in the secret's value, provided the parameter's own identity has been allowed to read that secret.

So the configuration file lives in Parameter Manager, and the password inside it still lives only in Secret Manager. Parameter Manager is a newer service, so check the current documentation for its commands and locations.

## Certificate Manager: TLS certificates for load balancers

**Certificate Manager** stores and deploys TLS certificates for Google Cloud load balancers.

- **Google-managed certificates**: Google obtains and renews them for you. You prove you control the domain with **DNS authorization** (a CNAME record) or load balancer authorization.
- **Self-managed certificates**: you upload a certificate and private key you got elsewhere, and you renew them yourself.
- **Certificate maps** and **map entries** say which certificate serves which hostname. You attach the map to the load balancer's target proxy, which scales to many domains.

## Who read the secret?

Cloud Audit Logs answer that question.

- **Admin Activity** logs, always on, record changes: creating a secret, adding a version, changing IAM.
- **Data Access** logs record reads. They are **off by default**. Turn on *Data Read* for the Secret Manager API under **IAM & Admin > Audit Logs**, and each read appears as an `AccessSecretVersion` entry with the caller's identity.

```
protoPayload.serviceName="secretmanager.googleapis.com"
protoPayload.methodName:"AccessSecretVersion"
```

## Anti-patterns to remove

| Where secrets leak | Why it hurts | Instead |
|---|---|---|
| Source code and Git history | Deleting the line leaves it in history | Secret Manager, plus a secret scanner on commits |
| Container images | Anyone who can pull the image can read every layer | Inject at runtime |
| Build logs | Logs are kept and widely readable | Never echo secrets; use the build's secret support |
| `.env` and config files | Copied, committed and shared | Parameter Manager with secret references |
| Terraform state | Holds the values of resources it created | A protected state bucket; keep values in Secret Manager |

If a secret has leaked, rotate it: add a new version, move consumers to it, then disable the old one.

## Try it

1. In a test project, enable the API: `gcloud services enable secretmanager.googleapis.com`.
2. Create `db-password` as in the example above, then add a second version with `printf 'example-password-2' | gcloud secrets versions add db-password --data-file=-`.
3. Run `gcloud secrets versions list db-password` and read `latest` with `gcloud secrets versions access latest --secret=db-password`. You should see version 2's value.
4. Disable version 2 with `gcloud secrets versions disable 2 --secret=db-password` and read `latest` again: it now fails, because `latest` still means version 2. Read version 1 explicitly with `gcloud secrets versions access 1 --secret=db-password`.
5. Clean up: `gcloud secrets delete db-password`.

## Exam tips

- Passwords and keys go to Secret Manager; non-secret configuration goes to Parameter Manager; load balancer TLS certificates go to Certificate Manager.
- Grant `roles/secretmanager.secretAccessor` on the individual secret to the workload's service account.
- A Secret Manager rotation schedule only sends a Pub/Sub notification; your code does the rotation.
- "Who read this secret?" needs Data Access logs, which are off by default.
- Google-managed certificates renew automatically; self-managed ones don't.

## Key terms

- **Secret version**: an immutable value of a secret; `latest` is the most recently created one.
- **Version alias**: a name you point at a specific secret version.
- **Replication policy**: where Secret Manager stores copies of a secret.
- **Parameter**: a versioned configuration value or file in Parameter Manager.
- **Certificate map**: a Certificate Manager resource that picks a certificate per hostname.
- **Data Access logs**: audit logs of reads, off by default for most services.
