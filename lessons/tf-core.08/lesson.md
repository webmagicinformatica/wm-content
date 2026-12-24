# Providers: plugins, the Terraform Registry and provider tiers

You want Terraform to create a container, a GitHub repository and a cloud network. Terraform itself knows how to do none of these. It knows how to read configuration, build a plan and keep state. Everything else comes from **providers**, and choosing and reading them well is a large part of working with Terraform.

## What a provider is

A **provider** is a plugin: a separate program that Terraform core downloads and runs. Each provider maps a set of **resource types** to one platform's API. When the plan says "create `docker_container.web`", core hands that job to the Docker provider, and the provider makes the API calls.

A provider can offer several kinds of things:

- **Resources**: objects Terraform creates, updates and deletes, such as `docker_container`.
- **Data sources**: existing objects or values Terraform reads, such as `docker_network`.
- Newer kinds: **ephemeral resources** (values used during a run and never stored), **list resources** (used by `terraform query` to find existing objects) and **actions** (operations a provider can run on request).

The first word of a resource type tells you which provider owns it: `docker_container` belongs to the provider with the local name `docker`, `random_pet` to `random`.

Think of providers as apps in an app store. Terraform is the phone; the apps decide what it can talk to.

## Source addresses

Every provider has a **source address** in the form `[hostname/]namespace/type`:

| Address | Meaning |
|---|---|
| `hashicorp/random` | `registry.terraform.io/hashicorp/random` |
| `kreuzwerker/docker` | `registry.terraform.io/kreuzwerker/docker` |
| `registry.example.com/my-org/internal` | A provider from a private registry |

When the hostname is left out, it means `registry.terraform.io`, the public **Terraform Registry**. You declare the address in `required_providers`:

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }
}
```

The key (`random`, `docker`) is the **local name** used inside your configuration. `terraform init` finds each source address in the registry and downloads the plugin.

## Provider tiers

The Terraform Registry labels each provider with a tier:

- **Official**: owned and maintained by HashiCorp, under the `hashicorp` namespace, for example `hashicorp/aws`, `hashicorp/random`.
- **Partner**: owned and maintained by a technology company that is a HashiCorp partner, and reviewed by HashiCorp.
- **Community**: published by anyone, an individual or a group. `kreuzwerker/docker` is a community provider.
- **Archived**: no longer maintained. Avoid them in new work.

A tier says who stands behind a provider, not whether it is good. Many community providers are excellent; still, check the maintainers, the release history and open issues before depending on one.

## The documentation page

Each provider's page on the registry documents every resource and data source: the **arguments** you can set, which are required, and the **attributes** you can read after creation. Keep it open while you write configuration, and make sure the page shows the version you use.

## Versions move on their own

Providers are released independently of Terraform. In December 2026, for example, `hashicorp/aws` is on the 6.x line, `azurerm` on 5.x and `google` on 8.x, while Terraform is on 1.17. A provider upgrade can change resource behaviour even when Terraform stays the same, so pin provider versions and upgrade them on purpose.

## Private registries and mirrors

Organisations often need more control:

- **HCP Terraform's private registry** shares approved providers and modules inside an organisation.
- A **network mirror** serves copies of providers from your own web server.
- A **filesystem mirror** keeps provider packages in a local folder, for **air-gapped** sites with no internet access.

## Worked example

```bash
terraform init
terraform providers
```

With the `required_providers` block above, init reports "Installed hashicorp/random v3.9.1 (signed by HashiCorp)" and "Installed kreuzwerker/docker v4.7.0 (self-signed...)", with a note that partner and community providers are signed by their developers. `terraform providers` then lists every provider the configuration needs, with its full address and constraint.

## Try it

1. In an empty folder, save the `terraform` block above as `versions.tf`.
2. Run `terraform init` and read how each provider is described as signed.
3. Run `terraform providers` and read the full addresses.
4. Open the Docker provider's page on the Terraform Registry and find the arguments of `docker_container`.
5. Clean up: delete the folder.

## Common mistakes

- Thinking Terraform core contains the resource types. They come from providers.
- Assuming a missing hostname means "any registry". It means `registry.terraform.io`.
- Treating "community" as "unsafe" or "official" as "the only choice". The tier says who maintains it.
- Reading the documentation for the latest provider version while running an older one.
- Leaving a provider out of `required_providers`. Terraform then assumes the `hashicorp` namespace, which is wrong for providers such as `kreuzwerker/docker`.

## Key terms

- **Provider**: a plugin that maps resource types to one platform's API.
- **Source address**: `[hostname/]namespace/type`, such as `hashicorp/random`.
- **Local name**: the name a configuration uses for a provider, such as `docker`.
- **Terraform Registry**: the public registry at `registry.terraform.io`.
- **Official, partner, community**: tiers that say who maintains a provider.
- **Filesystem mirror**: a local folder of provider packages for sites without internet access.
