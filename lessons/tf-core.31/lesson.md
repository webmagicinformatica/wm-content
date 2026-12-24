# Module sources and versions: local paths, the registry and Git

The `source` argument of a `module` block tells Terraform where to find the module's code. Where the code comes from decides how you share it, how you pin a version, and how upgrades reach your configurations. Choosing well, and pinning every external module, keeps a dependency from changing under you.

Module sources are where you buy the kit: your own workshop, a big store with catalogue numbers, or a friend's garage.

## Local paths

```hcl
module "web" {
  source = "./modules/web"
}
```

A path starting with `./` or `../` points at a folder in the same repository. The module is part of your code: it changes when your code changes, and it has **no version** of its own. Local paths suit modules used by one repository, or modules you are still developing.

## The Terraform Registry

Public registry modules use a three-part address, `NAMESPACE/NAME/PROVIDER`, plus a `version` argument:

```hcl
module "web" {
  source  = "my-org/web/docker"
  version = "~> 5.0"
}
```

`~> 5.0` allows any 5.x release from 5.0 up, but not 6.0. The registry lists each module's versions, inputs and outputs. Modules marked as **verified** or from **partners** are maintained by known organisations, but you should still read what a module creates before using it.

**Private registries**, such as the one in HCP Terraform, add a hostname in front: `HOSTNAME/ORG/NAME/PROVIDER`, for example `app.terraform.io/my-org/web/docker`. They work the same way, with `version`, but only your organisation can see them.

## Git

Any Git repository can be a source:

```hcl
module "web" {
  source = "git::https://github.com/my-org/tf-modules.git//web?ref=v1.2.0"
}
```

- `git::https://...` is the generic form. `github.com/my-org/tf-modules` is a shorter form for GitHub.
- `//web` selects a **subfolder** of the repository, so one repository can hold several modules.
- `?ref=v1.2.0` pins a **tag**. It can also be a branch or a commit ID. A tag or commit is a pin; a branch is not, because it moves.

## Other sources

Terraform can also fetch modules from HTTP URLs that return an archive, and from S3 and GCS buckets. They are less common, and like Git they have no `version` argument.

## version works only for registries

The `version` argument is understood only for registry sources. On a local path it is an error:

```text
Error: Invalid registry module source address

Failed to parse module registry address: can't use local directory
"./modules/web" as a module registry address.
```

The same error appears for a Git source with a `version` argument. For Git, the pin goes in the address with `?ref=`. For local paths, the version is whatever is in the repository.

## Always pin, upgrade deliberately

An unpinned registry module or a Git source on a branch can change the next time someone runs `terraform init`, and a plan that worked yesterday suddenly proposes changes. So:

- give every registry module a `version` constraint;
- give every Git source a `?ref=` tag or commit;
- upgrade on purpose: change the constraint or tag, run `terraform init -upgrade` for registry modules, read the module's changelog, and review the plan.

Note that the dependency lock file, `.terraform.lock.hcl`, records **provider** versions only. It doesn't lock module versions, so the constraints and refs in your module blocks are the only thing keeping module code stable.

## Expressions in source and version

Since 1.15, `source` and `version` can use expressions that Terraform can evaluate during `init`. A local value built from literals works. A variable works only if it is declared **const**:

```hcl
variable "web_source" {
  type    = string
  default = "./modules/web"
  const   = true
}
```

A normal variable fails with `Only literal values and const variables can be evaluated during init.` A const variable can be set with `-var` at init time, and changing it later needs another `init`: otherwise Terraform reports `Module source has changed`. Use this sparingly; a literal source is the easiest to read and review.

## Worked example

A platform team publishes a web module in a Git repository, tagging each release. Application teams call it with `?ref=v1.2.0`. When version 1.3.0 adds a new input, one team changes its ref, runs `terraform init`, reads the release notes and the plan, and merges. The other teams stay on 1.2.0 until they are ready, and nothing changes for them in the meantime.

## Try it

You need Terraform.

1. Create a local module in `modules/web` and call it with `source = "./modules/web"`. Run `terraform init`.
2. Add `version = "1.0.0"` to the module block and run `terraform init` again. Read the error, then remove the line.
3. Replace the source with a local value holding the path, and run `terraform init`.
4. Write down the Git form for one of your own repositories, with `//folder` and `?ref=` a tag.
5. Clean up: delete the test folder.

## Common mistakes

- Adding `version` to a local or Git source.
- Pointing a Git source at a branch and calling it pinned.
- Leaving registry modules without a version constraint.
- Upgrading with `init -upgrade` without reading the changelog and the plan.
- Using an ordinary variable in `source`. It must be const, or a literal.

## Key terms

- **source**: where a module's code comes from.
- **Registry address**: `NAMESPACE/NAME/PROVIDER`, with a hostname for private registries.
- **version**: a constraint on registry module versions.
- **?ref=**: the Git tag, branch or commit to use.
- **//subfolder**: a folder inside a Git repository or archive.
