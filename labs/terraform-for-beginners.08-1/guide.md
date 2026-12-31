# Lab: Import a container made by hand and debug with TF_LOG

**Goal:** bring objects that someone created by hand under Terraform management with `import` blocks and generated configuration, learn to read an import plan before trusting it, and find the cause of a failing run in Terraform's debug log.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace. Earlier stacks are destroyed; `docker ps` shows no lab containers.

## 1. A colleague's hand-made setup

1. Create a volume, a network and a container by hand, as a colleague might have done during a busy week:

   ```bash
   docker volume create reports-data
   docker network create --subnet 172.30.0.0/24 reports-net
   docker run -d --name reports-web --network reports-net \
     -v reports-data:/usr/share/nginx/html -p 8095:80 nginx:1.29-alpine
   sleep 2
   curl -s localhost:8095 | grep '<title>'
   ```

   curl prints `<title>Welcome to nginx!</title>`. Terraform knows nothing about these three objects yet.

## 2. Import the volume and the network

2. Create the folder, the provider requirements and two import blocks. Each resource's documentation on the Terraform Registry gives its import ID format: a volume's ID is its name, and a network's is its full ID, which `docker network inspect` prints. The heredoc below is unquoted, so the shell fills the ID in:

   ```bash
   mkdir -p /workspaces/tf-lab/08-import && cd /workspaces/tf-lab/08-import
   cp ../04-config/versions.tf .
   cat > imports.tf <<EOF
   import {
     to = docker_volume.reports
     id = "reports-data"
   }

   import {
     to = docker_network.reports
     id = "$(docker network inspect -f '{{.Id}}' reports-net)"
   }
   EOF
   cat imports.tf
   terraform init
   ```

3. Let Terraform write the starting configuration for you:

   ```bash
   terraform plan -generate-config-out=generated.tf
   ```

   The plan shows `docker_network.reports will be imported` and `docker_volume.reports will be imported`, each with `(config will be generated)`, then `Plan: 2 to import, 0 to add, 0 to change, 0 to destroy.` and a warning that configuration generation is experimental. Nothing is imported yet: a plan never changes anything.

4. Read `generated.tf`. It lists every argument the provider reported, including defaults such as `driver = "bridge"` and empty maps. Tidy it into a short `main.tf` that keeps only what matters, then delete the generated file:

   ```bash
   cat generated.tf
   cat > main.tf <<'EOF'
   resource "docker_volume" "reports" {
     name = "reports-data"
   }

   resource "docker_network" "reports" {
     name = "reports-net"

     ipam_config {
       subnet  = "172.30.0.0/24"
       gateway = "172.30.0.1"
     }
   }
   EOF
   rm generated.tf
   terraform plan
   ```

   The plan still shows only the two imports: `Plan: 2 to import, 0 to add, 0 to change, 0 to destroy.` If it showed a change or a replacement, your tidy configuration would differ from the real object, and you would fix the configuration before applying.

5. Apply (type `yes`), then plan again:

   ```bash
   terraform apply
   terraform plan
   ```

   The apply reports `Apply complete! Resources: 2 imported, 0 added, 0 changed, 0 destroyed.` The second plan says `No changes. Your infrastructure matches the configuration.`: the volume and network are now managed by Terraform, untouched.

## 3. Read the container's import plan before trusting it

6. A container's import ID is its full ID. Write an import block with it and generate configuration again:

   ```bash
   cat > imports.tf <<EOF
   import {
     to = docker_container.reports
     id = "$(docker inspect -f '{{.Id}}' reports-web)"
   }
   EOF
   cat imports.tf
   terraform plan -generate-config-out=container.tf
   terraform plan
   ```

   (This heredoc is not quoted, so the shell fills in the container's ID.) Read the second plan carefully: `docker_container.reports must be replaced`, `# Warning: this will destroy the imported resource`, and `Plan: 1 to import, 1 to add, 0 to change, 1 to destroy.` This provider can't read back every setting of a running container (its environment, ports and volumes), so the generated configuration doesn't match and applying would destroy and recreate the container. **Don't apply.** Always read an import plan: an import should end with no changes.

7. Your team decides to replace the hand-made container with one that Terraform defines, in a quiet moment. Remove the import attempt, remove the hand-made container, and describe the container properly, using the imported network and volume:

   ```bash
   rm imports.tf container.tf
   docker rm -f reports-web
   cat >> main.tf <<'EOF'

   resource "docker_image" "nginx" {
     name         = "nginx:1.29-alpine"
     keep_locally = true
   }

   resource "docker_container" "reports" {
     name  = "reports-web"
     image = docker_image.nginx.image_id

     networks_advanced {
       name = docker_network.reports.name
     }

     ports {
       internal = 80
       external = 8095
     }

     volumes {
       volume_name    = docker_volume.reports.name
       container_path = "/usr/share/nginx/html"
     }
   }
   EOF
   terraform apply
   sleep 2
   curl -s localhost:8095 | grep '<title>'
   ```

   Type `yes`. The apply adds 2 resources (the image and the container), and curl prints the nginx title again, now from a container Terraform manages.

## 4. Debug a failing run with TF_LOG

8. Break the provider configuration on purpose by pointing it at a Docker socket that doesn't exist:

   ```bash
   cp versions.tf versions.tf.bak
   sed -i 's#provider "docker" {}#provider "docker" {\n  host = "unix:///var/run/docker-missing.sock"\n}#' versions.tf
   terraform plan
   ```

   The plan fails with `Error: failed to create Docker client` and mentions `docker-missing.sock`. Read the error first: it often says enough.

9. Turn on debug logging and write it to a file:

   ```bash
   export TF_LOG=DEBUG
   export TF_LOG_PATH=terraform.log
   terraform plan
   grep -c '\[DEBUG\]' terraform.log
   grep -n 'docker-missing' terraform.log | head -3
   ```

   The log has dozens of `[DEBUG]` lines about loading the configuration, starting the provider plugin and walking the graph, and `[ERROR]` lines from `provider.terraform-provider-docker` with the failing socket. In a real problem, this is where you see the provider's API requests and responses.

10. Log only the provider, at the most detailed level:

    ```bash
    unset TF_LOG
    export TF_LOG_PROVIDER=TRACE
    export TF_LOG_PATH=provider.log
    terraform plan
    grep -c '\[TRACE\]' provider.log
    ```

    `TF_LOG_PROVIDER` (and `TF_LOG_CORE`) set the level for one side only. Logs can contain secrets, so never paste them publicly without reading them first.

11. Turn logging off, restore the provider configuration, and delete the logs:

    ```bash
    unset TF_LOG TF_LOG_PROVIDER TF_LOG_PATH
    mv versions.tf.bak versions.tf
    rm -f terraform.log provider.log
    terraform plan
    ```

    The plan works again and reports `No changes`.

## 5. Destroy and commit

12. Destroy (type `yes`) and commit:

    ```bash
    terraform destroy
    cd /workspaces/tf-lab && git add 08-import && git commit -m "Lab 8: import and TF_LOG" && git push
    ```

    Destroy removes the container, the image entry, the network and the volume: they are all Terraform's now.

## Check your work

- The volume and network import ended with a plan that showed no changes.
- You saw, and didn't apply, a container import plan that would have replaced the container.
- `terraform.log` contained the failing `docker-missing.sock` call before you deleted it.
- After destroy, `docker volume ls` and `docker network ls` show no `reports-` objects.

## Clean up

- Destroyed in the last step; the log files are deleted.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
