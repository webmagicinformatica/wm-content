# Lab: Expressions, functions, count, for_each and dynamic blocks

**Goal:** predict and check expressions and functions in `terraform console`, build the same kind of container fleet with `count` and with `for_each`, remove the middle item from each and compare the plans, and generate repeated blocks with `dynamic`. This is objective 4e, the one with the most moving parts.

**Where and cost:** your `tf-assoc-lab` Codespace with Terraform 1.12 and Docker. No cloud account and no cost within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Continue in your `tf-assoc-lab` Codespace from the previous lab.

## 1. Write the configuration

1. Create the folder and `main.tf`:

   ```bash
   cd /workspaces/tf-assoc-lab
   mkdir -p 06-expressions && cd 06-expressions
   cat > main.tf <<'EOF'
   terraform {
     required_version = "~> 1.12.0"

     required_providers {
       docker = {
         source  = "kreuzwerker/docker"
         version = "~> 4.7"
       }
     }
   }

   variable "env" {
     type    = string
     default = "dev"
   }

   variable "apps" {
     type = map(number)
     default = {
       blue  = 8101
       green = 8102
       red   = 8103
     }
   }

   variable "names" {
     type    = list(string)
     default = ["alpha", "beta", "gamma"]
   }

   variable "extra_ports" {
     type    = list(number)
     default = [8110, 8111]
   }

   locals {
     name_prefix = var.env == "prod" ? "prd" : "lab"
   }

   resource "docker_image" "nginx" {
     name         = "nginx:1.27-alpine"
     keep_locally = true
   }

   # Version A: count over a list
   resource "docker_container" "by_count" {
     count = length(var.names)
     name  = "${local.name_prefix}-count-${var.names[count.index]}"
     image = docker_image.nginx.image_id
   }

   # Version B: for_each over a map
   resource "docker_container" "by_key" {
     for_each = var.apps
     name     = "${local.name_prefix}-each-${each.key}"
     image    = docker_image.nginx.image_id

     ports {
       internal = 80
       external = each.value
     }
   }

   # A dynamic block: one ports block per list item
   resource "docker_container" "multi" {
     name  = "${local.name_prefix}-multi"
     image = docker_image.nginx.image_id

     dynamic "ports" {
       for_each = var.extra_ports
       content {
         internal = 80
         external = ports.value
       }
     }
   }

   output "app_ports" {
     value = { for name, c in docker_container.by_key : name => c.ports[0].external }
   }

   output "count_names" {
     value = docker_container.by_count[*].name
   }
   EOF
   terraform init
   ```

   The file holds a conditional in `locals`, three containers made with `count` from a list, three with `for_each` from a map, one container with a `dynamic "ports"` block, a `for` expression output and a splat output.

## 2. Predict, then check, in the console

2. For each expression below, write down your prediction first, then run it:

   ```bash
   echo 'var.env == "prod" ? "prd" : "lab"' | terraform console
   echo '[for n in var.names : upper(n)]' | terraform console
   echo '{ for k, v in var.apps : k => v + 1000 }' | terraform console
   echo 'merge(var.apps, { yellow = 8104 })' | terraform console
   echo 'join(", ", var.names)' | terraform console
   echo 'lookup(var.apps, "pink", 8000)' | terraform console
   echo 'toset(["a", "b", "a"])' | terraform console
   echo 'cidrsubnet("10.0.0.0/16", 8, 2)' | terraform console
   echo 'format("%s-%03d", "web", 7)' | terraform console
   ```

   The answers: `"lab"`; a **list** `["ALPHA", "BETA", "GAMMA"]` (square brackets make a list); a **map** with 9101, 9102 and 9103 (braces with `=>` make a map); the map with `yellow` added; `"alpha, beta, gamma"`; `8000` (the default, because `pink` is not a key); a set with only `"a"` and `"b"` (sets drop duplicates); `"10.0.2.0/24"`; and `"web-007"`.

## 3. Apply and compare addresses

3. Apply, typing `yes`:

   ```bash
   terraform apply
   terraform state list
   ```

   It ends with `Apply complete! Resources: 8 added, 0 changed, 0 destroyed.` and prints `app_ports` (a map from the `for` expression) and `count_names` (a list from the splat `[*]`). `terraform state list` shows the two address styles: `docker_container.by_count[0]`, `[1]`, `[2]`, and `docker_container.by_key["blue"]`, `["green"]`, `["red"]`.
4. Check the dynamic block:

   ```bash
   docker port lab-multi
   ```

   It lists `80/tcp -> 0.0.0.0:8110` and `80/tcp -> 0.0.0.0:8111`: one `ports` block for each item in `var.extra_ports`.

## 4. Remove the middle item

5. Plan with the middle item removed from both the list and the map:

   ```bash
   terraform plan -var 'names=["alpha","gamma"]' -var 'apps={blue=8101, red=8103}'
   ```

   Read the two parts carefully:
   - With `count`: `docker_container.by_count[1] must be replaced` (its name changes from `lab-count-beta` to `lab-count-gamma`) and `by_count[2] will be destroyed` `(because index [2] is out of range for count)`. Removing one list item shifted the indexes, so an unrelated container is replaced.
   - With `for_each`: only `docker_container.by_key["green"] will be destroyed` `(because key ["green"] is not in for_each map)`. Blue and red are untouched.

   The summary is `Plan: 1 to add, 0 to change, 3 to destroy.` Don't apply it.

6. Exam check, answer before reading:
    - Which meta-argument keeps instances stable when an item is removed from the middle? **`for_each`**, because instances are keyed by name, not by position.
    - What does `[for n in var.names : upper(n)]` return, a list or a map? **A list.**
    - What does a `dynamic` block generate? **Repeated nested blocks**, such as `ports`, inside one resource; it cannot create whole resources.

## Check your work

- Your console predictions matched, or you noted the ones that didn't.
- The count version replaced or destroyed containers after the removed item, while the for_each version destroyed only `green`.
- `docker port lab-multi` showed both ports from the dynamic block.

## Clean up

- Destroy everything, typing `yes`:

  ```bash
  terraform destroy
  ```

  It ends with `Destroy complete! Resources: 8 destroyed.`
- Commit the folder from `/workspaces/tf-assoc-lab` (`git add 06-expressions && git commit -m "Lab 6a: expressions" && git push`).
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
