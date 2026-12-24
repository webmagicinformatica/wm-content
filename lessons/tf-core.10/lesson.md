# Configuring providers: credentials, aliases and multiple providers

A configuration needs a storage bucket in two regions, a DNS record in a separate DNS service and a repository on GitHub. That means one provider configured twice and two more providers alongside it, each with its own credentials. This page covers the `provider` block, where credentials should come from, how several providers work together, and how aliases give you more than one configuration of the same provider.

## The provider block

`required_providers` says **which** provider to install. The `provider` block says **how to configure** it:

```hcl
provider "docker" {
  host = "unix:///var/run/docker.sock"
}
```

The arguments are provider-wide settings, and each provider documents its own: a cloud provider typically takes a **region**, **project** or **subscription**; the Docker provider takes the **host** of the Docker engine. Many providers can also read these settings from environment variables, so the block can stay almost empty. An empty block, `provider "docker" {}`, uses the provider's defaults.

## Credentials

Credentials are the part to get right. In order of preference:

- **Short-lived identities**: workload identity or **OIDC** (OpenID Connect) in pipelines, where the platform issues a temporary token for each run.
- **CLI logins**: credentials from the platform's own command line login on your machine.
- **Environment variables**: set outside the configuration, for example by your shell or your pipeline's secret store.

What to avoid: access keys, passwords or tokens written in `.tf` files or committed `.tfvars` files. Anything in the configuration ends up in version control, in logs or in plan files. **Never commit secrets.**

Short-lived credentials have a second benefit: if one leaks, it stops working soon, while a long-lived key keeps working until someone notices and revokes it. Whatever you choose, give the identity Terraform uses only the permissions the configuration needs.

There can be only **one default block per provider**. A second `provider "docker"` block without an alias fails with "Duplicate provider configuration".

## Several providers in one configuration

A configuration can use as many providers as it needs. Resources from different providers connect through **references**, exactly like resources from one provider. Illustrative example (the resource types belong to each provider):

```hcl
resource "aws_s3_bucket" "site" {
  bucket = "my-org-site-example"
}

resource "github_repository" "site" {
  name = "octo-app"
}
```

Each provider still needs its own entry in `required_providers` and its own credentials. One plan covers all of them, and one apply changes them in dependency order. If one provider fails to authenticate, the plan stops before anything changes. This is the multi-cloud, service-agnostic workflow in practice.

## Aliases: one provider, several configurations

Sometimes you need the **same provider configured twice**: two regions, two accounts, two Docker hosts. Give the second block an `alias`:

```hcl
provider "docker" {}

provider "docker" {
  alias = "edge"
  host  = "ssh://deploy@203.0.113.10:22"
}

resource "docker_image" "nginx" {
  name = "nginx:latest"
}

resource "docker_image" "nginx_edge" {
  provider = docker.edge
  name     = "nginx:latest"
}
```

- The block **without** an alias is the **default configuration**. Any resource without a `provider` argument uses it.
- A resource chooses an aliased configuration with `provider = <name>.<alias>`, here `docker.edge`.
- The same pattern with a cloud provider looks like `alias = "west"` and `provider = aws.west`.

Think of an alias as a second SIM card in the same phone: same phone, different network.

## Providers and modules

Provider configuration belongs in the **root module**, the configuration you run. Reusable modules should **not** contain `provider` blocks; they inherit the default configurations from the root. To hand a module an aliased configuration, the module declares the alias it expects with `configuration_aliases`, and the caller passes it in the `providers` map:

```hcl
# In the module
terraform {
  required_providers {
    docker = {
      source                = "kreuzwerker/docker"
      version               = ">= 4.7"
      configuration_aliases = [docker.edge]
    }
  }
}

# In the root module
module "web_edge" {
  source = "./modules/web"
  providers = {
    docker.edge = docker.edge
  }
}
```

## Worked example

A team runs containers on their local Docker engine and on a second host at the edge. The root module has two `docker` provider blocks: the default one, and one with `alias = "edge"` pointing at the second host over SSH. The image for the local engine needs no `provider` argument; the edge image says `provider = docker.edge`. A module that deploys the web tier receives the edge configuration through its `providers` map. No credentials appear in the files: SSH keys stay on the machine that runs Terraform.

## Try it

You need Terraform and Docker.

1. Write two `docker` provider blocks: an empty default one, and one with `alias = "edge"` and `host = "unix:///var/run/docker.sock"` (the same engine, for practice).
2. Add one `docker_image` resource without a `provider` argument and one with `provider = docker.edge`.
3. Run `terraform init`, `terraform validate` and `terraform plan`. Both images are planned, each through its own configuration.
4. Remove the `alias` line from the second block and run `terraform validate` again. Read the "Duplicate provider configuration" error, then put the alias back.
5. Clean up: delete the folder.

## Common mistakes

- Writing keys or tokens in `.tf` or committed `.tfvars` files.
- Forgetting the `provider` argument on a resource meant for an alias: it silently uses the default configuration.
- Putting `provider` blocks inside reusable modules instead of declaring `configuration_aliases` and letting the root pass them in.
- Confusing `required_providers` (what to install) with the `provider` block (how to configure it).

## Key terms

- **Provider block**: provider-wide settings such as region or host.
- **Default provider configuration**: the provider block without an alias.
- **Alias**: a name for an extra configuration of the same provider, used as `docker.edge`.
- **configuration_aliases**: how a module declares the aliased configurations it expects.
- **OIDC**: OpenID Connect, a way for pipelines to get short-lived credentials without stored keys.
