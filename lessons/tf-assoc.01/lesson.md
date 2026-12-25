# The Terraform Associate (004) exam: eight objectives in one hour

You have used Terraform at work, or followed a few tutorials, and now you want proof that you know it. The HashiCorp Certified: Terraform Associate exam is that proof. It is a one-hour, multiple-choice exam, and the current version is **004**. This page explains how the exam works, what it tests and a simple way to prepare for each part of it.

## Who the exam is for

The exam is for cloud engineers, operators and developers who know the basic concepts and skills of Terraform and HCP Terraform. HashiCorp lists two prerequisites:

- basic terminal skills, such as moving between folders and running commands;
- a basic understanding of on-premises and cloud architecture: servers, networks, storage and the idea of an API.

Professional experience helps, but it is not required. HashiCorp says you can prepare by practising the objectives in your own demo setup, which is exactly what hands-on labs give you.

## How the exam is delivered

| Item | What to expect |
|---|---|
| Version | Terraform Associate **(004)**, which replaced 003 |
| Product version | Tests **Terraform 1.12** and includes **HCP Terraform** |
| Length | 1 hour |
| Delivery | Online proctored, in English |
| Question types | True/false, multiple choice (one answer), multiple answer (the question says how many to pick) |
| Fee | US$70.50 plus local taxes and fees at the time of writing; a free retake is not included |
| Validity | 2 years |

HashiCorp does **not** publish the number of questions or a weight for each objective. Don't plan around a number you read on a forum. Treat every objective as examinable and leave no gaps.

Fees, policies and versions change, so check the official certification page on developer.hashicorp.com before you book.

## The eight objectives

The exam content list has eight objectives, each split into lettered sub-objectives (37 in total):

| Objective | Sub-objectives | In short |
|---|---|---|
| 1. Infrastructure as Code (IaC) with Terraform | 3 | what IaC is, its advantages, multi-cloud and service-agnostic workflows |
| 2. Terraform fundamentals | 4 | installing and versioning providers, how Terraform uses them, several providers, state |
| 3. Core Terraform workflow | 7 | init, validate, plan, apply, destroy and fmt |
| 4. Terraform configuration | 8 | resources and data sources, references, variables and outputs, complex types, expressions and functions, dependencies, custom conditions, sensitive data and Vault |
| 5. Terraform modules | 4 | module sources, variable scope, using modules, module versions |
| 6. Terraform state management | 4 | the local backend, locking, remote state with the backend block, drift |
| 7. Maintain infrastructure with Terraform | 3 | import, inspecting state with the CLI, verbose logging |
| 8. HCP Terraform | 4 | creating infrastructure, collaboration and governance, workspaces and projects, the integration |

Configuration has the most sub-objectives, and the core workflow comes next. Those two areas reward the most practice at the keyboard.

## What the questions feel like

The official sample questions are short and concrete. A true/false item might state that a password set through a variable still ends up in plain text in the state file (it does, unless the variable is ephemeral and goes only to write-only arguments, which objective 4h covers). A multiple-choice item might ask which expression reads one value from a map variable. A multiple-answer item might ask which two commands refresh state by default (`terraform plan` and `terraform apply`). HashiCorp says the questions are not meant to trick you: if you have run the commands yourself, the right answer usually looks familiar.

## A study loop that works

Preparing for this exam is like a driving test: the theory questions are easy once you have actually driven the car. For each objective:

1. **Watch** the lessons and read the notes, especially the **Exam tips**.
2. **Do** the lab for that objective and break things on purpose: change a value and predict the plan before you run it.
3. **Check** yourself with the section quiz and note every miss on a gap list.
4. At the end, take a **practice exam**, review every wrong answer, fix the gaps, then take the second one.

## Worked example: a two-week plan

Say you can study one hour a day. Days 1 to 3 cover objectives 1 to 3 with their labs. Days 4 to 7 cover configuration, the biggest objective. Days 8 to 10 cover modules, state and maintenance. Days 11 and 12 cover HCP Terraform with a free organization. Day 13 is a practice exam and gap review; day 14 is the second practice exam and a light recap. Book the exam for a few days after that, while it is fresh.

## Try it

1. Open the Terraform Associate (004) content list on developer.hashicorp.com.
2. Copy the 37 sub-objectives into a checklist.
3. Mark each one green (I could do this now), amber (I have read about it) or red (new to me).
4. Plan your study time so the red items come first. Nothing to clean up.

## Exam tips

- The exam tests **Terraform 1.12** behaviour; newer features are useful at work but are not what the questions are about.
- Read multiple-answer questions twice: they tell you how many options to choose, and you need all of them.
- No weights are published, so don't skip a "small" objective such as logging or the local backend.
- The product is called **HCP Terraform** now; you may still see "Terraform Cloud" in older material.

## Key terms

- **Objective**: one of the eight numbered topic areas in the exam content list.
- **Sub-objective**: a lettered item inside an objective, such as 4c "Use variables and outputs".
- **Multiple answer**: a question with more than one correct option; it states how many to pick.
- **Online proctored**: taken at home or at work, watched by a remote proctor through your webcam.
