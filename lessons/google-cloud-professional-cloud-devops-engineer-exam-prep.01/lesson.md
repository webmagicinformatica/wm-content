# The Professional Cloud DevOps Engineer exam: five sections and the November 2026 guide

Picture a release that goes wrong on a Friday evening. Someone has to notice the error rate climbing, decide whether to roll back, find the cause in the logs and traces, and then change the pipeline so it cannot happen the same way again. That whole loop, from code to production and back, is what the Professional Cloud DevOps Engineer certification is about.

This page covers who the exam is for, how it is delivered, how the five sections are weighted, and what the November 2026 guide changed.

## Who the certification is for

Google describes a Professional Cloud DevOps Engineer as someone who implements processes and capabilities across the whole systems development lifecycle, using Google-recommended methods, tools and agents. In plain words, you:

- build and run the delivery pipeline, from commit to production;
- balance **reliability** with **delivery speed**, using SLOs (service level objectives) and error budgets;
- keep production systems secure, observable and efficient in both performance and cost.

It is a professional-level exam. Google recommends three or more years of industry experience, including at least one year designing and managing production systems on Google Cloud. There are no formal prerequisites.

## How the exam is delivered

These are the facts on the official certification page in December 2026. They change, so check the page before you book.

| Item | What the page said |
|---|---|
| Length | 2 hours |
| Questions | 50 to 60, multiple choice and multiple select |
| Fee | US$200, plus tax where applicable |
| Languages | English and Japanese |
| Delivery | Online-proctored from your own location, or onsite at a testing center |
| Pass mark | Not published |

**Multiple choice** means one right answer. **Multiple select** means the question tells you to pick more than one, for example "Choose two". Most questions are short scenarios: a company, a problem and a constraint such as "with the least operational effort".

## The five sections and their weights

The guide that went live on **23 November 2026** has five sections. The weight is the approximate share of questions.

| Exam section | Weight |
|---|---|
| Establishing and bootstrapping foundational infrastructure and organizational governance | ~18% |
| Building, implementing, and maintaining CI/CD pipelines, including continuous testing | ~30% |
| Applying site reliability engineering practices | ~18% |
| Implementing observability practices and troubleshooting issues | ~22% |
| Optimizing performance and cost | ~12% |

CI/CD pipelines carry the most weight, close to a third of the exam, with observability next. Performance and cost is lightest, but still roughly one question in eight.

## What changed from the previous guide

The previous guide weighted the same five areas at 20, 25, 18, 25 and 12 percent. The new guide moves weight toward pipelines and adds several topics:

- **Agents and AI in every section.** Examples include Gemini Cloud Assist for operations, Antigravity as an AI-assisted development environment, MCP (Model Context Protocol) servers that give agents access to tools, GKE Agent Sandbox for isolating agent execution, Provisioned Throughput for agent reliability and cost, and monitoring token consumption.
- **Application Design Center** for designing and deploying application infrastructure from templates.
- **Network Connectivity Center** alongside Shared VPC, VPC Network Peering and Private Service Connect.
- **Flux** next to Argo CD as a GitOps tool, plus serverless environments, **short-lived credentials** and feedback loops.

Some older examples were dropped, including Cloud Foundation Toolkit, Jenkins and Packer, and traces moved into the logs and traces objective. Several new products are still changing, so check the current documentation for exact console paths and commands.

## How this course maps to the guide

The course follows the guide in order:

- **Foundations and governance**: organizations, IAM and shared networking; infrastructure as code and runtime environments; cloud development environments and AI for DevOps.
- **CI/CD pipelines**: continuous integration with Cloud Build and Artifact Registry; continuous delivery with Cloud Deploy; secrets, keys and supply chain security.
- **Site reliability engineering**: SLOs and error budgets; service lifecycle, capacity and incidents.
- **Observability and troubleshooting**: logs; metrics, dashboards and alerts; traces and troubleshooting.
- **Performance and cost**: one block on performance data, recommenders and FinOps.

A final block covers exam strategy and review.

## Worked example: one small service, the whole lifecycle

The labs build one small web service called `hello-devops` in your own Google Cloud project. You provision its base infrastructure with Terraform, build it with Cloud Build, store images in Artifact Registry and release it with Cloud Deploy to Cloud Run in two regions, with an approval, a canary and a rollback. You then add Secret Manager, vulnerability scanning, an SLO with a burn-rate alert, log sinks, log-based metrics, uptime checks, dashboards, alerts and traces. The last lab deletes everything.

Each lab practises one exam section.

## Try it

1. Open the official certification page for the Professional Cloud DevOps Engineer exam and note today's length, question count, fee and languages.
2. Open the exam guide linked from that page and confirm its date and the five section weights.
3. Write the five sections in a list with their weights, and mark the one you feel least ready for.
4. Nothing is created in this exercise, so there is nothing to clean up.

## Exam tips

- CI/CD pipelines is the heaviest section, about 30%. Give it the most study time and the most hands-on practice.
- Read each scenario for its constraint, such as least effort, lowest cost or most secure. That word usually decides between two good answers.
- Multiple-select questions say how many answers to choose. Pick exactly that number.
- Expect agents and AI to appear in every section, not just one. Know what each named product is for, even if you have not used it.
- Exam facts change. Check the certification page for the current length, fee and languages before you book.

## Key terms

- **Exam guide**: Google's official list of the sections and objectives an exam measures.
- **Section weight**: the approximate share of exam questions that come from one section.
- **Multiple select**: a question that asks for more than one correct answer.
- **SLO (service level objective)**: a reliability target for a service, such as a share of successful requests.
- **Error budget**: the amount of unreliability an SLO allows before you slow down changes.
- **GitOps**: running deployments from a Git repository that holds the desired state, with tools such as Argo CD or Flux.
