# Secrets from HashiCorp Vault with the Vault provider

Secrets have to live somewhere. Scattered across pipeline settings, `.tfvars` files and people's laptops, they are hard to rotate and easy to leak. **HashiCorp Vault** keeps them in one place, controls who can read each one, and can go further: it can **generate** short-lived credentials on demand, so long-lived keys don't need to exist at all. The **Vault provider** lets Terraform use all of this.

Vault is a hotel safe that hands out keys that stop working at checkout.

## What Vault does

- **Stores secrets centrally**, for example in a KV (key-value) secrets engine, with versions and audit logging.
- **Controls access with policies**: each identity can read only the paths it needs.
- **Generates dynamic secrets**: cloud credentials, database users and tokens that are created on request and expire after a set time.

## Authenticating the provider

The provider needs Vault's address and a way to log in:

```hcl
provider "vault" {
  address = "https://vault.example.com:8200"
}
```

- A **token**, usually from the `VAULT_TOKEN` environment variable. Fine for experiments; a dev-mode server with a root token is for labs only.
- **AppRole**, a role ID and secret ID for machines.
- **JWT/OIDC** from a pipeline, through an `auth_login_jwt` block with a `role`, so the pipeline's own identity token logs in and no Vault secret is stored at all. HCP Terraform's **workload identity** works the same way.

Whichever method you use, give the identity a Vault **policy** that allows only the paths this configuration needs. A pipeline that deploys one application shouldn't be able to read every team's secrets, and a narrow policy limits the damage if its login is ever misused.

## Reading a KV secret: data source vs ephemeral

The Vault provider offers `vault_kv_secret_v2` in two forms that read a secret. They look almost the same, and behave very differently:

```hcl
# Stores the secret in state
data "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "demo/db"
}

# Keeps it out of state
ephemeral "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "demo/db"
}
```

The **data source** reads the secret and writes it into state, in plain text, under `data`. The **ephemeral resource** reads it for the run only, and nothing reaches state. In provider version 5.14.0, the data source even prints a deprecation warning pointing to the ephemeral resource. Use the ephemeral form, and pass the value only to places that accept ephemeral values: provider configuration and write-only arguments.

## Dynamic credentials

Instead of storing a cloud access key anywhere, Vault can create one for each run. With Vault's AWS secrets engine configured, an ephemeral resource asks for credentials, and the AWS provider uses them:

```hcl
ephemeral "vault_aws_access_credentials" "deploy" {
  mount = "aws"
  role  = "deploy"
  type  = "sts"
}

provider "aws" {
  region     = "eu-west-1"
  access_key = ephemeral.vault_aws_access_credentials.deploy.access_key
  secret_key = ephemeral.vault_aws_access_credentials.deploy.secret_key
  token      = ephemeral.vault_aws_access_credentials.deploy.security_token
}
```

The credentials are short-lived, limited by the Vault role, and never written to state. If they leak, they expire soon after. Similar ephemeral resources exist for Azure, Google Cloud and databases. For this to work, someone sets up the secrets engine and its roles in Vault once; Terraform itself can manage that setup in a separate, well-protected configuration.

HCP Terraform offers **dynamic provider credentials** too: each run gets a workload identity token that it exchanges for Vault or cloud credentials, with no stored keys in the workspace.

## Writing secrets to Vault

Terraform can also put secrets into Vault without storing them, using a write-only argument:

```hcl
resource "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "demo/db"

  data_json_wo = jsonencode({
    password = ephemeral.random_password.db.result
  })
  data_json_wo_version = 1
}
```

State records `data_json_wo` as `null`. Change `data_json_wo_version` to send a new value.

## Worked example

A pipeline used to hold a long-lived cloud key as a secret variable. Now it logs in to Vault with its OIDC identity token, an ephemeral `vault_aws_access_credentials` creates STS credentials for the run, and the AWS provider uses them. Application passwords are read with the ephemeral `vault_kv_secret_v2`. A search of the state finds no secret, and nothing in the pipeline settings is worth stealing. When someone leaves the team, there is no shared key to rotate.

## Try it

You need Terraform and Docker. Use a dev-mode Vault for practice only.

1. Start Vault in dev mode in a container with a root token you choose, and export `VAULT_TOKEN`.
2. Write a secret with `vault_kv_secret_v2` and `data_json_wo` from an `ephemeral "random_password"`. Apply.
3. Add the `data` source for the same path, apply, and search `terraform.tfstate` for the password.
4. Replace it with the `ephemeral` form, apply, and search again.
5. Clean up: run `terraform destroy` and remove the container.

## Common mistakes

- Reading secrets with the data source and assuming they stay out of state.
- Storing a Vault token in a `.tfvars` file.
- Using a dev-mode root token anywhere but a lab.
- Keeping long-lived cloud keys when Vault or workload identity could issue short-lived ones.
- Passing an ephemeral secret into a normal argument; it's rejected.

## Key terms

- **HashiCorp Vault**: a secrets manager with policies and dynamic secrets.
- **KV secrets engine**: Vault's key-value store for static secrets.
- **Dynamic secret**: a credential created on request that expires.
- **Workload identity**: a pipeline's or run's own identity token, used to log in.
- **vault_kv_secret_v2 (ephemeral)**: reads a KV secret without storing it.
