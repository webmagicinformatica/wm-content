# Choosing a tool: native templates vs Terraform vs CDK

Three teams start using infrastructure as code in the same month. One runs everything on Azure, one uses AWS plus GitHub, a DNS provider and a monitoring service, and one is a group of TypeScript developers who would rather not learn a new language. They should not all pick the same tool. This page compares the three families of tools and gives you questions to choose with.

## Family 1: cloud-native templates

Each large cloud has its own declarative template language:

- **AWS CloudFormation** for AWS;
- **Azure Bicep** and **ARM templates** for Azure (Bicep is the more readable language that compiles to ARM templates);
- on Google Cloud, **Infrastructure Manager** is different: a Google-managed service that runs Terraform configurations for you (Google's older native tool, Deployment Manager, is deprecated).

Their strength is **depth in one cloud**. They are made by the cloud provider, cover its services thoroughly and often support new services early. The cloud itself keeps track of what each deployment created, so there is no separate state file for you to store. Their limit is the other side of the same coin: they manage **one cloud only**.

## Family 2: Terraform and OpenTofu

**Terraform** uses one language, HCL, and one workflow (write, plan, apply) for many platforms. Plugins called **providers** connect it to clouds and services: AWS, Azure, Google Cloud, Kubernetes, GitHub, DNS services, monitoring tools and many more. Terraform keeps a **state** file that records what it manages; you choose where it is stored and protect it.

**OpenTofu** is the open source fork of Terraform, run by the Linux Foundation, with the same language and workflow. Terraform itself is published under the Business Source License; OpenTofu under the Mozilla Public License.

Terraform's main strength is **multi-cloud and hybrid work**: a single workflow across a cloud network, a Kubernetes cluster, a GitHub repository, a DNS record and a monitoring alert. Think of native templates as a brand's own charger, and Terraform as a universal travel adapter with plugs for every country.

## Family 3: code-based tools

Some tools let you write infrastructure in a **general-purpose programming language** such as TypeScript or Python, with loops, functions, classes and your usual editor and tests:

- **AWS CDK** generates AWS CloudFormation templates from code.
- **Pulumi** works with many clouds and services.
- **CDK for Terraform (CDKTF)** generated Terraform configuration from code; HashiCorp **deprecated** it in 2025, so don't start new projects with it.

Their strength is familiarity for developers and the power of a real language. Their risk is that power: infrastructure code can become as complex as any application.

| | Native templates | Terraform / OpenTofu | AWS CDK, Pulumi |
|---|---|---|---|
| Clouds | One | Many, through providers | AWS CDK: AWS; Pulumi: many |
| Language | JSON, YAML or Bicep | HCL | TypeScript, Python and others |
| State | Kept by the cloud | A state file you store | Depends on the tool |
| Ecosystem | The cloud's own samples | Large registry of providers and modules | Language packages and libraries |

## How to choose

Ask these questions, in roughly this order:

1. **One cloud or many?** One cloud only points to native templates or Terraform; several clouds and services point to Terraform or Pulumi.
2. **What does the team already know?** Operations teams often prefer a configuration language; developer teams may prefer their programming language.
3. **What ecosystem do you need?** Ready-made modules and providers save a lot of work.
4. **How will state be handled?** Cloud-managed, or a state file and backend you look after.
5. **Licensing**: does your organisation have a policy on licences such as BUSL or MPL?
6. **What does the organisation already run?** An existing platform, skills and pipelines are worth a lot.

There is no single right answer. **Consistency inside a team matters more than the tool**: two tools managing the same infrastructure is worse than either one alone.

## Worked example

- The **Azure-only team** with a strong Azure background chooses **Azure Bicep**: deep coverage, no state file to manage.
- The **team with AWS, GitHub, DNS and monitoring** chooses **Terraform**: one workflow and one review process for all four.
- The **TypeScript developers on AWS** choose **AWS CDK**, so infrastructure code looks like the rest of their code, and they keep it simple on purpose.

Each choice is reasonable for its team. What would not be reasonable is all three tools managing the same environment.

## Try it

1. List every platform your infrastructure touches: clouds, Kubernetes, Git hosting, DNS, monitoring.
2. Write down the languages your team already uses every day.
3. Answer the six questions above for your situation.
4. Pick one tool family and write one sentence on why.
5. Nothing to clean up.

## Common mistakes

- Choosing a tool for one feature and ignoring the team's skills.
- Assuming native templates can manage services outside their cloud, such as GitHub or a third-party DNS provider.
- Starting new projects on CDK for Terraform after its deprecation.
- Mixing several IaC tools on the same resources, so they overwrite each other's changes.

## Key terms

- **Cloud-native template**: a provider's own IaC language, such as AWS CloudFormation or Azure Bicep.
- **Provider**: a Terraform plugin that connects it to one platform.
- **Code-based IaC**: infrastructure written in a general-purpose language, such as with AWS CDK or Pulumi.
- **Multi-cloud**: managing more than one cloud or service with one workflow.
- **OpenTofu**: the open source fork of Terraform.
