# Lab: Move a configuration to HCP Terraform and run it remotely

**Goal:** create a free HCP Terraform organization, log in from the Codespace, connect a configuration with the `cloud` block, run plans and applies remotely from the CLI, set normal and sensitive workspace variables in the web UI, and destroy from the UI.

**Where and cost:** your `tf-lab` Codespace and the HCP Terraform web app in your browser (about 40% of the lab is in the web UI). The Free plan covers this lab: it allows up to 500 managed resources, and this configuration has one (`random_pet`; `terraform_data` doesn't count). No cloud account or card. About 35 minutes.

## Before you start

- Continue in your `tf-lab` Codespace.
- An email address you can confirm. HCP Terraform labels and pages change from time to time; if a label differs slightly, look for the closest match.

## 1. Create your HCP Terraform organization and project

1. Go to `https://app.terraform.io` and select **Sign up** (or sign in if you already have an account). Follow the prompts and confirm your email address from the message HCP Terraform sends.
2. On the **Organizations** page, select **Create organization**. Fill in:
   - **Organization name:** a unique name such as `tf-lab-` followed by your GitHub user name (for example `tf-lab-octo-dev`)
   - **Email address:** yours

   Select **Create organization**. If you are asked how you want to start (with a workflow choice), you can skip it: the CLI creates the workspace for you.
3. In the left menu, open **Projects** and select **New project** (or **Create a project**). Name it `tf-lab` and create it. Projects group workspaces and carry team permissions.

## 2. Log in from the Codespace

4. In the Codespace terminal:

   ```bash
   terraform login
   ```

   Terraform says it will request an API token for `app.terraform.io` using your browser, and asks `Do you want to proceed?`. Type `yes`. It prints a URL ending in `/app/settings/tokens?source=terraform-login`. Open it (Codespaces may not open a browser for you), select **Generate token**, keep the default expiry or choose a short one such as 30 days, and copy the token.
5. Paste the token at the `Token for app.terraform.io:` prompt and press Enter (nothing is shown while you paste). Terraform prints `Retrieved token for user` followed by your user name. The token is stored in plain text in `~/.terraform.d/credentials.tfrc.json` in the Codespace: never commit or share it.

## 3. Connect a configuration with the cloud block

6. Create the folder and the configuration. It needs no cloud credentials: `random_pet` makes a name, and `terraform_data` stores a value.

   ```bash
   mkdir -p /workspaces/tf-lab/10-hcp && cd /workspaces/tf-lab/10-hcp
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.17"

     required_providers {
       random = {
         source  = "hashicorp/random"
         version = "~> 3.9"
       }
     }
   }

   variable "team" {
     description = "Team that owns this stack."
     type        = string
     default     = "platform"
   }

   variable "api_token" {
     description = "A pretend secret, set in the workspace as a sensitive variable."
     type        = string
     sensitive   = true
   }

   resource "random_pet" "stack" {
     length = 2
     prefix = var.team
   }

   resource "terraform_data" "release" {
     input = {
       stack     = random_pet.stack.id
       token_set = length(var.api_token) > 0
     }
   }

   output "stack_name" {
     value = random_pet.stack.id
   }

   output "token_set" {
     value = terraform_data.release.output.token_set
   }
   EOF
   ```

7. Add the `cloud` block in its own file, with your organization name:

   ```bash
   read -p "Your HCP Terraform organization name: " TFC_ORG
   cat > cloud.tf <<EOF
   terraform {
     cloud {
       organization = "${TFC_ORG}"

       workspaces {
         project = "tf-lab"
         name    = "tf-lab-cli"
       }
     }
   }
   EOF
   cat cloud.tf
   ```

   The `cloud` block isn't a `backend` block: it connects this configuration to an HCP Terraform workspace, which stores the state and runs Terraform for you. Only one `terraform` block may hold it.

8. Initialise:

   ```bash
   terraform init
   ```

   Init reports that HCP Terraform has been successfully initialized, and creates the workspace `tf-lab-cli` in the project `tf-lab` because it didn't exist. In the browser, open **Projects > tf-lab**: the workspace is there, with the **CLI-driven** workflow.

## 4. Run remotely and add variables

9. Plan:

   ```bash
   terraform plan
   ```

   The output starts with `Running plan in HCP Terraform. Output will stream here.` and a link `To view this run in a browser, visit: https://app.terraform.io/app/<your-org>/tf-lab-cli/runs/run-...`. Your files were uploaded and the plan ran on HCP Terraform's workers, not in the Codespace. It fails with `Error: No value for required variable` for `api_token`: remote runs don't read your shell's variables.

10. In the browser, open the workspace **tf-lab-cli > Variables**. Under **Workspace variables**, select **Add variable**:
    - **Variable category:** **Terraform variable**
    - **Key:** `api_token`
    - **Value:** any text, such as `pretend-token-123`
    - Tick **Sensitive**
    - Select **Add variable**.

    Add a second one: **Terraform variable**, **Key** `team`, **Value** `web`, not sensitive. After saving, the sensitive value can't be read back in the UI or the API, only replaced.

11. Back in the terminal, apply:

    ```bash
    terraform apply
    ```

    The plan now succeeds and shows `random_pet.stack` with prefix `web` and `terraform_data.release`. Type `yes`. The apply runs remotely too, and ends with the outputs, such as `stack_name = "web-..."` and `token_set = true`.

12. Look at the run and the state in the UI:
    - **Runs:** two runs (the failed plan and the applied run), each with its plan and apply logs.
    - **States:** one state version, with the resources and outputs. The state lives in HCP Terraform now; there is no `terraform.tfstate` in your folder (`ls` shows none).
    - **Overview:** the latest run, resource count and outputs.

## 5. Destroy from the UI and tidy up

13. In the workspace, open **Settings > Destruction and Deletion** and select **Queue destroy plan**. Confirm with the workspace name when asked. A destroy run appears under **Runs**; open it and select **Confirm & apply** (add a comment if asked, then **Confirm plan**). It ends with `2 destroyed`.
14. On the same settings page, select **Delete from HCP Terraform** (or **Delete workspace**) and confirm. You can keep the free organization and project for the capstone lab.
15. Commit the configuration (it contains no secrets: the token is in your home folder and the sensitive value is in HCP Terraform):

    ```bash
    cd /workspaces/tf-lab && git add 10-hcp && git commit -m "Lab 10: HCP Terraform CLI-driven workspace" && git push
    ```

## Check your work

- The workspace `tf-lab-cli` exists in your `tf-lab` project with the CLI-driven workflow.
- Its run history shows a remote plan and apply started from the Codespace.
- The outputs used your workspace variables (`stack_name` starts with `web-`, `token_set = true`).
- The destroy run finished with `2 destroyed`.

## Clean up

- Destroyed and deleted in the last steps. Keep the free organization and the `tf-lab` project for the capstone, or delete the organization in **Settings** if you are done.
- To remove the saved login from the Codespace: `terraform logout`.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money on the Free plan and within the free monthly Codespaces allowance.
