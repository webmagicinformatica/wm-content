# HashiCorp Certified: Terraform Associate (004): exam objectives

Source: HashiCorp, "Exam content list - Terraform Associate (004)"
(developer.hashicorp.com/terraform/tutorials/certification-004/associate-review-004), the learning path
(developer.hashicorp.com/terraform/tutorials/certification-004/associate-study-004), the sample questions
(developer.hashicorp.com/terraform/tutorials/certification-004/associate-questions-004) and the certification pages
(developer.hashicorp.com/certifications/terraform-associate and
developer.hashicorp.com/certifications/infrastructure-automation). Read on 25 Dec 2026. The objectives below are
transcribed from the content list. The exam facts come from the certification pages and change, so lessons must tell
learners to check them there.

**Exam facts (25 Dec 2026):** associate level. Exam version **004** is current (the earlier version was 003; no newer
version or retirement date is announced). 1 hour. Multiple choice: the sample questions page lists three question
types, true/false, multiple choice (one answer) and multiple answer (the question says how many to pick). HashiCorp
does **not** publish the number of questions or per-objective weights (third-party sources say about 57 questions;
don't state a number or weights as official). The exam tests **Terraform 1.12** and includes HCP Terraform content.
US$70.50 plus local taxes and fees, free retake not included. English. Online proctored. The credential is valid for
2 years. Prerequisites: basic terminal skills and a basic understanding of on-premises and cloud architecture;
professional experience helps but is not required.

**What 004 added over 003** (HashiCorp's "content differences"; 003 had nine objectives, 004 has eight): 4f
`depends_on` and `create_before_destroy` lifecycle rules, 4g custom conditions, 4h ephemeral values and write-only
arguments, 8c HCP Terraform workspaces and projects. The 003 topics `terraform taint` and "Terraform Cloud" naming
are gone: the product is **HCP Terraform** (renamed from Terraform Cloud in April 2024); `-replace` replaced taint.

**Product facts (late 2026):** Terraform 1.17.3 is current (the exam tests 1.12, so features from 1.13 onwards, such as
list resources and `terraform query`, `action` blocks, `deprecated`, import blocks inside modules and Terraform
Policy, are not examined). Licence BUSL 1.1 since 1.6; OpenTofu is the MPL 2.0 fork. HashiCorp is an IBM company.
HCP Terraform Free: up to 500 managed resources, one concurrent run.

## 1. Infrastructure as Code (IaC) with Terraform
- 1a Explain what IaC is
- 1b Describe the advantages of IaC patterns
- 1c Explain how Terraform manages multi-cloud, hybrid cloud, and service-agnostic workflows

## 2. Terraform fundamentals
- 2a Install and version Terraform providers
- 2b Describe how Terraform uses providers
- 2c Write Terraform configuration using multiple providers
- 2d Explain how Terraform uses and manages state

## 3. Core Terraform workflow
- 3a Describe the Terraform workflow
- 3b Initialize a Terraform working directory
- 3c Validate a Terraform configuration
- 3d Generate and review an execution plan for Terraform
- 3e Apply changes to infrastructure with Terraform
- 3f Destroy Terraform-managed infrastructure
- 3g Apply formatting and style adjustments to a configuration

## 4. Terraform configuration
- 4a Use and differentiate `resource` and `data` blocks
- 4b Refer to resource attributes and create cross-resource references
- 4c Use variables and outputs
- 4d Understand and use complex types
- 4e Write dynamic configuration using expressions and functions
- 4f Define resource dependencies in configuration
- 4g Validate configuration using custom conditions
- 4h Understand best practices for managing sensitive data, including secrets management with Vault

## 5. Terraform modules
- 5a Explain how Terraform sources modules
- 5b Describe variable scope within modules
- 5c Use modules in configuration
- 5d Manage module versions

## 6. Terraform state management
- 6a Describe the local backend
- 6b Describe state locking
- 6c Configure remote state using the backend block
- 6d Manage resource drift and Terraform state

## 7. Maintain infrastructure with Terraform
- 7a Import existing infrastructure into your Terraform workspace
- 7b Use the CLI to inspect state
- 7c Describe when and how to use verbose logging

## 8. HCP Terraform
- 8a Use HCP Terraform to create infrastructure
- 8b Describe HCP Terraform collaboration and governance features
- 8c Describe how to organize and use HCP Terraform workspaces and projects
- 8d Configure and use HCP Terraform integration

## Learning path topics (official, per objective)
1. IaC concepts and benefits; Terraform's role; use cases. 2. Get Started collection (cloud or Docker); how Terraform
works with plugins; purpose of state; providers; managing Terraform and provider versions; the dependency lock file.
3. Write, init, plan, apply, destroy; validate and format; the dependency graph. 4. Resources and data sources;
references and dependencies; input variables and outputs; functions, type constraints and dynamic expressions;
resource lifecycle; custom conditions and checks; sensitive data and Vault. 5. Registry modules; local modules;
module structure, providers and composition. 6. Managing resources in state; refresh-only mode and drift; moving and
refactoring resources; removing resources from state; local and remote backends. 7. Importing configuration and
existing resources; troubleshooting; inspecting state and show output; enabling logs. 8. Getting started and remote
operations; CLI-driven and VCS-driven workflows; migrating state; run triggers and remote state data sources;
projects; variable sets; teams and permissions; dynamic provider credentials; health assessments, drift detection and
policies; Explorer and change requests.

## Mock-test weights (ours, not HashiCorp's)
HashiCorp publishes no weights. The practice exams spread questions by the number of objectives in each domain
(37 objectives): 1: 3, 2: 4, 3: 7, 4: 8, 5: 4, 6: 4, 7: 3, 8: 4.
