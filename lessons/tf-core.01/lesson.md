# How Terraform works: Terraform core, providers and the workflow

Your team needs a new network in one cloud, a DNS record in another service and an alert in a monitoring tool. Each has its own console and its own API. Terraform lets you describe all three in the same kind of text file and change them with the same few commands. To use it well, you need a clear picture of its three parts: Terraform core, providers and state.

## The three parts

**Terraform core** is one binary, the `terraform` command. It reads your configuration files, written in HCL (HashiCorp Configuration Language) and saved with the `.tf` extension. It builds a **dependency graph**, which records which objects depend on which, and it works out a plan of changes.

**Providers** are separate plugins. Each one knows how to talk to one platform's API: AWS, Azure, Google Cloud, Kubernetes, GitHub, Docker and thousands more. Core never calls a cloud API itself. When core decides that something must be created, it asks the right provider to do it.

**State** is Terraform's record of which real objects belong to which resources in your configuration. Without it, Terraform could not tell whether the container in your file is the one already running, or a new one it still has to create.

Think of core as a travel agent. Providers are the airlines and hotels it books through, each with its own booking system. State is the agent's file of bookings already made.

| Part | What it does | Where it lives |
|---|---|---|
| Terraform core | Reads configuration, builds the graph, plans | The `terraform` binary |
| Providers | Call each platform's API | Plugins downloaded by `terraform init` |
| State | Maps resources to real objects | A state file or a remote backend |

## The workflow

The everyday loop has four commands, plus one for the end:

1. **Write** configuration in `.tf` files.
2. **`terraform init`** prepares the folder and downloads the providers the configuration needs.
3. **`terraform plan`** compares three things: your configuration, the state and the real objects. It then lists the actions needed to make reality match the configuration. Nothing changes yet.
4. **`terraform apply`** shows the plan again, asks you to confirm, and makes the changes.
5. **`terraform destroy`** removes everything the configuration manages when you have finished.

Then you edit the files and go round the loop again.

## What happens during a run

When you run `terraform plan` or `terraform apply`, these steps happen in order:

- **Refresh**: Terraform asks the providers to read the current real objects, so it knows what exists now.
- **Plan**: core compares configuration, state and reality, and lists the actions: create, update, replace or destroy.
- **Apply**: core walks the dependency graph and calls the providers in dependency order. Objects that depend on nothing can be created in parallel.
- **Update state**: after each change, Terraform records the result, including new IDs, in state.

## One workflow for many platforms

Because every platform is reached through a provider, the language and the workflow stay the same everywhere. That is what people mean when they call Terraform **multi-cloud**, **hybrid** (cloud and on-premises) and **service-agnostic**. One change can touch a cloud network, a DNS record and a monitoring alert, reviewed in one plan. The limit is simple: Terraform can only manage a platform that has a provider.

## Worked example

This small configuration uses the community Docker provider to run a web server container:

```hcl
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }
}

resource "docker_image" "nginx" {
  name = "nginx:latest"
}

resource "docker_container" "web" {
  name  = "demo-web"
  image = docker_image.nginx.image_id
}
```

`terraform init` downloads the Docker provider. `terraform plan` shows two resources to create. Because the container refers to `docker_image.nginx.image_id`, the graph says the image comes first. `terraform apply` asks the provider to pull the image, then start the container, and writes both IDs to state. Run `terraform plan` again and it reports no changes: configuration, state and reality agree.

## Try it

You need Terraform and Docker on your machine.

1. Make an empty folder and save the example above as `main.tf`.
2. Run `terraform init` and look at the new `.terraform` folder: the provider plugin is inside.
3. Run `terraform plan` and find the line `Plan: 2 to add, 0 to change, 0 to destroy.`
4. Run `terraform apply`, type `yes`, and check the container with `docker ps`.
5. Run `terraform plan` again and read the "No changes" message.
6. Clean up: run `terraform destroy` and type `yes`.

## Common mistakes

- Thinking Terraform core talks to clouds directly. It does not: every API call goes through a provider, which is why `terraform init` must run first.
- Assuming `terraform plan` only reads your files. It also reads state and refreshes the real objects.
- Treating state as optional. Without state, Terraform cannot match resources to real objects.
- Believing "multi-cloud" means one configuration runs unchanged on any cloud. The workflow and language are shared, but each provider has its own resource types.
- Forgetting that a platform with no provider cannot be managed by Terraform.

## Key terms

- **Terraform core**: the `terraform` binary that reads configuration, builds the graph and plans changes.
- **Provider**: a plugin that turns Terraform's requests into one platform's API calls.
- **State**: Terraform's record of which real objects belong to which resources.
- **Dependency graph**: the order Terraform works in, built from the references between resources.
- **Refresh**: reading the current real objects before planning.
- **HCL**: HashiCorp Configuration Language, the language of `.tf` files.
