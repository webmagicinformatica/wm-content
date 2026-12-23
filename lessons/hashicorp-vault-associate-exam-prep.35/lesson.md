# PKI, SSH and cloud secrets engines in brief

A team asks you for three things in one week: TLS certificates for internal services, SSH access to a few servers for on-call engineers, and AWS credentials for a nightly job. Each could become another long-lived secret in a spreadsheet. Vault has an engine for each, and they all follow the pattern you already know from the database engine. The exam expects you to pick the right engine for a use case, not to configure every option.

## The common pattern

Every dynamic engine works the same way:

1. **Enable** the engine at a path.
2. **Configure** how Vault reaches the target, usually with an admin or root credential.
3. **Define a role**: what to create and for how long.
4. **Read credentials** from the role. Vault generates them on request and, for most engines, returns them with a lease.

## PKI: Vault as a certificate authority

The PKI engine lets Vault act as a **certificate authority** (CA) and issue **X.509 certificates**, the certificates used for TLS.

```bash
vault secrets enable pki
vault write pki/root/generate/internal common_name=example.com ttl=87600h
vault write pki/roles/octo-app allowed_domains=example.com allow_subdomains=true max_ttl=72h
vault write pki/issue/octo-app common_name=api.example.com ttl=24h
```

- The issue call returns the certificate, its private key, the issuing CA and a serial number.
- Many teams keep the root CA offline and let Vault hold an **intermediate CA** instead.
- **Certificates do not get a lease by default.** A role can turn one on (`generate_lease`), but the usual approach is short certificate lifetimes, so certificates simply expire.
- To cut off a certificate early, revoke it by serial number (`pki/revoke`). Vault publishes it in a **certificate revocation list** (CRL) that clients can check.

## SSH: signed certificates or one-time passwords

The SSH engine controls access to servers in two main ways:

- **Signed SSH certificates** (the usual choice). Vault holds an SSH CA key. A user sends their public key to `ssh/sign/<role>` and gets back a short-lived signed certificate. Servers trust the CA's public key, so no per-user keys are copied to servers.
- **One-time passwords (OTP)**. Vault issues a password that works for one login. The server needs a helper (`vault-ssh-helper`) to check it with Vault.

## Cloud engines

| Engine | What it generates | Notes |
|---|---|---|
| AWS | IAM users, assumed role credentials, or federation tokens | Read from `aws/creds/<role>`; STS-based credentials expire with their TTL |
| Azure | Service principals (or credentials for an existing one) | Read from `azure/creds/<role>` |
| Google Cloud | OAuth2 access tokens or service account keys | Access tokens are short-lived; keys are leased and revoked by Vault |

The idea is the same each time: instead of one long-lived cloud key shared by many jobs, each job gets its own credential with a TTL. When the lease ends, Vault deletes the IAM user, service principal or key. Check the current documentation for each engine's credential types and options.

## Choosing an engine

| Need | Engine |
|---|---|
| Short-lived database users | Database |
| TLS certificates for services | PKI |
| SSH access without copying keys to servers | SSH (signed certificates) |
| Temporary AWS, Azure or Google Cloud credentials | AWS, Azure or Google Cloud |
| A static API key you must store | KV |
| Encrypt data without storing it in Vault | Transit |

## Plugins and the catalog

Secrets engines and auth methods are **plugins**. The ones above ship with Vault. You can also build a custom plugin and register it in the **plugin catalog** with its SHA-256 checksum (`vault plugin register`), then enable it like any other engine. `vault plugin list` shows what is registered.

## Worked example

The nightly job needs to write to object storage in AWS. You configure the AWS engine with a Vault-only IAM credential and create a role `nightly-report` with an `assumed_role` credential type. The job logs in with AppRole and reads `aws/creds/nightly-report`. It gets temporary keys that expire after the TTL. If the job is compromised, the keys stop working on their own, and no permanent key was ever written to disk.

## Try it

On the dev server, issue a certificate:

1. `vault secrets enable pki`
2. `vault secrets tune -max-lease-ttl=87600h pki`
3. `vault write pki/root/generate/internal common_name=example.com ttl=87600h`
4. `vault write pki/roles/octo-app allowed_domains=example.com allow_subdomains=true max_ttl=72h`
5. `vault write pki/issue/octo-app common_name=api.example.com ttl=24h` and look at `serial_number` and `expiration`. Notice the response has no lease ID.
6. Clean up: `vault secrets disable pki`.

## Exam tips

- Every dynamic engine follows the same pattern: **configure, role, read credentials, lease**.
- **PKI** issues X.509 certificates; by default they have **no lease** and are revoked by serial number into a CRL.
- **SSH**: signed certificates are the usual choice; OTP is the other mode.
- For short-lived cloud credentials, pick the **AWS, Azure or Google Cloud** engine, not KV.
- Engines and auth methods are **plugins**; custom ones are registered in the **plugin catalog**.

## Key terms

- **Certificate authority (CA)**: an issuer that signs certificates others trust.
- **X.509 certificate**: the certificate format used for TLS.
- **CRL**: certificate revocation list, the list of revoked certificates.
- **SSH certificate**: a public key signed by an SSH CA, valid for a short time.
- **Plugin catalog**: Vault's list of registered plugins and their checksums.
