# Lab: Capstone: a reviewed, VCS-driven Terraform workflow

**Goal:** run Terraform the way a team does: every change goes through a pull request, HCP Terraform posts a speculative plan on the pull request, and merging starts a run that applies only after you confirm. The configuration brings together pinned versions, a module, variable validation, a precondition, a check block and tests.

**Where and cost:** your `tf-lab` Codespace and repository, GitHub in the browser, and your free HCP Terraform organization from the previous lab (about 40% web UI). The configuration manages one resource that counts towards the Free plan's 500 (`random_pet`). No cloud account or card. About 40 minutes.

## Before you start

- Your HCP Terraform organization and the `tf-lab` project from the previous lab.
- Your `tf-lab` repository is up to date: in the Codespace, `cd /workspaces/tf-lab && git checkout main && git pull`.

## 1. Write the capstone on a branch

1. Create a branch and the folders:

   ```bash
   cd /workspaces/tf-lab
   git checkout -b capstone
   mkdir -p 10-capstone/modules/stack 10-capstone/tests
   cd 10-capstone
   ```

2. The module. Minimum versions only, a validation rule and a precondition:

   ```bash
   cat > modules/stack/main.tf <<'EOF'
   terraform {
     required_version = ">= 1.17.0"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = ">= 3.9.0"
       }
     }
   }

   variable "environment" {
     description = "Environment name: dev, staging or prod."
     type        = string

     validation {
       condition     = contains(["dev", "staging", "prod"], var.environment)
       error_message = "environment must be dev, staging or prod."
     }
   }

   variable "replicas" {
     description = "How many app instances the stack describes."
     type        = number
     default     = 1
   }

   resource "random_pet" "name" {
     length = 2
     prefix = var.environment
   }

   resource "terraform_data" "app" {
     input = {
       name     = random_pet.name.id
       replicas = var.replicas
     }

     lifecycle {
       precondition {
         condition     = var.environment != "prod" || var.replicas >= 2
         error_message = "prod needs at least 2 replicas."
       }
     }
   }

   output "name" {
     description = "Generated stack name."
     value       = random_pet.name.id
   }

   output "replicas" {
     description = "Number of app instances."
     value       = terraform_data.app.output.replicas
   }
   EOF
   ```

3. The root configuration: pinned versions, the module from this repository, validated variables and a check block:

   ```bash
   cat > versions.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "~> 3.9"
       }
     }
   }
   EOF
   cat > main.tf <<'EOF'
   variable "environment" {
     description = "Environment for this workspace."
     type        = string
     default     = "prod"

     validation {
       condition     = contains(["dev", "staging", "prod"], var.environment)
       error_message = "environment must be dev, staging or prod."
     }
   }

   variable "replicas" {
     description = "How many app instances to run."
     type        = number
     default     = 2

     validation {
       condition     = var.environment != "prod" || var.replicas >= 2
       error_message = "prod needs at least 2 replicas."
     }
   }

   module "stack" {
     source = "./modules/stack"

     environment = var.environment
     replicas    = var.replicas
   }

   check "enough_replicas" {
     assert {
       condition     = var.replicas <= 5
       error_message = "More than 5 replicas: check the cost before applying."
     }
   }

   output "stack_name" {
     value = module.stack.name
   }

   output "replicas" {
     value = module.stack.replicas
   }
   EOF
   ```

   The `replicas` validation refers to another variable (`var.environment`), which Terraform allows in validation rules. The check block warns, without blocking, when someone asks for more than five replicas.

4. The tests:

   ```bash
   cat > tests/capstone.tftest.hcl <<'EOF'
   run "prod_defaults" {
     # apply mode: random and terraform_data create nothing outside Terraform
     command = apply

     assert {
       condition     = var.replicas == 2
       error_message = "prod should run 2 replicas by default."
     }

     assert {
       condition     = startswith(module.stack.name, "prod-")
       error_message = "The stack name should start with the environment."
     }
   }

   run "prod_rejects_one_replica" {
     command = plan

     variables {
       replicas = 1
     }

     expect_failures = [var.replicas]
   }

   run "rejects_unknown_environment" {
     command = plan

     variables {
       environment = "test"
     }

     expect_failures = [var.environment]
   }
   EOF
   ```

5. Run the same checks a pipeline would, locally:

   ```bash
   terraform fmt -check -recursive
   terraform init
   terraform validate
   terraform test
   rm -rf .terraform
   ```

   `validate` reports the configuration is valid, and `terraform test` ends with `3 passed, 0 failed.` (The tests run without a `cloud` block; you remove the local `.terraform` folder so it isn't confused with the workspace.) Keep `.terraform.lock.hcl`: commit it so HCP Terraform uses the same provider versions.

6. Commit and push the branch, without opening a pull request yet:

   ```bash
   cd /workspaces/tf-lab
   git add 10-capstone
   git commit -m "Capstone: stack module, validation, check and tests"
   git push -u origin capstone
   ```

## 2. Create a VCS-driven workspace

7. In HCP Terraform, open your organization and select **Workspaces**, then **New > Workspace** (or **New workspace**). Choose the project **tf-lab** and select **Create** if asked.
8. Choose **Version Control Workflow**. For the provider, choose **GitHub** and then **GitHub.com**. A GitHub window asks you to authorize HCP Terraform and to install its GitHub app: choose **Only select repositories**, pick `tf-lab`, and confirm. (If your organization offers only **GitHub.com (Custom)**, follow its on-screen steps to register an OAuth app in your GitHub settings and paste the client ID and secret.)
9. Select the `tf-lab` repository. On the settings page:
   - **Workspace name:** `tf-lab-capstone`
   - Open **Advanced options**:
     - **Terraform Working Directory:** `10-capstone`
     - **Apply Method:** **Manual apply** (the default)
     - **Automatic Run Triggering:** **Only trigger runs when files in specified paths change** (the working directory is included by default)
     - **VCS branch:** leave empty for the default branch (`main`)
     - **Automatic speculative plans:** ticked, so pull requests get plans
   - Select **Create** (or **Create workspace**).

   If HCP Terraform offers to start a first run now, skip it: `main` doesn't have the `10-capstone` folder yet.

## 3. Review a change in a pull request

10. On github.com, open your `tf-lab` repository. GitHub offers **Compare & pull request** for the `capstone` branch; select it (or go to **Pull requests > New pull request**, base `main`, compare `capstone`). Title: `Capstone stack`. Select **Create pull request**.
11. Wait a minute. In the pull request's checks, a status from HCP Terraform appears for `tf-lab-capstone`. When it finishes, select **Details**: HCP Terraform shows the **speculative plan**: `Plan: 2 to add, 0 to change, 0 to destroy.`, with `module.stack.random_pet.name` and `module.stack.terraform_data.app`. A speculative plan can never be applied; it is only for review.
12. Review it as a teammate would: two new resources, nothing destroyed, names starting with `prod-`. Then select **Merge pull request** and **Confirm merge** on GitHub.

## 4. Apply after merge, with confirmation

13. In HCP Terraform, open **tf-lab-capstone > Runs**. The merge to `main` started a run. When its plan finishes, the run waits with **Needs Confirmation**. Open it, check the plan matches what you reviewed, then select **Confirm & apply**, add a comment such as `Reviewed in the capstone pull request`, and select **Confirm plan**.
14. The run applies and finishes as **Applied**. On the workspace **Overview**, the outputs show `stack_name = "prod-..."` and `replicas = 2`.

## 5. A second change through review

15. Back in the Codespace, change the number of replicas on a new branch. The test asserts the default, so update it in the same change and run the tests before you push:

    ```bash
    cd /workspaces/tf-lab
    git checkout main && git pull
    git checkout -b more-replicas
    sed -i 's/  default     = 2/  default     = 3/' 10-capstone/main.tf
    sed -i 's/var.replicas == 2/var.replicas == 3/; s/run 2 replicas by default/run 3 replicas by default/' 10-capstone/tests/capstone.tftest.hcl
    cd 10-capstone && terraform init && terraform test && rm -rf .terraform && cd ..
    git commit -am "Capstone: 3 replicas"
    git push -u origin more-replicas
    ```

    `terraform test` ends with `3 passed, 0 failed.` If you skip the test change, the `prod_defaults` run fails: exactly what a test should catch.

16. Open a pull request for `more-replicas` and open the speculative plan from its check. It shows only `module.stack.terraform_data.app` changing, with `replicas` going from `2` to `3`, and nothing added or destroyed. Merge it, then confirm and apply the run in HCP Terraform as before. The output `replicas` becomes `3`.

## 6. Production checklist, then clean up

17. Go through the checklist for your workspace and note where each item is met:
    - State is remote, locked and encrypted (HCP Terraform).
    - Terraform and provider versions are pinned, and the lock file is committed.
    - Every change came through a pull request with a plan, and applies need confirmation.
    - Inputs are validated, assumptions are checked (precondition, check block), and tests run before merge.
    - No secrets in the repository.
18. Destroy: in the workspace, open **Settings > Destruction and Deletion**, select **Queue destroy plan**, confirm with the workspace name, then **Confirm & apply** the destroy run. It ends with `2 destroyed`.
19. On the same page, delete the workspace, and in GitHub you can remove the HCP Terraform app's access to the repository under your account **Settings > Applications** if you don't need it any more.

## Check your work

- The first pull request showed an HCP Terraform speculative plan check.
- Merging started a run that applied only after you selected **Confirm & apply**.
- The second pull request's plan showed only the `replicas` change.
- The destroy run finished.

## Clean up

- Destroy the workspace's resources and delete the workspace (steps 18 and 19). You can delete the free HCP Terraform organization in its **Settings** if you are done with it.
- You have finished the labs: delete the Codespace (**Code > Codespaces**, **...**, **Delete**) so it stops using your allowance. Your `tf-lab` repository stays, with every lab's code.
