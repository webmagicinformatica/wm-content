# Start here: what Terraform does and how you will learn it

Picture building a small web setup by hand in a cloud console: a network, two servers, a database, a few firewall rules. It takes an afternoon of clicking, and it works. Now do it again for test and production, exactly the same, and keep a record of every change anyone makes for the next two years. Clicking works once. Doing it the same way a hundred times, with a record, is the problem **infrastructure as code** solves, and Terraform is a tool built for it.

## What Terraform does

Terraform describes infrastructure in **text files**. You write what you want: a network, a server, a DNS record, a container. Terraform compares that description with what exists, **works out what has to change**, shows you the plan, and then makes those changes through **providers**: plugins that talk to clouds and services such as AWS, Azure, Google Cloud, Kubernetes, GitHub and Docker.

Think of Terraform as an architect's drawing plus a builder. The builder compares the drawing with the building and only fixes what differs. Change the drawing, and the builder changes only that part.

## What Terraform is not

- It is **not a configuration manager** for the software inside servers. Installing packages and editing files inside a server is a job for machine images, cloud-init or tools such as Ansible.
- It is **not a deployment pipeline** by itself. Pipelines run Terraform, but Terraform does not build or ship your application.

## The version taught

Everything here uses **Terraform 1.17**, the current version in December 2026. The ideas also apply to **OpenTofu**, the open source fork of Terraform, which uses the same language and workflow with the `tofu` command.

## The path: ten topics

The material is arranged as ten topics, each building on the one before:

1. **Infrastructure as code ideas**: why files beat clicks, declarative tools, and how to choose a tool.
2. **The core workflow**: `init`, `validate`, `plan`, `apply` and `destroy`, and how to read a plan.
3. **Providers**: plugins, the Terraform Registry, versions and data sources.
4. **The configuration language**: references, variables, outputs, types, expressions and functions.
5. **Many resources and lifecycle**: `count`, `for_each`, dependencies, lifecycle rules and conditions.
6. **State**: what it is, remote state, locking and drift.
7. **Modules**: reusable building blocks, versions and environments.
8. **Import and testing**: adopting existing infrastructure, debugging and `terraform test`.
9. **Secrets**: sensitive values, ephemeral values and HashiCorp Vault.
10. **HCP Terraform and teams**: remote runs, pull request workflows and governance.

## The labs

The labs run in a **GitHub Codespace**: a cloud development environment that opens in your browser from your own private repository. It comes with **Terraform** and **Docker** already installed.

Terraform uses the Docker provider to build **real containers, networks and volumes** for a small web stack: nginx web servers on a Docker network, with volumes for their files. Over the labs, that stack grows from a first apply to variables and expressions, a fleet of containers, remote state with locking, a versioned module for dev and prod, imports and tests, secrets kept out of state, and finally a team workflow in HCP Terraform with reviewed pull requests.

You need **no cloud account and no card**. The labs fit within the free monthly GitHub Codespaces allowance; stop the Codespace when you take a break.

## How to study

For each topic:

1. **Watch** the short videos.
2. **Read** the notes under each video; they hold details and commands the videos leave out.
3. **Do the lab**, typing the commands yourself.
4. **Take the quiz** at the end of the topic.

And one habit above all: **break things on purpose, then read the plan**. Change a port, delete a line, rename a resource, and see what Terraform says it will do. Reading plans is the skill that keeps real infrastructure safe.

## Worked example: a first configuration

The first lab starts with something this small:

```hcl
resource "random_pet" "name" {}

resource "local_file" "hello" {
  filename = "${path.module}/hello.txt"
  content  = "Hello from ${random_pet.name.id}"
}
```

`terraform init` downloads the random and local providers. `terraform plan` shows two resources to add. `terraform apply` creates a random name and writes it into `hello.txt`. `terraform destroy` removes both. The same loop later builds containers and networks.

## Try it

1. Make sure you have a GitHub account; the labs use your own private repository.
2. Read the first lab guide once, without doing it, so you know what is coming.
3. If you already have Terraform installed, run `terraform version` and note the result.
4. Nothing to clean up yet.

## Common mistakes

- Skipping the labs. Terraform is learned by running plans, not by watching them.
- Treating Terraform as a tool for installing software on servers.
- Applying without reading the plan, even in a lab.
- Leaving a Codespace running when you take a break: stop it, and your files are kept.

## Key terms

- **Infrastructure as code**: describing infrastructure in files that a tool applies.
- **Terraform**: a tool that plans and applies infrastructure changes from text files.
- **Provider**: a plugin that lets Terraform talk to one platform.
- **Plan**: Terraform's list of the changes it would make.
- **GitHub Codespace**: a cloud development environment that opens from a repository in your browser.
