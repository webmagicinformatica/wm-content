# Lab: VCS-driven workspaces, speculative plans and run triggers

**Goal:** connect a second GitHub repository to a VCS-driven HCP Terraform workspace, review a change through the speculative plan on a pull request, apply it by merging, read another workspace's outputs with the `tfe_outputs` data source, and chain the two workspaces with a run trigger.

**Where and cost:** GitHub and the HCP Terraform web app in your browser (about half of the lab), plus your `tf-assoc-lab` Codespace for the CLI-driven workspace. You use the free organization, the `tf-assoc` project and the `tf-assoc-common` variable set from the previous lab. The configurations use only `random_pet`, `terraform_data` and the `tfe` provider, so no cloud credentials are needed. The Free plan covers this lab; check the current pricing page for its limits. About 35 minutes.

## Before you start

- Your HCP Terraform organization, with the project `tf-assoc` and the variable set `tf-assoc-common` (it sets `owner` for every workspace in the project).
- In the Codespace, `11-hcp/` from the previous lab, still logged in with `terraform login`.

## 1. Create the repository and the VCS-driven workspace

1. On github.com, select **+ > New repository**: **Repository name** `tf-assoc-vcs`, **Private**, turn on **Add README**, then **Create repository**.
2. In the new repository, select **Add file > Create new file**, name it `main.tf`, and paste:

   ```hcl
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "~> 3.7"
       }
     }
   }

   variable "owner" {
     description = "Owning team, from the tf-assoc-common variable set."
     type        = string
   }

   resource "random_pet" "service" {
     length = 2
     prefix = "vcs"
   }

   output "service_name" {
     value = random_pet.service.id
   }

   output "owner" {
     value = var.owner
   }
   ```

   Select **Commit changes...**, keep **Commit directly to the main branch**, and select **Commit changes**.
3. In HCP Terraform, select **New > Workspace**, choose the project **tf-assoc**, then **Version Control Workflow**.
4. Choose **GitHub** (**GitHub.com**). A GitHub window asks you to authorize HCP Terraform and install its GitHub app: choose **Only select repositories**, pick `tf-assoc-vcs`, and confirm.
5. Select the `tf-assoc-vcs` repository. On the settings page:
   - **Workspace name:** `tf-assoc-vcs`
   - Open **Advanced options** and check that **Automatic speculative plans** is ticked and **VCS branch** is empty (the default branch, `main`).

   Select **Create** (or **Create workspace**). If HCP Terraform offers to start a run, skip it for now.
6. Open the workspace's **Settings > General**, set **Terraform Version** to `1.12.2`, and select **Save settings**. Under **Settings > Version Control**, the apply method is **Manual apply** by default: every run waits for someone to confirm it.
7. Start the first run: on the workspace, select **New run**, keep the plan-and-apply run type, and start it. The plan shows `Plan: 1 to add, 0 to change, 0 to destroy.` and the run waits with **Needs Confirmation**. Select **Confirm & apply**, add a comment if asked, and **Confirm plan**. The outputs show `service_name = "vcs-..."` and `owner = "platform-team"`, the value from the variable set.

## 2. Review a change in a pull request

8. In `tf-assoc-vcs` on GitHub, open `main.tf` and select the pencil icon (**Edit this file**). Change `length = 2` to `length = 3`. Select **Commit changes...**, choose **Create a new branch for this commit and start a pull request**, keep the suggested branch name, and select **Propose changes**, then **Create pull request**.
9. Wait a minute. In the pull request's checks, a status from HCP Terraform for your organization and `tf-assoc-vcs` appears. When it finishes, select **Details**: HCP Terraform shows a **speculative plan** with `random_pet.service must be replaced` (`length` forces replacement) and `Plan: 1 to add, 0 to change, 1 to destroy.` A speculative plan can never be applied: it is only for review.

   Exam check: can you run `terraform apply` from the CLI against a VCS-driven workspace? **No**: changes reach it through the repository, by merging. You can still run speculative plans from the CLI.
10. Select **Merge pull request** and **Confirm merge**.
11. In HCP Terraform, open **tf-assoc-vcs > Runs**. The merge to `main` started a run that now waits with **Needs Confirmation**. Open it, check the plan matches the speculative plan you reviewed, then **Confirm & apply** and **Confirm plan**. The run ends as **Applied** and `service_name` has three words after `vcs`.

## 3. Share outputs between workspaces

12. Recreate the CLI-driven workspace from the previous lab. In the Codespace:

    ```bash
    cd /workspaces/tf-assoc-lab/11-hcp
    terraform init
    ```

    The `cloud` block names `tf-assoc-cli`, which no longer exists, so init creates it in the `tf-assoc` project (with Terraform version 1.12.2, the CLI's version) and ends with `HCP Terraform has been successfully initialized!`.
13. In the browser, open **tf-assoc-cli > Variables** and add the **Terraform variable** `environment` with the value `staging` (**Save variable**). The variable set already supplies `owner`. Then apply from the Codespace (type `yes`):

    ```bash
    terraform apply
    ```

    The run ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` and `app_name = "staging-..."`.
14. Allow sharing: in **tf-assoc-cli > Settings > General**, under **Remote state sharing**, choose **Share with specific workspaces**, add `tf-assoc-vcs`, and select **Save settings**. This controls the built-in `terraform_remote_state` data source, which uses the run's own credentials. The `tfe_outputs` data source works differently: it calls the HCP Terraform API with whatever token you give the `tfe` provider, and these sharing settings don't apply to it.
15. Give the VCS workspace a token. In HCP Terraform, open your user menu, **Account settings > Tokens**, and create an API token with the description `tf-assoc-vcs outputs` and a short expiry. Copy it. In **tf-assoc-vcs > Variables**, select **Add variable**:
    - Category: **Environment variable**
    - **Key:** `TFE_TOKEN`
    - **Value:** the token
    - Tick **Sensitive**

    Select **Save variable**. The `tfe` provider reads `TFE_TOKEN`; inside an HCP Terraform run it does not pick up a token on its own. A sensitive value can be replaced but never read back.
16. In `tf-assoc-vcs` on GitHub, edit `main.tf` again on a new branch (as in step 8). Replace the whole file with this, and change `my-org` to your organization name:

    ```hcl
    terraform {
      required_version = "~> 1.12.0"

      required_providers {
        random = {
          source  = "hashicorp/random"
          version = "~> 3.7"
        }
        tfe = {
          source  = "hashicorp/tfe"
          version = "~> 0.84.0"
        }
      }
    }

    variable "owner" {
      description = "Owning team, from the tf-assoc-common variable set."
      type        = string
    }

    resource "random_pet" "service" {
      length = 3
      prefix = "vcs"
    }

    data "tfe_outputs" "cli" {
      organization = "my-org"
      workspace    = "tf-assoc-cli"
    }

    resource "terraform_data" "upstream" {
      input = data.tfe_outputs.cli.nonsensitive_values.app_name
    }

    output "service_name" {
      value = random_pet.service.id
    }

    output "owner" {
      value = var.owner
    }

    output "upstream_app" {
      value = terraform_data.upstream.output
    }
    ```

    `values` holds every output and is marked sensitive as a whole; `nonsensitive_values` holds only the outputs that are not sensitive, so you can use them freely.
17. Create the pull request, open the speculative plan from its check: `terraform_data.upstream will be created` with the `staging-...` name from the other workspace, `Plan: 1 to add, 0 to change, 0 to destroy.` (If it fails with `Unable to read workspace`, check the organization name and the `TFE_TOKEN` variable.) Merge it, then **Confirm & apply** the run. The output `upstream_app` shows the CLI workspace's `app_name`.

## 4. Chain the workspaces with a run trigger

18. In **tf-assoc-vcs > Settings > Run Triggers**, under **Source Workspaces**, choose `tf-assoc-cli` and select **Add workspace**. From now on, every successful apply in `tf-assoc-cli` queues a run in `tf-assoc-vcs`.
19. Change the upstream workspace from the Codespace (type `yes`):

    ```bash
    terraform apply -replace=random_pet.app
    ```

    The apply replaces the pet and prints a new `app_name`.
20. Open **tf-assoc-vcs > Runs**: a new run appears, started by the run trigger from `tf-assoc-cli`. Its plan updates `terraform_data.upstream` in place to the new name. It waits for confirmation, because runs from triggers are not applied automatically unless the workspace's auto-apply setting for run triggers is on. Select **Confirm & apply** and **Confirm plan**.

## 5. Review access and governance

21. Open **Projects > tf-assoc**: the project lists `tf-assoc-cli` and `tf-assoc-vcs`. In the organization's **Settings > Teams**, you see the **owners** team, which you belong to; a workspace's **Settings > Team Access** shows which teams can use it.
22. Note what you used and what you didn't. Projects, workspaces, VCS connections, speculative plans, variable sets and run triggers all worked on the Free plan. Features such as policy enforcement (Sentinel or OPA policy sets), run tasks, fine-grained team permissions and health assessments may need a paid plan; check the current pricing page.

## Check your work

- The pull request in `tf-assoc-vcs` showed an HCP Terraform speculative plan.
- The merge started a run that applied after you confirmed it.
- The apply in `tf-assoc-cli` started a run in `tf-assoc-vcs` through the run trigger, and `upstream_app` follows the new name.

## Clean up

- In **tf-assoc-vcs**, then in **tf-assoc-cli**, open **Settings > Destruction and Deletion**, select **Queue destroy plan**, confirm with the workspace name, and **Confirm & apply** each destroy run. Then delete both workspaces on the same page.
- Delete the `tf-assoc` project (now empty) from its settings, and the variable set from the organization's **Settings > Variable sets**. You can delete the organization from its **Settings** if you are done with HCP Terraform.
- In **Account settings > Tokens**, delete the `tf-assoc-vcs outputs` token. In the Codespace, `terraform logout` removes the saved login. On GitHub you can delete `tf-assoc-vcs` and remove the HCP Terraform app's access under your account's **Settings > Applications**.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
