# Infrastructure as code on three clouds: AWS CloudFormation, Bicep, Infrastructure Manager and Terraform

A team builds a test environment by clicking through the console: a network, two subnets, a few servers and a database. Months later they need an identical production environment, and nobody remembers every setting. Some are missed, and production behaves differently from test. **Infrastructure as code** prevents this by writing the environment down in files that a tool can build again, exactly.

## What infrastructure as code is

**Infrastructure as code (IaC)** means describing your networks, servers, databases and other resources in **text files**, keeping those files in **Git**, and letting a **tool** create and change the real resources to match.

Think of a recipe: anyone can cook the same dish again, and you can see exactly what changed between versions.

## Why teams use it

- **Repeatable environments**: build test, staging and production from the same files.
- **Review through pull requests**: a teammate checks a change before it reaches the cloud.
- **History**: Git shows who changed what, when and why, and lets you go back.
- **Fewer manual mistakes**: no forgotten settings or mistyped values.
- **Easy tear-down**: delete a whole environment with one command when you are done.

## Declarative versus imperative

- **Declarative**: you describe **what** you want ("a network with two subnets"). The tool compares that with what exists and works out the changes. Most IaC tools work this way.
- **Imperative**: you write the **steps** ("create a network, then create a subnet"). Scripts using the CLI are imperative; they are harder to rerun safely.

## Native tools on each cloud

| Provider | Native tool | Notes |
|---|---|---|
| AWS | AWS CloudFormation | Templates in YAML or JSON; the AWS CDK lets you write them in programming languages such as TypeScript or Python |
| Microsoft Azure | Azure Resource Manager (ARM) templates and Bicep | Bicep is a simpler language that compiles to ARM templates |
| Google Cloud | Infrastructure Manager | Runs Terraform for you as a managed service; the older Deployment Manager has reached end of support |

## Multi-cloud tools

Native tools fit well when you use one cloud. Multi-cloud tools help when you work across several clouds, or with other services such as DNS or monitoring.


- **Terraform**, from HashiCorp (an IBM company), works with all three clouds and many other services through **providers**. It uses its own language, HCL.
- **OpenTofu** is an open-source fork of Terraform, managed under the Linux Foundation, that uses the same language.
- **Pulumi** lets you describe infrastructure in general-purpose languages such as Python, TypeScript, Go or C#.

A short Terraform example that creates an AWS network and one subnet:

```hcl
provider "aws" {
  region = "eu-west-1"
}

resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
}

resource "aws_subnet" "web" {
  vpc_id     = aws_vpc.main.id
  cidr_block = "10.0.1.0/24"
}
```

Running `terraform plan` shows "Plan: 2 to add, 0 to change, 0 to destroy". Running `terraform apply` creates them, and `terraform destroy` removes them.

## The basic loop

1. **Write** or change the files.
2. **Plan** or **preview** the change (`terraform plan`, a CloudFormation change set, `az deployment group what-if` for Bicep) to see exactly what will be added, changed or destroyed.
3. **Review** the plan, ideally in a pull request.
4. **Apply** it.

Two rules matter from day one:

- **Keep state safe.** Tools such as Terraform keep a **state file** that records what they manage. Store it in a shared, locked, backed-up place such as object storage, not on one laptop. CloudFormation and Infrastructure Manager keep state for you.
- **Never put secrets in the files.** Passwords and keys belong in a secrets manager, referenced by name.

## A worked example

A team writes its environment once in Terraform: a network, subnets, a load balancer, a group of servers and a managed database. Variables set the size for each environment. They apply it for test, review the plan, and apply it again for production with larger sizes. When a firewall rule must change, they edit one line, open a pull request, a teammate reviews the plan, and the change is applied to both environments the same way.

## Try it

1. Open AWS CloudShell, Azure Cloud Shell or Cloud Shell on Google Cloud; Terraform is available in Azure Cloud Shell and in Cloud Shell on Google Cloud.
2. Run `terraform version` to confirm it is installed.
3. Read the quickstart for your cloud's native tool and note its plan or preview command.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Mixing console changes with IaC, so the files no longer match reality.
- Applying without reading the plan, and destroying something by accident.
- Keeping the state file on one person's laptop.
- Committing passwords or keys to Git.

## Key terms

- **Infrastructure as code (IaC)**: describing resources in files that a tool turns into real resources.
- **Declarative**: describing the result you want rather than the steps.
- **Plan or preview**: a report of the changes a tool will make.
- **State file**: a record of the resources a tool manages.
- **Provider**: a Terraform plug-in for one cloud or service.
- **Drift**: differences between the files and what actually exists.
