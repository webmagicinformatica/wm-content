# Lab: Drift, refresh-only plans and CLI workspaces

**Goal:** change a Terraform-managed container behind Terraform's back, see the drift with a refresh-only plan, decide how to reconcile it, then run the same configuration in `dev` and `prod` CLI workspaces, each with its own state file and its own container.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace with Terraform 1.12.2 and Docker. No cloud account. About 25 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the remote state lab. This lab uses the local backend again, so the SeaweedFS store is not needed.

## 1. Apply a container

1. Create the folder and the configuration. The container name and port depend on `terraform.workspace`, the name of the current CLI workspace:

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/09-drift && cd /workspaces/tf-assoc-lab/09-drift
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   provider "docker" {}

   locals {
     ports = {
       default = 8291
       dev     = 8292
       prod    = 8293
     }
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "web" {
     name    = "drift-${terraform.workspace}"
     image   = docker_image.nginx.image_id
     restart = "no"

     ports {
       internal = 80
       external = local.ports[terraform.workspace]
     }
   }

   output "container" {
     value = docker_container.web.name
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes`. The apply ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` and `container = "drift-default"`: before you create any workspace, you are in the one called `default`.

## 2. Make drift and see it

2. Change the container outside Terraform, the way someone might during an incident:

   ```bash
   docker update --restart unless-stopped drift-default
   ```

   Docker prints the container name.
3. Ask Terraform what changed, without proposing any change to the infrastructure:

   ```bash
   terraform plan -refresh-only
   ```

   You see `Note: Objects have changed outside of Terraform`, then `# docker_container.web has changed` with `~ restart = "no" -> "unless-stopped"` (the provider may also list a few empty values marked `+`). The plan ends by saying it will not undo these changes, and that applying it would only record the new values in state.

## 3. Choose how to reconcile

4. Accept the real value into state (type `yes`):

   ```bash
   terraform apply -refresh-only
   ```

   It ends with `Apply complete! Resources: 0 added, 0 changed, 0 destroyed.`: only the state changed. Check the state:

   ```bash
   terraform state show docker_container.web | grep restart
   ```

   It prints `restart = "unless-stopped"`.
5. Now plan normally:

   ```bash
   terraform plan
   ```

   The plan wants `~ restart = "unless-stopped" -> "no"` and ends with `Plan: 0 to add, 1 to change, 0 to destroy.` Accepting drift into state does not change your configuration, and the configuration still says `"no"`. To keep the hand-made value, you would also edit `main.tf`. Here, put the configuration back (type `yes`):

   ```bash
   terraform apply
   docker inspect drift-default --format '{{.HostConfig.RestartPolicy.Name}}'
   ```

   The apply ends with `0 added, 1 changed, 0 destroyed.` and Docker prints `no`.

   Exam check: what replaced the `terraform refresh` command? **`terraform apply -refresh-only`**, which shows the changes and asks before it writes state. A normal `plan` and `apply` also refresh first, unless you add `-refresh=false`.

## 4. Delete the container by hand

6. Remove the container and plan:

   ```bash
   docker rm -f drift-default
   terraform plan
   ```

   The refresh finds the container gone, so the plan says `# docker_container.web will be created` and `Plan: 1 to add, 0 to change, 0 to destroy.` Restore it and confirm (type `yes`):

   ```bash
   terraform apply
   terraform plan
   ```

   The second plan says `No changes. Your infrastructure matches the configuration.`

## 5. Create dev and prod workspaces

7. Create a `dev` workspace and apply in it:

   ```bash
   terraform workspace new dev
   terraform plan
   terraform apply
   ```

   Terraform prints `Created and switched to workspace "dev"!` and warns that the new workspace is empty. The plan wants to create both resources again (`Plan: 2 to add, 0 to change, 0 to destroy.`), with the name `drift-dev`: this workspace has its own, empty state. Type `yes` at the apply.
8. Do the same for `prod` (type `yes` at the apply):

   ```bash
   terraform workspace new prod
   terraform apply
   terraform workspace list
   docker ps --format '{{.Names}} {{.Ports}}' | grep drift-
   ```

   `workspace list` shows `default`, `dev` and `* prod`; the star marks the current workspace. Docker runs `drift-default` on 8291, `drift-dev` on 8292 and `drift-prod` on 8293.
9. Try to delete a workspace that still has resources:

   ```bash
   terraform workspace delete dev
   ```

   It fails with `Error: Workspace is not empty` and lists the two resources `dev` still tracks. Terraform refuses so it doesn't lose track of real objects (`-force` overrides it, which you should not do).

## 6. Find the state files

10. List the state files:

    ```bash
    find . -name 'terraform.tfstate' | sort
    ```

    You see `./terraform.tfstate` (the `default` workspace) and `./terraform.tfstate.d/dev/terraform.tfstate` and `./terraform.tfstate.d/prod/terraform.tfstate`. With the local backend, every workspace other than `default` keeps its state under `terraform.tfstate.d/<name>/`.

    Exam check: what do CLI workspaces share? **One configuration, one backend and the same credentials**; only the state is separate. For environments that need different access or backends, use separate configurations (folders) instead. HCP Terraform workspaces are a different, larger concept.
11. Commit the configuration; the `.gitignore` keeps every state file out:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 09-drift
    git status --short
    git commit -m "Lab: drift and CLI workspaces"
    git push
    ```

    `git status --short` lists only `09-drift/main.tf` and `09-drift/.terraform.lock.hcl`.

## Check your work

- `terraform plan -refresh-only` showed `restart` changed outside Terraform, and `apply -refresh-only` changed no resources.
- The normal plan and apply put `restart` back to `no`, and the deleted container was recreated.
- `dev` and `prod` have separate state files under `terraform.tfstate.d/` and their own containers, `drift-dev` and `drift-prod`.

## Clean up

- Destroy in each workspace (type `yes` each time), then return to `default` and delete the others:

  ```bash
  cd /workspaces/tf-assoc-lab/09-drift
  terraform workspace select prod && terraform destroy
  terraform workspace select dev && terraform destroy
  terraform workspace select default && terraform destroy
  terraform workspace delete dev
  terraform workspace delete prod
  ```

  Each destroy ends with `Destroy complete! Resources: 2 destroyed.` and the deletes print `Deleted workspace "dev"!` and `Deleted workspace "prod"!`. You cannot delete the workspace you are in, which is why you select `default` first.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
