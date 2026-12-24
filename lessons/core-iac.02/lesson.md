# Declarative vs imperative, provisioning vs configuration

You write a short script that creates a server with a cloud command line tool. It works. A week later you run it again to "make sure everything is there", and now you have two servers, and two bills. The script did exactly what you told it to do. That is the difference between imperative and declarative tools, and it shapes how every infrastructure tool behaves.

## Imperative: you write the steps

An **imperative** approach lists the steps: create this, then attach that, then open this port. A shell script that calls a cloud CLI is imperative:

```bash
aws ec2 run-instances --image-id ami-0123456789abcdef0 --instance-type t3.micro --count 1
```

Each run performs the steps again. Run it twice and you get **two servers**, because the script does not check what already exists. To make imperative scripts safe to re-run, you have to add the checks yourself: does it exist, is it the right size, what if it half-failed last time?

## Declarative: you describe the result

A **declarative** approach describes the **end result** and lets the tool work out the steps:

```hcl
resource "aws_instance" "web" {
  ami           = "ami-0123456789abcdef0"
  instance_type = "t3.micro"
}
```

The tool compares this description with what exists and does only what is needed: create the server if it is missing, change it if a setting differs, nothing if it already matches. Terraform, AWS CloudFormation, Azure Bicep and Kubernetes manifests are all declarative.

Think of a taxi. Imperative is giving the driver every turn. Declarative is giving the address and letting the driver find the route.

## Idempotency

Declarative tools are **idempotent**: applying the same files twice changes nothing the second time. The first apply creates the server; the second finds that reality already matches and reports no changes. This is what makes it safe to apply the same files again and again, from a laptop or a pipeline.

| | Imperative | Declarative |
|---|---|---|
| You write | The steps | The end result |
| Run twice | Repeats the steps (can duplicate) | Changes nothing |
| Examples | Shell scripts with a cloud CLI | Terraform, AWS CloudFormation, Azure Bicep, Kubernetes manifests |

## Provisioning vs configuration management

A second, separate distinction is **what** a tool manages.

- **Provisioning** creates the infrastructure itself: networks, virtual machines, databases, load balancers, DNS records. Terraform is a provisioning tool.
- **Configuration management** sets up the software **inside** servers: installing packages, writing configuration files, starting services. **Ansible**, **Chef** and **Puppet** are configuration management tools.

The lines overlap at the edges, but the main job of each is clear: one builds the house, the other furnishes the rooms.

## Immutable infrastructure

Configuration management traditionally changes running servers in place: upgrade a package here, edit a file there. Over time, servers drift apart. **Immutable infrastructure** takes another route: never change a running server. Instead, build a new **machine image** with the change, and **replace** the old servers with new ones from that image. Every server is then an exact copy of a known image, which greatly reduces configuration drift.

## Tools are combined

Real setups usually combine tools, each doing what it is best at:

1. **Terraform** provisions the network, the servers and the database.
2. An **image builder**, **cloud-init** (a first-boot setup step most cloud images support) or **Ansible** configures the software on the servers.
3. A **pipeline** deploys the application.

## Worked example

A team needs three web servers with nginx installed. Terraform describes the network and three virtual machines. Each machine starts from an image that already contains nginx, built by an image builder. When nginx needs an update, the team builds a new image, changes the image ID in the Terraform files, and applies: Terraform replaces the servers with new ones. Nobody logs in to a server to patch it, and every server is identical.

## Try it

You need a terminal and, optionally, Terraform.

1. Write a three-line shell script that creates a folder and a file inside it with `mkdir demo` and `echo hello > demo/hello.txt`.
2. Run it twice. `mkdir` fails the second time: the script was not written to be re-run.
3. Change it to `mkdir -p demo`, which checks first. You have just added idempotency by hand.
4. If you have Terraform, write a `local_file` resource for the same file, apply twice, and see "No changes" the second time.
5. Clean up: delete the `demo` folder and any Terraform files you created.

## Common mistakes

- Calling Terraform a configuration management tool. It provisions infrastructure; software inside servers is better handled by images, cloud-init or tools such as Ansible.
- Assuming a script is safe to re-run because it worked once.
- Thinking declarative means "no order". The tool still works out an order; you just don't write it.
- Patching long-lived servers by hand and wondering why they drift apart.

## Key terms

- **Imperative**: describing the steps to take.
- **Declarative**: describing the end result and letting the tool work out the steps.
- **Idempotent**: applying the same thing again changes nothing.
- **Provisioning**: creating infrastructure such as networks, servers and databases.
- **Configuration management**: setting up software inside servers.
- **Immutable infrastructure**: replacing servers from a new image instead of changing them in place.
