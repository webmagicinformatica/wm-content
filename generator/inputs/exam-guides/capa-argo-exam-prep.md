# Certified Argo Project Associate (CAPA): exam curriculum

Source: CNCF, "Certified Argo Project Associate (CAPA) Exam Curriculum" (PDF in the CNCF curriculum repository,
github.com/cncf/curriculum, `CAPA_Curriculum.pdf`), and the Linux Foundation certification page
training.linuxfoundation.org/certification/certified-argo-project-associate-capa. Read on 22 Dec 2026. The domain
names, weights and competencies below are transcribed from the curriculum. The exam facts come from the Linux
Foundation page and the candidate handbook and change, so lessons must tell learners to check them there.

**Exam facts (22 Dec 2026):** beginner (associate) level, from the Linux Foundation and the CNCF. Online,
proctored, multiple-choice exam, 90 minutes. The Linux Foundation page does not list the number of questions or the
pass mark; CNCF community write-ups and candidates report 60 questions and a pass mark of 75%, so lessons say "about
60" and "around 75%, check the current handbook". US$250 for the exam (bundles with a course or a subscription are
offered). One free retake. Exam eligibility lasts 12 months from purchase. The certification is valid for 2 years.
No prerequisites. Counts towards the CNCF Golden Kubestronaut programme.

**Software versions (22 Dec 2026, for the writer, not exam facts):** Argo CD v3.x (v3.6), Argo Workflows v4.x
(v4.1), Argo Rollouts v1.x (v1.11), Argo Events v1.9. The exam tests concepts, resources and fields that are
stable across these versions. Lessons use the current resource names (`argoproj.io/v1alpha1`), avoid version
numbers in narration, and say "check the current documentation" for install commands and flags.

**Who it is for:** engineers who deploy and operate applications on Kubernetes with the Argo projects:
platform, DevOps and site reliability engineers, and developers who use GitOps and workflows. The CAPA shows an
understanding of the Argo project ecosystem, GitOps principles and the ways the four Argo tools are used to
deliver software and run jobs on Kubernetes. Some Kubernetes knowledge (pods, deployments, services, YAML,
kubectl) is expected.

## Domain 1: Argo Workflows (36%)

- Understand Argo Workflow Fundamentals
- Generating and Consuming Artifacts
- Understand Argo Workflow Templates
- Understand the Argo Workflow Spec
- Work with DAG (Directed-Acyclic Graphs)
- Run Data Processing Jobs with Argo Workflows

## Domain 2: Argo CD (34%)

- Understand Argo CD Fundamentals
- Synchronize Applications Using Argo CD
- Use Argo CD Application
- Configure Argo CD with Helm and Kustomize
- Identify Common Reconciliation Patterns

## Domain 3: Argo Rollouts (18%)

- Understand Argo Rollouts Fundamentals
- Use Common Progressive Rollout Strategies
- Describe Analysis Template and AnalysisRun

## Domain 4: Argo Events (12%)

- Understand Argo Events Fundamentals
- Understand Argo Event Components and Architecture

## Notes for the writer

- The curriculum is short; questions go into detail on the resources each tool adds to Kubernetes and their main
  fields: Argo CD `Application`, `AppProject`, `ApplicationSet` (generators), sync and health status, sync
  policies (automated, prune, self-heal), sync options, sync waves and hooks, `ignoreDifferences`; Argo Workflows
  `Workflow`, `WorkflowTemplate`, `ClusterWorkflowTemplate`, `CronWorkflow`, template types (container, script,
  resource, suspend, steps, dag, http, plugin), parameters and artifacts, `withItems`/`withParam`, `when`, retries,
  exit handlers, the artifact repository; Argo Rollouts `Rollout`, canary and blue-green fields, traffic routing,
  `AnalysisTemplate`, `ClusterAnalysisTemplate`, `AnalysisRun`, `Experiment`; Argo Events `EventSource`, `Sensor`,
  `EventBus`, triggers and dependencies.
- Use the official documentation as the reference: argo-cd.readthedocs.io, argo-workflows.readthedocs.io,
  argoproj.github.io/argo-rollouts and argoproj.github.io/argo-events, and the OpenGitOps principles
  (opengitops.dev).
