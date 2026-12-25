# Lab: Run a configuration in HCP Terraform with the CLI-driven workflow

**Goal:** create a free HCP Terraform organization, a project and a CLI-driven workspace, move a configuration's local state into the workspace with the `cloud` block, run plans and applies remotely with variables from the workspace and from a variable set, then switch the workspace to local execution and see what changes.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace and the HCP Terraform web app in your browser (about 40% of the lab is in the web UI). The configuration only uses `random_pet` and `terraform_data`, so it needs no cloud credentials. The HCP Terraform Free plan covers this lab; check the current pricing page for its limits. No card. About 35 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace.
- An email address you can confirm. HCP Terraform pages change from time to time; if a label differs slightly, look for the closest match.

## 1. Create the organization, project and workspace

1. Go to `https://app.terraform.io` and sign up, or sign in if you have an account. Confirm your email address from the message HCP Terraform sends.
2. Create an organization (on the **Organizations** page, **Create organization**):
   - **Organization name:** a unique name such as `tf-assoc-` followed by your GitHub user name
   - **Email address:** yours

   Select **Create organization**. If HCP Terraform asks how you want to start, you can skip that page.
3. In the left menu, open **Projects** and create a new project named `tf-assoc`. A project groups workspaces, and team access and variable sets can be granted to a whole project.
4. Create the workspace: select **New > Workspace**, choose the project **tf-assoc**, then choose **CLI-Driven Workflow**. Fill in:
   - **Workspace name:** `tf-assoc-cli`

   Select **Create** (or **Create workspace**). The workspace overview opens and shows an example `cloud` block.
5. Pin the workspace to the exam's Terraform version, because the configuration requires 1.12: in the workspace, open **Settings > General**, set **Terraform Version** to `1.12.2`, and select **Save settings** at the bottom of the page.

## 2. Apply locally first

6. Create the configuration and apply it with the local backend, passing the two variables on the command line:

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/11-hcp && cd /workspaces/tf-assoc-lab/11-hcp
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "~> 3.7"
       }
     }
   }

   variable "environment" {
     description = "Environment name, set as a workspace variable."
     type        = string
   }

   variable "owner" {
     description = "Owning team, set in a variable set."
     type        = string
   }

   resource "random_pet" "app" {
     length = 2
     prefix = var.environment
   }

   resource "terraform_data" "release" {
     input = {
       app   = random_pet.app.id
       owner = var.owner
     }
   }

   output "app_name" {
     value = random_pet.app.id
   }

   output "owner" {
     value = terraform_data.release.output.owner
   }
   EOF
   terraform init
   terraform apply -var environment=local -var owner=me
   ```

   Type `yes`. The apply ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`, `app_name = "local-..."` and `owner = "me"`. The state is in `terraform.tfstate` in this folder.

## 3. Log in and migrate the state

7. Log in from the Codespace:

   ```bash
   terraform login
   ```

   Terraform asks `Do you want to proceed?`. Type `yes`. It prints a URL on `app.terraform.io` for creating a token; open it in your browser, create the token (a short expiry such as 30 days is fine) and copy it. Paste it at the `Token for app.terraform.io:` prompt (nothing is shown) and press Enter. Terraform prints `Retrieved token for user` and your user name, and stores the token in `~/.terraform.d/credentials.tfrc.json`. Never commit or share that file.
8. Add the `cloud` block in its own file, with your organization name:

   ```bash
   read -p "Your HCP Terraform organization name: " TFC_ORG
   cat > cloud.tf <<EOF
   terraform {
     cloud {
       organization = "${TFC_ORG}"

       workspaces {
         project = "tf-assoc"
         name    = "tf-assoc-cli"
       }
     }
   }
   EOF
   cat cloud.tf
   ```

   The `cloud` block is not a `backend` block: it connects the configuration to an HCP Terraform workspace that stores state and, by default, runs Terraform for you.
9. Initialise:

   ```bash
   terraform init
   ```

   Terraform prints `Initializing HCP Terraform...`, explains that it can copy your current workspace state to the configured HCP Terraform workspace, and asks `Do you wish to proceed?`. Type `yes`. It ends with `HCP Terraform has been successfully initialized!`. Unlike a change of backend, you don't need `-migrate-state`: init offers the copy itself.
10. In the browser, open **tf-assoc-cli > States**: one state version, created by the migration. Back in the terminal, delete the old local files so nobody uses them by mistake:

    ```bash
    rm -f terraform.tfstate terraform.tfstate.backup
    ```

## 4. Variables and a remote run

11. Plan:

    ```bash
    terraform plan
    ```

    The output starts with `Running plan in HCP Terraform. Output will stream here.` and a link to the run. Your configuration was uploaded and the plan runs on HCP Terraform's workers. It fails with `Error: No value for required variable` for `environment` and `owner`: a remote run doesn't see the `-var` values you typed earlier.
12. Add a workspace variable. In the workspace, open **Variables**, and under **Workspace variables** select **Add variable**:
    - Category: **Terraform variable**
    - **Key:** `environment`
    - **Value:** `staging`

    Select **Save variable**.
13. Add a variable set, which can serve many workspaces. Open the organization's **Settings** (left menu), then **Variable sets**, and select **Create variable set**:
    - **Name:** `tf-assoc-common`
    - Scope: **Apply to specific projects, Stacks, or workspaces**, and choose the project **tf-assoc** (every workspace in it, including the one you create in the next lab, gets the set)
    - Select **Add variable**: **Terraform variable**, **Key** `owner`, **Value** `platform-team`, then **Save variable**

    Select **Create variable set**. Back on the workspace's **Variables** page, the set appears under **Variable sets**.
14. Apply:

    ```bash
    terraform apply
    ```

    The run streams from HCP Terraform. The plan shows `random_pet.app must be replaced` (its prefix changes from `local` to `staging`) and `terraform_data.release will be updated in-place` with `owner = "me" -> "platform-team"`: `Plan: 1 to add, 1 to change, 1 to destroy.` Terraform asks `Do you want to perform these actions in workspace "tf-assoc-cli"?`. Before you answer, open the run link in the browser: the run waits for confirmation there too. Type `yes` in the terminal. The apply ends with `app_name = "staging-..."` and `owner = "platform-team"`.

    Exam check: a workspace variable and a variable set both define `owner`. Which wins? **The workspace variable**: it overrides a variable set value with the same key and type.

## 5. Switch to local execution

15. In the workspace, open **Settings > General**, set **Execution Mode** to **Local**, and select **Save settings**.
16. Plan again:

    ```bash
    terraform plan
    ```

    This time there is no `Running plan in HCP Terraform` line: the plan runs in the Codespace, and it fails with `Error: No value for required variable` again. In local execution mode, HCP Terraform only stores the state; workspace variables and variable sets are not used. Pass the values yourself:

    ```bash
    terraform plan -var environment=staging -var owner=platform-team
    ```

    It reports `No changes. Your infrastructure matches the configuration.`: the state still comes from HCP Terraform.
17. Set **Execution Mode** back to the default (**Project Default**, or **Remote**) and **Save settings**.

## 6. Read the history

18. In the workspace, open:
    - **Runs:** the failed remote plan and the applied run, each with its plan and apply logs, who started it and from where (the CLI).
    - **States:** two state versions, one from the migration and one from the apply. Select one to see its serial and the resources and outputs it holds.
19. Commit the configuration. The token lives in your home folder and the variables in HCP Terraform, so nothing secret is in the folder:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 11-hcp
    git commit -m "Lab: HCP Terraform CLI-driven workspace"
    git push
    ```

## Check your work

- The workspace's **Runs** list shows the remote plan and the applied run.
- **States** shows the state versions stored in HCP Terraform, and the local state files are gone.
- The outputs show `staging-...` (from the workspace variable) and `platform-team` (from the variable set).

## Clean up

- In the workspace, open **Settings > Destruction and Deletion**, select **Queue destroy plan**, and confirm with the workspace name. Open the destroy run under **Runs** and select **Confirm & apply**, then **Confirm plan**. It ends with 2 resources destroyed.
- On the same page, delete the workspace and confirm. **Keep the organization, the `tf-assoc` project and the `tf-assoc-common` variable set** for the next lab, and keep your `terraform login` token in the Codespace.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
