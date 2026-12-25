# Lab: Exam drill: predict the plan, then prove it

**Goal:** apply a small configuration of containers, a network and random names, then make ten short changes. For each one, write down the plan you expect before you run it, compare it with the real plan, and turn every surprise into a gap list for your last days of revision.

**Where and cost:** your `tf-assoc-lab` GitHub Codespace with Terraform 1.12.2 and Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-assoc-lab` Codespace. `docker ps` shows no containers from earlier labs.
- The rule for every change: **write your prediction first**. Say whether each resource is created, updated in place, replaced, destroyed, moved or not touched, give the `Plan:` line you expect (`X to add, Y to change, Z to destroy`), or say that you expect an error.

## 1. Apply the starting configuration

1. Create the folder and the configuration:

   ```bash
   mkdir -p /workspaces/tf-assoc-lab/12-drill && cd /workspaces/tf-assoc-lab/12-drill
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
       random = {
         source  = "hashicorp/random"
         version = "~> 3.7"
       }
     }
   }

   provider "docker" {}

   resource "random_pet" "suffix" {
     length = 2
   }

   resource "docker_network" "drill" {
     name = "drill-net"
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   resource "docker_container" "web" {
     count = 3

     name  = "drill-web-${count.index}"
     image = docker_image.nginx.image_id

     networks_advanced {
       name = docker_network.drill.name
     }
   }

   resource "docker_container" "cache" {
     name  = "drill-cache-${random_pet.suffix.id}"
     image = docker_image.nginx.image_id

     networks_advanced {
       name = docker_network.drill.name
     }
   }

   output "cache_name" {
     value = docker_container.cache.name
   }
   EOF
   terraform init
   terraform apply
   ```

   Type `yes`. The apply ends with `Apply complete! Resources: 7 added, 0 changed, 0 destroyed.` and an output such as `cache_name = "drill-cache-probable-raven"`.
2. Create a predictions file with one row per change:

   ```bash
   cat > predictions.md <<'EOF'
   | # | Change | My prediction | Real plan | Match? |
   |---|---|---|---|---|
   | 1 | Rename cache to store | | | |
   | 2 | Add a moved block | | | |
   | 3 | count 3 to 2 | | | |
   | 4 | Add env to store | | | |
   | 5 | env plus create_before_destroy | | | |
   | 6 | Add depends_on | | | |
   | 7 | Rename the network with prevent_destroy | | | |
   | 8 | Output a password | | | |
   | 9 | random_pet length 2 to 3 | | | |
   | 10 | -replace one web container | | | |
   EOF
   ```

   Open `predictions.md` in the editor and keep it open next to the terminal.

## 2. Changes 1 to 3: addresses

For each change: run the edit command, write your prediction, then run `terraform plan` and fill in the **Real plan** column.

3. **Change 1.** Rename the `cache` resource to `store` (and the output's reference):

   ```bash
   sed -i 's/"docker_container" "cache"/"docker_container" "store"/; s/docker_container.cache.name/docker_container.store.name/' main.tf
   terraform plan
   ```

4. **Change 2.** Add a `moved` block, plan, and this time apply (type `yes`):

   ```bash
   cat > moved.tf <<'EOF'
   moved {
     from = docker_container.cache
     to   = docker_container.store
   }
   EOF
   terraform plan
   terraform apply
   ```

5. **Change 3.** Run two web containers instead of three, plan, and apply (type `yes`):

   ```bash
   sed -i 's/count = 3/count = 2/' main.tf
   terraform plan
   terraform apply
   ```

## 3. Changes 4 to 7: arguments, dependencies and lifecycle

Changes 4, 5 and 7 are plan-only: you save `main.tf` first and put it back afterwards.

6. **Change 4.** Add an environment variable to the `store` container:

   ```bash
   cp main.tf main.tf.bak
   sed -i 's/^  name *= "drill-cache-${random_pet.suffix.id}"$/&\n  env   = ["MODE=drill"]/' main.tf
   terraform plan
   ```

7. **Change 5.** Keep the change and add `create_before_destroy`:

   ```bash
   sed -i 's/^  env   = \["MODE=drill"\]$/&\n\n  lifecycle {\n    create_before_destroy = true\n  }/' main.tf
   terraform plan
   mv main.tf.bak main.tf
   ```

   Don't apply it. The last command puts `main.tf` back.
8. **Change 6.** Make `store` depend explicitly on the web containers, and plan:

   ```bash
   sed -i '/^  name *= "drill-cache-/a\  depends_on = [docker_container.web]' main.tf
   terraform plan
   ```

9. **Change 7.** Rename the network and protect it:

   ```bash
   cp main.tf main.tf.bak
   sed -i 's/^  name = "drill-net"$/  name = "drill-net-v2"\n\n  lifecycle {\n    prevent_destroy = true\n  }/' main.tf
   terraform plan
   mv main.tf.bak main.tf
   ```

## 4. Changes 8 to 10: outputs, cascades and forced replacement

10. **Change 8.** Add a generated password and output it:

    ```bash
    cat > secret.tf <<'EOF'
    resource "random_password" "admin" {
      length = 16
    }

    output "admin_password" {
      value = random_password.admin.result
    }
    EOF
    terraform plan
    ```

    Then predict again with `sensitive = true` on the output, plan and apply (type `yes`), and read the output:

    ```bash
    cat > secret.tf <<'EOF'
    resource "random_password" "admin" {
      length = 16
    }

    output "admin_password" {
      value     = random_password.admin.result
      sensitive = true
    }
    EOF
    terraform plan
    terraform apply
    terraform output
    terraform output -raw admin_password; echo
    ```

11. **Change 9.** Make the random name three words long, plan, and apply (type `yes`):

    ```bash
    sed -i 's/^  length = 2$/  length = 3/' main.tf
    terraform plan
    terraform apply
    ```

12. **Change 10.** Force a new `web[0]` without changing any code:

    ```bash
    terraform plan -replace='docker_container.web[0]'
    ```

## 5. Answer key

13. Compare your table with what the plans said:

    | # | Real plan | Why | Topic to rewatch if you missed it |
    |---|---|---|---|
    | 1 | `docker_container.cache will be destroyed` (`because docker_container.cache is not in configuration`), `docker_container.store will be created`: `1 to add, 0 to change, 1 to destroy` | State tracks objects by address | Inspecting and changing state: state commands, moved and removed blocks |
    | 2 | `docker_container.cache has moved to docker_container.store`: `0 to add, 0 to change, 0 to destroy` | `moved` updates the address in state | Same as 1 |
    | 3 | `docker_container.web[2] will be destroyed` (`because index [2] is out of range for count`): `0 to add, 0 to change, 1 to destroy` | `count` removes the highest index | count and for_each: many resources from one block |
    | 4 | `docker_container.store must be replaced`, `env ... # forces replacement`: `1 to add, 0 to change, 1 to destroy` | Some arguments can only be set when an object is created | Reading a plan: create, update in place, replace and destroy |
    | 5 | Same counts, but the symbol is `+/-` (`create replacement and then destroy`) instead of `-/+` | `create_before_destroy` reverses the order. Here an apply would fail: Docker container names must be unique, so the new container cannot start while the old one still has the name | The lifecycle block |
    | 6 | `No changes.` | `depends_on` changes only the order of operations, never the objects | Explicit dependencies: depends_on and the dependency graph |
    | 7 | The plan shows the replacement, then `Error: Instance cannot be destroyed` | `prevent_destroy` turns any plan that destroys the object into an error | The lifecycle block |
    | 8 | First `Error: Output refers to sensitive values`; with `sensitive = true`, `1 to add` and `+ admin_password = (sensitive value)`. `terraform output` shows `<sensitive>`, but `-raw` prints the 16 characters | `random_password.result` is sensitive; marking hides it in the CLI only, and state keeps it in plain text | Sensitive data in Terraform: sensitive values and what ends up in state |
    | 9 | `random_pet.suffix must be replaced` and `docker_container.store must be replaced`: `2 to add, 0 to change, 2 to destroy`, and `cache_name` becomes `(known after apply)` | A replaced resource gets new values, and everything that uses them in a create-only argument (here the container name) is replaced too | References, attributes and implicit dependencies |
    | 10 | `docker_container.web[0] will be replaced, as requested`: `1 to add, 0 to change, 1 to destroy` | `-replace` is the modern `terraform taint` | Destroying, targeting and replacing resources |

14. Create your gap list: one line for every row where your prediction was wrong or only half right.

    ```bash
    cat > gap-list.md <<'EOF'
    # Gap list

    - Change #: what I expected / what happened / topic to rewatch
    EOF
    ```

    Edit it in the editor so each miss has its own line. Review those topics, then run the drill again in a few days without looking at the answer key.
15. Commit the drill, including your notes:

    ```bash
    cd /workspaces/tf-assoc-lab
    git add 12-drill
    git commit -m "Lab: plan prediction drill and gap list"
    git push
    ```

## Check your work

- `predictions.md` has a prediction and the real plan for all ten changes.
- Every prediction was checked with a real `terraform plan`.
- `gap-list.md` lists each change you missed with the topic to rewatch.

## Clean up

- Destroy (type `yes`):

  ```bash
  cd /workspaces/tf-assoc-lab/12-drill
  terraform destroy
  ```

  It ends with `Destroy complete! Resources: 7 destroyed.` (two web containers, `store`, the network, the image, the pet name and the password).
- If this was your last lab, delete the Codespace now: **Code > Codespaces**, **...** next to it, **Delete**. Your `tf-assoc-lab` repository keeps every lab's code.
- Otherwise, stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
