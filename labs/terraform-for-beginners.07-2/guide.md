# Lab: Version a module with Git tags and try CLI workspaces

**Goal:** release the web module as versions with Git tags, source it from Git with `?ref=`, upgrade dev before prod, mark an old input as `deprecated`, and compare CLI workspaces with the separate environment folders you already have.

**Where and cost:** your `tf-lab` Codespace with Docker and your private `tf-lab` repository on GitHub. No cloud account. About 25 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue from the module lab: `07-modules/envs/dev` and `envs/prod` are applied, and your work is committed and pushed (`git status` is clean).
- Codespaces signs Git in to GitHub for your repository, so Terraform can download a module from your private `tf-lab` repository without extra settings. `echo $GITHUB_USER` prints your GitHub user name; the commands below use it.

## 1. Release version 1.0.0

1. Tag the current module and push the tag:

   ```bash
   cd /workspaces/tf-lab
   git tag web-v1.0.0
   git push origin web-v1.0.0
   ```

   The tag names a fixed commit. Anyone who asks for `web-v1.0.0` gets exactly this code, even after the module changes. (The `web-` prefix keeps tags for different modules in one repository apart.)

2. Point prod at the tagged version in Git instead of the local folder:

   ```bash
   cd /workspaces/tf-lab/07-modules/envs/prod
   sed -i "s#source   = \"../../modules/web\"#source   = \"git::https://github.com/${GITHUB_USER}/tf-lab.git//07-modules/modules/web?ref=web-v1.0.0\"#" main.tf
   grep source main.tf
   terraform init
   terraform plan
   ```

   - `//07-modules/modules/web` selects a folder inside the repository; `?ref=web-v1.0.0` selects the tag.
   - Init prints `Downloading git::https://github.com/.../tf-lab.git?ref=web-v1.0.0 for web...`.
   - The plan reports `No changes`: the code at the tag is the same as the local copy you applied.

   The `version` argument works only for modules from a registry; for Git sources, the `ref` is the version.

## 2. Release version 1.1.0 and upgrade dev first

3. Change the module. Add a label with the module version to the container, and keep an old input name working while warning its users. Open `07-modules/modules/web/main.tf` and add this block inside `resource "docker_container" "this"`, just before `upload {`:

   ```hcl
   labels {
     label = "module-version"
     value = "1.1.0"
   }
   ```

   In the same file, change the `content` line of the `upload` block so it uses the old input when someone still sets it:

   ```hcl
   content = "<h1>${coalesce(var.title, var.message)}</h1><p>${local.container_name}</p>\n"
   ```

   Then add the old input, marked as deprecated, to the end of `variables.tf`:

   ```bash
   cd /workspaces/tf-lab/07-modules/modules/web
   cat >> variables.tf <<'EOF'

   variable "title" {
     description = "Old name for message. Use message instead."
     type        = string
     default     = null
     deprecated  = "The title variable is deprecated: use message instead."
   }
   EOF
   terraform fmt
   ```

4. Commit, tag and push version 1.1.0:

   ```bash
   cd /workspaces/tf-lab
   git add 07-modules/modules/web
   git commit -m "web module 1.1.0: version label, deprecate title"
   git tag web-v1.1.0
   git push && git push origin web-v1.1.0
   ```

5. Upgrade dev to the new version:

   ```bash
   cd /workspaces/tf-lab/07-modules/envs/dev
   sed -i "s#source = \"../../modules/web\"#source = \"git::https://github.com/${GITHUB_USER}/tf-lab.git//07-modules/modules/web?ref=web-v1.1.0\"#" main.tf
   terraform init
   terraform plan
   ```

   Init downloads `?ref=web-v1.1.0`. The plan replaces the dev container, because the new label can only be set when a container is created (`Plan: 1 to add, 0 to change, 1 to destroy.`). Apply it (`terraform apply`, `yes`).

6. Prod is still on 1.0.0 and unchanged: `cd ../prod && terraform plan` reports `No changes`. Check the label on the dev container:

   ```bash
   docker inspect dev-web --format '{{index .Config.Labels "module-version"}}'
   ```

   It prints `1.1.0`.

7. Dev looks good, so upgrade prod: change `web-v1.0.0` to `web-v1.1.0` in `envs/prod/main.tf`, then run `terraform init -upgrade` and `terraform apply` (`yes`). Both prod containers are replaced with the labelled version.

   When you change a module's `ref`, `terraform init` downloads the new code; `-upgrade` is needed for registry modules with version constraints, and does no harm here.

## 3. See the deprecation warning

8. In dev, use the old input name:

   ```bash
   cd /workspaces/tf-lab/07-modules/envs/dev
   sed -i 's/  message       = "Shop (development)"/  title         = "Shop (development)"/' main.tf
   terraform plan
   ```

   The plan works, and shows `Warning: Deprecated variable got a value`, pointing at the `title` line, with your message `The title variable is deprecated: use message instead.` Users get time to change before a future major version removes the input. Change it back: `sed -i 's/  title         = "Shop (development)"/  message       = "Shop (development)"/' main.tf`, then `terraform plan` reports no changes.

## 4. Try CLI workspaces in a scratch folder

9. Create a small configuration that uses `terraform.workspace` in a name:

   ```bash
   mkdir -p /workspaces/tf-lab/07-workspaces && cd /workspaces/tf-lab/07-workspaces
   cp ../04-config/versions.tf .
   cat > main.tf <<'EOF'
   resource "docker_image" "nginx" {
     name         = "nginx:1.29-alpine"
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "ws-${terraform.workspace}"
     image = docker_image.nginx.image_id
   }

   output "workspace" {
     value = terraform.workspace
   }
   EOF
   terraform init
   terraform workspace show
   ```

   You start in the workspace called `default`.

10. Create two workspaces and apply in each:

    ```bash
    terraform workspace new feature-a
    terraform apply -auto-approve
    terraform workspace new feature-b
    terraform apply -auto-approve
    terraform workspace list
    find . -name '*.tfstate'
    docker ps --format '{{.Names}}' | grep ws-
    ```

    `workspace new` creates a workspace and switches to it. `workspace list` marks the current one with `*`. Each workspace has its own state under `terraform.tfstate.d/feature-a/` and `terraform.tfstate.d/feature-b/`, and Docker runs `ws-feature-a` and `ws-feature-b`.

    Compare with your environment folders: workspaces share one configuration, one backend and the same credentials, and it is easy to apply in the wrong one. Separate folders, like `envs/dev` and `envs/prod`, make the difference visible in the code. Workspaces suit short-lived copies such as these feature environments.

## 5. Destroy and commit

11. Destroy both workspaces' resources, then delete the workspaces:

    ```bash
    terraform workspace select feature-a && terraform destroy -auto-approve
    terraform workspace select feature-b && terraform destroy -auto-approve
    terraform workspace select default
    terraform workspace delete feature-a
    terraform workspace delete feature-b
    ```

    Terraform refuses to delete a workspace whose state still tracks resources, which is why you destroy first.

12. Destroy both environments (type `yes` each time) and commit:

    ```bash
    cd /workspaces/tf-lab/07-modules/envs/dev && terraform destroy
    cd ../prod && terraform destroy
    cd /workspaces/tf-lab && git add -A 07-modules 07-workspaces && git commit -m "Lab 7b: module versions and workspaces" && git push
    ```

## Check your work

- prod ran `web-v1.0.0` while dev ran `web-v1.1.0` (the `module-version` label), then both ran `web-v1.1.0`.
- Setting `title` printed the deprecation warning.
- Each CLI workspace had its own state file under `terraform.tfstate.d`.
- `docker ps` shows no `dev-`, `prod-` or `ws-` containers at the end.

## Clean up

- Everything is destroyed in the last step; the tags stay in your repository.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
