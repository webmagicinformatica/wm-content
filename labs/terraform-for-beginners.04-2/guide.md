# Lab: Complex types, expressions and functions

**Goal:** practise expressions and built-in functions in `terraform console`, then use a map of objects with optional attributes, a `for` expression with a filter, `templatefile` and a conditional expression to generate the web server's home page.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 25 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in `/workspaces/tf-lab/04-config` from the previous lab, with the dev stack applied. If the Codespace was stopped, run `terraform apply -var-file=dev.tfvars` first.

## 1. Practise in terraform console

1. Open the console with the dev values loaded:

   ```bash
   cd /workspaces/tf-lab/04-config
   terraform console -var-file=dev.tfvars
   ```

   The prompt changes to `>`. Type each expression below, press Enter, and compare the answer.

   | Type this | Expected answer |
   |---|---|
   | `var.environment == "prod" ? 3 : 1` | `1` |
   | `[for s in ["web", "api", "docs"] : upper(s)]` | a list: `"WEB"`, `"API"`, `"DOCS"` |
   | `[for s in ["web", "api", "docs"] : s if s != "api"]` | a list: `"web"`, `"docs"` |
   | `{ for k, v in local.env_vars : lower(k) => v }` | a map: `"app_env" = "dev"`, `"app_name" = "shop-dev"` |
   | `[{ name = "a", port = 80 }, { name = "b", port = 81 }][*].port` | a list: `80`, `81` |
   | `cidrsubnet("10.0.0.0/16", 8, 2)` | `"10.0.2.0/24"` |
   | `merge({ a = 1, b = 2 }, { b = 3, c = 4 })` | a map: `a = 1`, `b = 3`, `c = 4` (the later map wins) |
   | `jsonencode({ name = local.name, ports = [80, 443] })` | `"{\"name\":\"shop-dev\",\"ports\":[80,443]}"` |
   | `lookup({ dev = "small" }, "prod", "medium")` | `"medium"` (the default, because the key is missing) |
   | `format("%s-%03d", "web", 7)` | `"web-007"` |
   | `docker_container.web.name` | `"shop-dev-web"`, read from the state |

   The console reads your configuration and its state, so you can check values before you write them into a file. Type `exit` (or press `Ctrl+D`) to leave.

## 2. Describe the pages with a complex type

2. Add a variable that describes the site's pages as a map of objects to the end of `variables.tf`:

   ```bash
   cat >> variables.tf <<'EOF'

   variable "pages" {
     description = "Pages listed on the home page, by path."
     type = map(object({
       title  = string
       owner  = optional(string, "web team")
       public = optional(bool, true)
     }))
     default = {
       "about"   = { title = "About us" }
       "pricing" = { title = "Pricing", owner = "sales" }
       "admin"   = { title = "Admin", owner = "ops", public = false }
     }
   }
   EOF
   ```

   Every entry needs a `title`. `owner` and `public` are optional and get the defaults you set, so `about` has the owner `web team` and is public.

3. Check how Terraform filled in the optional attributes:

   ```bash
   echo 'var.pages["about"].owner' | terraform console -var-file=dev.tfvars
   echo 'var.pages["admin"].public' | terraform console -var-file=dev.tfvars
   ```

   The answers are `"web team"` and `false`.

## 3. Generate the home page with templatefile

4. Create a template. `${ }` inserts a value, and `%{ for }` repeats a line for each page; the `~` trims the line breaks around the directives:

   ```bash
   mkdir -p templates
   cat > templates/index.html.tftpl <<'EOF'
   <!doctype html>
   <html>
   <head><title>${site_name}</title></head>
   <body>
     <h1>${site_name} (${environment})</h1>
     <ul>
   %{ for path, page in pages ~}
       <li><a href="/${path}">${page.title}</a> - ${page.owner}</li>
   %{ endfor ~}
     </ul>
   </body>
   </html>
   EOF
   ```

5. Replace `main.tf` with this version. It adds two locals (a filtered map and a conditional port) and an `upload` block that writes the rendered page into the container:

   ```bash
   cat > main.tf <<'EOF'
   locals {
     name = "${var.name_prefix}-${var.environment}"

     env_vars = {
       APP_ENV  = var.environment
       APP_NAME = local.name
     }

     # Only the pages marked public appear on the home page
     public_pages = { for path, page in var.pages : path => page if page.public }

     # dev publishes the port you choose; any other environment adds 10 to it
     published_port = var.environment == "dev" ? var.port : var.port + 10
   }

   resource "docker_image" "web" {
     name         = var.image
     keep_locally = true
   }

   resource "docker_container" "web" {
     name  = "${local.name}-web"
     image = docker_image.web.image_id
     env   = [for k, v in local.env_vars : "${k}=${v}"]

     ports {
       internal = 80
       external = local.published_port
     }

     upload {
       file = "/usr/share/nginx/html/index.html"
       content = templatefile("${path.module}/templates/index.html.tftpl", {
         site_name   = local.name
         environment = var.environment
         pages       = local.public_pages
       })
     }
   }
   EOF
   ```

   - `public_pages` is a `for` expression with an `if` filter: it keeps only the pages whose `public` is `true`.
   - `published_port` is a conditional expression: dev uses `var.port`, any other environment uses `var.port + 10`.
   - `templatefile` renders the template with the three values it needs.

6. Update `outputs.tf` so the URL uses the published port and a new output lists the public pages:

   ```bash
   cat > outputs.tf <<'EOF'
   output "container_name" {
     description = "Name of the web container."
     value       = docker_container.web.name
   }

   output "url" {
     description = "Address of the web server inside the Codespace."
     value       = "http://localhost:${local.published_port}"
   }

   output "public_pages" {
     description = "Paths of the pages listed on the home page."
     value       = keys(local.public_pages)
   }
   EOF
   ```

## 4. Apply and check

7. Plan and apply the dev environment (type `yes`):

   ```bash
   terraform fmt
   terraform plan -var-file=dev.tfvars
   terraform apply -var-file=dev.tfvars
   ```

   The plan says `docker_container.web must be replaced`, with `+ upload { # forces replacement`: files uploaded into a container are set when it is created. After the apply, the outputs include `public_pages = ["about", "pricing"]` and `url = "http://localhost:8080"`.

8. Fetch the page:

   ```bash
   curl -s "$(terraform output -raw url)"
   ```

   You see `<h1>shop-dev (dev)</h1>` and two list items, `About us - web team` and `Pricing - sales`. `Admin` is missing because it is not public.

9. See the conditional expression at work by planning prod, without applying:

   ```bash
   terraform plan -var-file=prod.tfvars | grep -E 'external|url'
   ```

   The port changes from `8080` to `8100` (8090 + 10). Don't apply it: this folder has one state, so applying prod here would replace the dev container. Separate state per environment comes with modules and environments.

## 5. Destroy and commit

10. Destroy the dev stack (type `yes`) and commit:

    ```bash
    terraform destroy -var-file=dev.tfvars
    cd /workspaces/tf-lab && git add 04-config && git commit -m "Lab 4b: expressions and templatefile" && git push
    ```

    Destroy ends with `Destroy complete! Resources: 2 destroyed.` A destroy still needs the required variables, which is why `-var-file` is there.

## Check your work

- Your console answers matched the table.
- curl showed the generated page listing exactly the public pages from the map.
- The prod plan showed the published port `8100`.
- `docker ps` shows no `shop-` container after the destroy.

## Clean up

- Destroyed in the last step.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
