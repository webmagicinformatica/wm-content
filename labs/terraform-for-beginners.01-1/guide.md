# Lab: Set up the Terraform lab in a Codespace and run your first apply

**Goal:** create your own private repository `tf-lab`, give it a dev container with Terraform 1.17 and Docker, open it in a GitHub Codespace, and run the whole Terraform workflow once on a tiny configuration. Every later lab continues in this repository, one folder per lab.

**Where and cost:** a GitHub Codespace in your browser. Terraform and Docker run inside the Codespace, so you need no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page, and stop the Codespace when you take a break. About 25 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic command-line skills: `cd`, `ls`, `cat`.

## 1. Create the repository and its dev container

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `tf-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select **Add file > Create new file**. In the name box, type `.devcontainer/devcontainer.json` (typing the `/` creates the folder).
5. Paste this into the editor:

   ```json
   {
     "name": "tf-lab",
     "image": "mcr.microsoft.com/devcontainers/base:ubuntu-24.04",
     "features": {
       "ghcr.io/devcontainers/features/docker-in-docker:2": {},
       "ghcr.io/devcontainers/features/terraform:1": {
         "version": "1.17.3"
       }
     },
     "customizations": {
       "vscode": {
         "extensions": ["hashicorp.terraform"]
       }
     }
   }
   ```

   The file asks for an Ubuntu image with two extras: Docker running inside the Codespace, and Terraform 1.17.3. The extension adds HCL highlighting and completion in the editor.
6. Select **Commit changes...**, keep **Commit directly to the main branch**, and select **Commit changes**.

## 2. Open the Codespace and check the tools

7. Select the green **Code** button, open the **Codespaces** tab and select **Create codespace on main**. VS Code opens in the browser after two or three minutes while the dev container is built.
8. If no terminal is open, open one with **Terminal > New Terminal** from the menu (the three-line icon at the top left). Check the tools:

   ```bash
   pwd
   terraform version
   docker version --format '{{.Server.Version}}'
   ```

   The first command prints `/workspaces/tf-lab`. The second prints `Terraform v1.17.3 on linux_amd64`. The third prints a Docker Engine version number. If `terraform` is not found, the dev container file was not picked up: check its path, then use **Codespaces: Rebuild Container** from the command palette (`Ctrl+Shift+P`).
9. Turn on tab completion for Terraform commands, then reload the shell:

   ```bash
   terraform -install-autocomplete
   exec bash
   ```

   Type `terraform pl` and press **Tab**: it completes to `terraform plan`. (If the first command says completion is already installed, that is fine.)

## 3. Write your first configuration

10. Keep Terraform's working files out of Git from the start. Create `.gitignore` in the repository root:

    ```bash
    cat > .gitignore <<'EOF'
    # Terraform working files: never commit these
    .terraform/
    *.tfstate
    *.tfstate.*
    *.tfplan
    tfplan
    crash.log
    EOF
    ```

11. Create the first lab folder and its configuration:

    ```bash
    mkdir -p 01-first && cd 01-first
    cat > main.tf <<'EOF'
    terraform {
      required_version = "~> 1.17"

      required_providers {
        random = {
          source  = "hashicorp/random"
          version = "~> 3.9"
        }
        local = {
          source  = "hashicorp/local"
          version = "~> 2.9"
        }
      }
    }

    resource "random_pet" "name" {
      length = 2
    }

    resource "local_file" "hello" {
      filename = "${path.module}/hello.txt"
      content  = "Hello from Terraform, ${random_pet.name.id}\n"
    }

    output "pet_name" {
      value = random_pet.name.id
    }
    EOF
    ```

    `random_pet` makes a random two-word name. `local_file` writes a file whose content uses that name, so Terraform knows to create the name first.

## 4. Run the workflow

12. Initialise the folder:

    ```bash
    terraform init
    ```

    Terraform downloads the random and local providers and ends with `Terraform has been successfully initialized!`.
13. Preview the changes:

    ```bash
    terraform plan
    ```

    The plan shows `random_pet.name will be created` and `local_file.hello will be created`, and ends with `Plan: 2 to add, 0 to change, 0 to destroy.` Nothing has changed yet.
14. Apply, and type `yes` when asked:

    ```bash
    terraform apply
    ```

    It ends with `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` and prints `pet_name = "..."` with your random name.
15. Look at what Terraform made:

    ```bash
    cat hello.txt
    ls -a
    ls .terraform/providers/registry.terraform.io/hashicorp
    cat .terraform.lock.hcl
    grep -A3 '"type": "random_pet"' terraform.tfstate
    ```

    `hello.txt` greets you by the random name. The `.terraform` folder holds the downloaded providers (`local` and `random`). The lock file records the exact provider versions and their checksums. `terraform.tfstate` is the state: Terraform's record of the two objects it now manages.
16. Plan again without changing anything:

    ```bash
    terraform plan
    ```

    It reports `No changes. Your infrastructure matches the configuration.` Running the same configuration twice changes nothing.

## 5. Change, destroy and commit

17. Change the greeting, then plan:

    ```bash
    sed -i 's/Hello from Terraform/Hi again from Terraform/' main.tf
    terraform plan
    ```

    The plan says `local_file.hello must be replaced`, marks `content` with `# forces replacement`, and ends with `Plan: 1 to add, 0 to change, 1 to destroy.` A local file can't be edited in place by this provider, so Terraform replaces it. The random name is not touched.
18. Apply it (`terraform apply`, then `yes`) and run `cat hello.txt` to see the new greeting.
19. Remove everything this configuration created, typing `yes` when asked:

    ```bash
    terraform destroy
    ```

    It ends with `Destroy complete! Resources: 2 destroyed.` and `hello.txt` is gone.
20. Commit your work from the repository root:

    ```bash
    cd /workspaces/tf-lab
    git add .gitignore 01-first
    git status --short
    git commit -m "Lab 1: first Terraform configuration"
    git push
    ```

    `git status --short` lists `.gitignore`, `01-first/main.tf` and `01-first/.terraform.lock.hcl`, and nothing else: no state file and no `.terraform` folder.

## Check your work

- `terraform version` shows `Terraform v1.17.3`.
- The first apply created `hello.txt` with the random name, and the second plan said `No changes`.
- `terraform destroy` removed both resources.
- The commit on GitHub contains `main.tf` and `.terraform.lock.hcl` in `01-first`, and no `terraform.tfstate`.

## Clean up

- Already destroyed in the last steps.
- Stop the Codespace when you take a break (**Code > Codespaces**, **...** next to it, **Stop codespace**): it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
