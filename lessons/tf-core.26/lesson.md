# Remote state: the backend block, S3, azurerm, gcs and HCP Terraform

With the local backend, state lives in a file on one machine. As soon as a second person or a pipeline works on the same infrastructure, that stops working. A **remote backend** stores state in a shared service, such as an object storage bucket, so everyone reads and writes the same copy, with locking, encryption and access control.

Remote state is moving the site register from your car to the site office, where everyone checks the same copy.

## The backend block

A `backend` block inside the `terraform` block tells Terraform where to keep state. Each backend type has its own arguments. Built-in types include `s3`, `azurerm`, `gcs`, `kubernetes`, `pg` (PostgreSQL), `consul` and `http`, among others.

**S3**, or any S3-compatible store:

```hcl
terraform {
  backend "s3" {
    bucket       = "my-org-tf-state"
    key          = "web/prod/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

- `bucket` is the bucket, and `key` is the path of the state object inside it. One bucket can hold many states under different keys.
- `encrypt = true` encrypts the state object at rest.
- `use_lockfile = true` turns on S3 native locking: Terraform writes a `.tflock` object next to the state while a run works on it. Older setups used a DynamoDB table for locking; that approach is deprecated.

**azurerm** uses a storage account and a blob container:

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tf-state"
    storage_account_name = "myorgtfstate"
    container_name       = "tfstate"
    key                  = "web/prod.tfstate"
  }
}
```

**gcs** uses a bucket and a prefix:

```hcl
terraform {
  backend "gcs" {
    bucket = "my-org-tf-state"
    prefix = "web/prod"
  }
}
```

## No variables: partial configuration

Backend blocks are read during `terraform init`, before variables exist, so they **can't use variables**. Running `init` with `bucket = var.b` fails with `Variables not allowed`.

For values that change per environment, or that are secret, use **partial configuration**: leave them out of the block and pass them at init time, either as a file or as key-value pairs:

```text
terraform init -backend-config=prod.s3.tfbackend
terraform init -backend-config="key=web/prod/terraform.tfstate"
```

A backend config file holds plain assignments, like `endpoints`, `region` or `key`. Keep credentials out of these files; use your normal credentials mechanism instead.

## Migrating existing state

To move from local state to a remote backend, add the `backend` block and run:

```text
terraform init -migrate-state
```

Terraform asks: `Do you want to copy existing state to the new backend?` Answer `yes`, and it copies the state, then confirms the backend is configured. Afterwards, the local `terraform.tfstate` is empty, `terraform plan` reports no changes, and the state object is in the bucket. Delete the old local files so nobody uses them by mistake. Do the migration once, from one machine, while nobody else is running Terraform against the same configuration.

`terraform init -reconfigure` is different: it configures the backend **without migrating** anything. Use it when you are pointing at a backend that already holds the right state, or when you deliberately want to start fresh.

## The cloud block

HCP Terraform and Terraform Enterprise use a `cloud` block, not a backend block:

```hcl
terraform {
  cloud {
    organization = "my-org"
    workspaces {
      name = "web-prod"
    }
  }
}
```

The platform then stores the state, and can also run plans and applies remotely.

## Reading another configuration's state

The `terraform_remote_state` data source reads the **outputs** of another state:

```hcl
data "terraform_remote_state" "network" {
  backend = "s3"
  config = {
    bucket = "my-org-tf-state"
    key    = "network/prod/terraform.tfstate"
    region = "eu-west-1"
  }
}
```

Then `data.terraform_remote_state.network.outputs.network_id` gives you a value the networking team published. It works, but it needs read access to the whole state, secrets included. Where possible, prefer **published outputs** through a narrower channel, such as HCP Terraform's shared outputs or a parameter store.

## Protect the backend

The state bucket is one of the most sensitive things you own. Turn on **versioning** so you can recover an earlier state, **encryption** at rest, and **access control** that limits who can read and write it. Pipelines should have just the access they need.

## Worked example

A team starts with local state, then adds an `s3` backend block with `use_lockfile = true` pointing at a shared, versioned bucket. One person runs `terraform init -migrate-state`, confirms the copy, checks that `plan` shows no changes, and deletes the local files. Each environment passes its own `key` through a backend config file, and the application configuration reads the network ID through `terraform_remote_state`.

## Try it

You need Terraform and an S3-compatible store you can use for testing, such as SeaweedFS in a container, or a cloud bucket.

1. Apply a configuration with one `terraform_data` resource using local state.
2. Add an `s3` backend block with `use_lockfile = true`, and put the store's endpoint settings in a backend config file.
3. Run `terraform init -migrate-state -backend-config=FILE` and answer `yes`.
4. Run `terraform plan` and confirm no changes; list the bucket to find your state key.
5. Clean up: run `terraform destroy`, then delete the bucket objects and the test store.

## Common mistakes

- Using `var.` in a backend block. Use partial configuration instead.
- Running `-reconfigure` when you meant `-migrate-state`, and starting with empty state.
- Leaving the old local state files around after migrating.
- Keeping state in a bucket without versioning or access control.
- Setting up DynamoDB locking for a new S3 backend instead of `use_lockfile`.

## Key terms

- **Remote backend**: stores state in a shared service.
- **Partial configuration**: backend values passed with `-backend-config` at init.
- **-migrate-state**: copy state from the old backend to the new one.
- **cloud block**: connects a configuration to HCP Terraform or Terraform Enterprise.
- **terraform_remote_state**: a data source that reads another state's outputs.
