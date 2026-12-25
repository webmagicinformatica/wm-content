# Lab: Set up the exam lab in a Codespace with Terraform 1.12

**Goal:** create your own private repository `tf-assoc-lab`, give it a dev container with Terraform 1.12.2 (the version the Terraform Associate 004 exam tests) and Docker, open it in a GitHub Codespace, and run the core workflow once. Every later lab continues in this repository, one folder per lab.

**Where and cost:** a GitHub Codespace in your browser. Terraform and Docker run inside it, so you need no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page, and stop the Codespace when you take a break. About 25 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic command-line skills: `cd`, `ls`, `cat`.

## 1. Create the repository and its dev container

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `tf-assoc-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select **Add file > Create new file**. In the name box, type `.devcontainer/devcontainer.json` (typing the `/` creates the folder).
5. Paste this into the editor:

   ```json
   {
     "name": "tf-assoc-lab",
     "image": "mcr.microsoft.com/devcontainers/base:ubuntu-24.04",
     "features": {
       "ghcr.io/devcontainers/features/docker-in-docker:2": {},
       "ghcr.io/devcontainers/features/terraform:1": {
         "version": "1.12.2"
       }
     },
     "customizations": {
       "vscode": {
         "extensions": ["hashicorp.terraform"]
       }
     }
   }
   ```

   The file asks for an Ubuntu image with Docker running inside the Codespace and Terraform pinned to 1.12.2. Pinning the version means your labs behave exactly like the exam's version.
6. Select **Commit changes...**, keep **Commit directly to the main branch**, and select **Commit changes**.

## 2. Open the Codespace and check the tools

7. Select the green **Code** button, open the **Codespaces** tab and select **Create codespace on main**. VS Code opens in the browser after two or three minutes while the dev container is built.
8. If no terminal is open, open one with **Terminal > New Terminal** from the menu (the three-line icon at the top left). Check the tools:

   ```bash
   pwd
   terraform version
   docker version --format '{{.Server.Version}}'
   ```

   The first command prints `/workspaces/tf-assoc-lab`. The second prints `Terraform v1.12.2 on linux_amd64`, possibly with a note that a newer version exists: ignore it, 1.12 is the point. The third prints a Docker Engine version number. If `terraform` is not found, check the dev container file's path and use **Codespaces: Rebuild Container** from the command palette (`Ctrl+Shift+P`).
9. Turn on tab completion and reload the shell:

   ```bash
   terraform -install-autocomplete
   exec bash
   ```

   Type `terraform val` and press **Tab**: it completes to `terraform validate`.
10. List the commands:

    ```bash
    terraform -help
    ```

    The output shows **Main commands** (`init`, `validate`, `plan`, `apply`, `destroy`) and then **All other commands**. Find `taint` and `refresh` in the second list: they still exist in 1.12, but the exam treats them as legacy (`apply -replace` and `-refresh-only` are the current ways).

## 3. Write and run a first configuration

11. Create the folder and the configuration:

    ```bash
    mkdir -p 01-start && cd 01-start
    cat > main.tf <<'EOF'
    terraform {
      required_version = "~> 1.12.0"

      required_providers {
        random = {
          source  = "hashicorp/random"
          version = "~> 3.7"
        }
        local = {
          source  = "hashicorp/local"
          version = "~> 2.5"
        }
      }
    }

    resource "random_pet" "server" {
      length = 2
    }

    resource "local_file" "notes" {
      filename = "${path.module}/exam-notes.txt"
      content  = "Exam lab server: ${random_pet.server.id}\n"
    }

    output "server_name" {
      value = random_pet.server.id
    }
    EOF
    ```

    `required_version = "~> 1.12.0"` allows any 1.12.x release but not 1.13. `~> 3.7` on a provider allows 3.7 and any later 3.x, but not 4.0.
12. Run the workflow, typing `yes` when `apply` asks:

    ```bash
    terraform init
    terraform plan
    terraform apply
    ```

    `init` installs `hashicorp/random` and `hashicorp/local` and ends with `Terraform has been successfully initialized!`. The plan ends with `Plan: 2 to add, 0 to change, 0 to destroy.` The apply ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` and prints `server_name` with a random two-word name.

## 4. Look at what Terraform wrote

13. List the folder and the files Terraform created:

    ```bash
    ls -a
    ls .terraform/providers/registry.terraform.io/hashicorp
    cat .terraform.lock.hcl
    cat exam-notes.txt
    ```

    You see `.terraform/` (the downloaded providers, `local` and `random`), `.terraform.lock.hcl` (the exact provider versions and checksums), `terraform.tfstate` (the state) and the file the configuration created.
14. Plan again without changes: `terraform plan` reports `No changes. Your infrastructure matches the configuration.`
15. Answer these three exam-style questions before you read the answers:
    - Should `.terraform.lock.hcl` be committed? **Yes**: everyone then gets the same provider versions.
    - Should the `.terraform` folder be committed? **No**: `terraform init` recreates it.
    - Should `terraform.tfstate` be committed? **No**: it can hold secrets, and teams keep state in a remote backend.

## 5. Destroy and commit

16. Destroy, typing `yes` when asked:

    ```bash
    terraform destroy
    ```

    It ends with `Destroy complete! Resources: 2 destroyed.` and `exam-notes.txt` is gone.
17. Go to the repository root and add a `.gitignore`:

    ```bash
    cd /workspaces/tf-assoc-lab
    cat > .gitignore <<'EOF'
    .terraform/
    *.tfstate
    *.tfstate.*
    tfplan
    *.tfplan
    crash.log
    EOF
    ```

18. Commit and push:

    ```bash
    git add .gitignore 01-start
    git status --short
    git commit -m "Lab 1: first configuration on Terraform 1.12"
    git push
    ```

    `git status --short` lists `.gitignore`, `01-start/main.tf` and `01-start/.terraform.lock.hcl`, and nothing else.

## Check your work

- `terraform version` shows `Terraform v1.12.2`.
- The first apply created `exam-notes.txt`, and the second plan said `No changes`.
- `terraform destroy` removed both resources.
- The commit holds `main.tf` and `.terraform.lock.hcl` in `01-start`, but no state file and no `.terraform` folder.

## Clean up

- Already destroyed in step 16.
- Stop the Codespace when you take a break (**Code > Codespaces**, **...** next to it, **Stop codespace**): it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
