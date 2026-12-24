# Lab: A fleet of containers with for_each and dynamic blocks

**Goal:** describe three services in one map, create a network and one container per service with `for_each`, generate each container's port blocks with a `dynamic` block, and compare what happens when you remove a service with `for_each` and with `count`.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace. Earlier stacks are destroyed; `docker ps` shows no lab containers.

## 1. Describe the services

1. Create the folder, reuse the provider requirements from `04-config`, and describe the services as a map of objects:

   ```bash
   mkdir -p /workspaces/tf-lab/05-fleet && cd /workspaces/tf-lab/05-fleet
   cp ../04-config/versions.tf .
   cat > variables.tf <<'EOF'
   variable "services" {
     description = "The services to run, by name."
     type = map(object({
       image         = string
       internal_port = number
       published     = optional(list(number), [])
     }))
     default = {
       web = {
         image         = "nginx:1.29"
         internal_port = 80
         published     = [8080, 8081]
       }
       api = {
         image         = "traefik/whoami:v1.11"
         internal_port = 80
         published     = [8082]
       }
       docs = {
         image         = "nginx:1.29-alpine"
         internal_port = 80
       }
     }
   }
   EOF
   ```

   Each service has an image, the port it listens on inside the container, and a list of ports to publish on the Codespace. `docs` publishes nothing, so it gets the default empty list. `traefik/whoami` is a tiny web server that replies with its own host name and addresses, which makes it easy to see which container answered.

## 2. One container per service

2. Write `main.tf`:

   ```bash
   cat > main.tf <<'EOF'
   resource "docker_network" "fleet" {
     name = "fleet"
   }

   resource "docker_image" "svc" {
     for_each     = toset([for s in values(var.services) : s.image])
     name         = each.key
     keep_locally = true
   }

   resource "docker_container" "svc" {
     for_each = var.services

     name  = "fleet-${each.key}"
     image = docker_image.svc[each.value.image].image_id

     networks_advanced {
       name    = docker_network.fleet.id
       aliases = [each.key]
     }

     dynamic "ports" {
       for_each = each.value.published
       content {
         internal = each.value.internal_port
         external = ports.value
       }
     }
   }
   EOF
   ```

   - `docker_image.svc` uses `for_each` over a **set** of the distinct images. Two services could share an image, and a set keeps each one once.
   - `docker_container.svc` uses `for_each = var.services`, so `each.key` is the service name and `each.value` is its object.
   - The container's image is looked up by key: `docker_image.svc[each.value.image]`.
   - The network is referenced by ID, so Terraform creates it first. The `aliases` give each container a DNS name on that network.
   - The `dynamic "ports"` block writes one `ports` block per entry in `published`. Inside `content`, `ports.value` is the current port.

3. Add an output that turns the instances into a map of names to IDs:

   ```bash
   cat > outputs.tf <<'EOF'
   output "container_ids" {
     description = "Container ID of each service."
     value       = { for name, c in docker_container.svc : name => c.id }
   }
   EOF
   ```

## 3. Apply and look at the addresses

4. Initialise and apply (type `yes`):

   ```bash
   terraform fmt
   terraform init
   terraform apply
   ```

   The plan creates 7 resources: the network, three images and three containers. The container addresses carry their keys: `docker_container.svc["web"]`, `docker_container.svc["api"]` and `docker_container.svc["docs"]`. After the apply, `container_ids` shows one ID per service.

5. Check the fleet:

   ```bash
   terraform state list
   docker ps --format '{{.Names}}  {{.Ports}}'
   curl -s localhost:8082 | head -3
   docker exec fleet-web curl -s http://api | head -1
   ```

   - `fleet-web` publishes two ports (8080 and 8081), one per generated `ports` block.
   - `fleet-api` publishes 8082, and `fleet-docs` publishes none.
   - curl on 8082 prints `Hostname:` followed by the api container's short ID.
   - The last command calls `api` by its network alias from inside the web container and gets the same answer.

## 4. Remove a service: for_each

6. Plan the fleet without `api`, using a variables file instead of editing the default:

   ```bash
   cat > no-api.tfvars <<'EOF'
   services = {
     web = {
       image         = "nginx:1.29"
       internal_port = 80
       published     = [8080, 8081]
     }
     docs = {
       image         = "nginx:1.29-alpine"
       internal_port = 80
     }
   }
   EOF
   terraform plan -var-file=no-api.tfvars
   ```

   Only `docker_container.svc["api"]` is destroyed, `(because key ["api"] is not in for_each map)`, along with its now unused image. `web` and `docs` are untouched: their keys didn't change. Don't apply it.

## 5. Remove a service: count

7. Build the same idea with `count` in a throwaway folder:

   ```bash
   mkdir -p /workspaces/tf-lab/05-count && cd /workspaces/tf-lab/05-count
   cp ../04-config/versions.tf .
   cat > main.tf <<'EOF'
   variable "names" {
     type    = list(string)
     default = ["web", "api", "docs"]
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.29-alpine"
     keep_locally = true
   }

   resource "docker_container" "svc" {
     count = length(var.names)
     name  = "count-${var.names[count.index]}"
     image = docker_image.nginx.image_id
   }

   output "names" {
     value = docker_container.svc[*].name
   }
   EOF
   terraform init
   terraform apply -auto-approve
   ```

   The output lists `count-web`, `count-api` and `count-docs`: instances `[0]`, `[1]` and `[2]`. (`-auto-approve` skips the question; fine in a throwaway folder, never for real infrastructure.)

8. Remove `api` from the list and plan:

   ```bash
   terraform plan -var 'names=["web","docs"]'
   ```

   Now `docker_container.svc[1] must be replaced`, with `name = "count-api" -> "count-docs"`, and `docker_container.svc[2] will be destroyed (because index [2] is out of range for count)`. Removing one item shifted the ones after it, so `docs` would be recreated for no reason. That is why `for_each` with stable keys is the better choice for things that have names.

9. Destroy the throwaway folder:

   ```bash
   terraform destroy -auto-approve
   cd /workspaces/tf-lab && rm -rf 05-count
   ```

## 6. Commit

10. Commit the fleet (keep it running):

    ```bash
    git add 05-fleet && git commit -m "Lab 5: for_each fleet" && git push
    ```

## Check your work

- The `for_each` plan for removing `api` destroys only `api` (and its image).
- The `count` plan replaced `[1]` and destroyed `[2]`.
- The `container_ids` output has one entry per service.

## Clean up

- `05-count` is destroyed and deleted.
- **Keep `05-fleet` applied** for the next lab. If you stop the Codespace, the containers stop too; run `terraform apply` in `05-fleet` when you come back.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
