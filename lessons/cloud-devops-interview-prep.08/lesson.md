# Three projects for your target role: a plan you can finish

Many people start a portfolio with a big idea: a microservices shop on Kubernetes across three clouds, with a service mesh. Three weekends later it half works, the README is empty, and there is nothing to show in an interview. A better plan is three smaller projects that build on each other, each one finished and documented before the next begins. Together they cover what cloud and DevOps interviewers ask about most: shipping code, running it, and explaining your choices.

## The three-project ladder

Think of the plan as a ladder. Each rung uses what you built on the one below.

| Project | What you build | Tools | Interview stories it gives you |
|---|---|---|---|
| 1. Portfolio site | A personal site on GitHub Pages that links to your profile, resume and projects | GitHub, Markdown, GitHub Pages | How you present your work; how Pages publishes from a branch |
| 2. Containerised app with CI/CD | A small Python Flask app (`devops-portfolio-app`) with `/` and `/healthz`, a test, a Dockerfile and a GitHub Actions pipeline that tests, builds and publishes an image to GitHub Container Registry (GHCR), plus a `v1.0.0` release | Python, pytest, Docker, GitHub Actions, GHCR | Dockerfile choices, pipeline stages, secrets in pipelines, tagging and rollbacks |
| 3. Observable app with IaC | The same app with a `/metrics` endpoint, Prometheus and Grafana in Docker Compose, a runbook, a blameless postmortem, and infrastructure as code checked in the pipeline | Prometheus, Grafana, Docker Compose, Terraform | What you monitor and alert on, how you handled an outage, plan and apply, state |

**Project 1** is your shop window. It is quick to build and gives every other project a home.

**Project 2** is the core. It shows the full path from a code change to a published, versioned container image, which is the daily work of most DevOps roles.

**Project 3** shows that you think about running software, not only shipping it. Metrics, a dashboard, a runbook and a postmortem are what SRE and operations interviews dig into. Adding Terraform, even just formatting and validation in the pipeline, shows you treat infrastructure as reviewable code.

Because projects 2 and 3 are one repository growing over time, the commit history tells a clear story of steady work.

## Tweak the plan for your target role

The core ladder suits most cloud and DevOps roles. Add one extra on top, based on the role you chose from your skills map:

- **Cloud engineer:** deploy the app to one cloud provider with Terraform, for example to a container service, with a budget alert, the smallest resources and `terraform destroy` written in the README.
- **SRE:** go deeper on project 3. Define a simple availability target, write an alert rule for error rate, and practise the outage drill until the runbook works without guesswork.
- **Platform engineer:** run the app on a local Kubernetes cluster (for example kind or minikube in a Codespace) with a Deployment, a Service and readiness and liveness probes that call `/healthz`.
- **DevOps engineer:** add a second environment or a manual approval step to the pipeline, and a security scan of the image.

Pick **one** extra. One finished extra is worth more than three started ones.

## Scope each project into evening-sized milestones

A milestone is a small piece you can finish in one evening, commit and tick off. Small milestones keep you moving and make the commit history readable.

Project 2 as milestones:

1. Create the repository and write the README skeleton with a diagram.
2. Write `app.py` with `/` and `/healthz`, and `requirements.txt`.
3. Add `test_app.py` and get pytest passing.
4. Write the Dockerfile and `.dockerignore`; build and run the image.
5. Add the GitHub Actions workflow that runs tests on pull requests.
6. Extend it to build and push the image to GHCR on pushes to `main`.
7. Tag `v1.0.0`, write a release note and add the status badge.

Each step ends with something that works. If you miss an evening, you lose one step, not the whole plan.

A simple way to track milestones is a checklist in the README or a GitHub issue per milestone. Close each one with a commit that mentions it.

## Free or cheap first

You can build all three projects without a cloud account:

- **GitHub Codespaces** gives personal accounts a monthly free allowance of compute and storage. Check your current usage under your account's billing settings, stop a codespace when you finish, and delete ones you no longer need, because stored codespaces use storage.
- **GitHub Actions** is free for public repositories on standard GitHub-hosted runners.
- **GitHub Pages** is free for public repositories.
- **GitHub Container Registry** is free for public packages.

Cloud deployments are optional extras. If you add one, set a **budget alert** first, use the smallest resources, write down how to delete everything, and delete it when you have your screenshots. Check the provider's current pricing page; never assume something is free.

## A worked example

Sana is targeting SRE roles. Her plan:

- **Week 1:** portfolio site live, linking to her GitHub profile.
- **Weeks 2 and 3:** `devops-portfolio-app` with tests, Dockerfile, pipeline, GHCR image and `v1.0.0` release, one milestone per evening.
- **Weeks 4 and 5:** metrics, Prometheus and Grafana in Compose, a runbook, an outage drill and a postmortem; Terraform formatting and validation in the pipeline.
- **Her extra:** an error-rate alert rule and an availability target in the README.

At the end she has three links for her resume and at least six interview stories.

## Try it

1. Open your skills map and note your target role.
2. Write the three projects in a `projects-plan.md` file in your private career repository, with the tools for each.
3. Choose one role-specific extra and add it under project 3.
4. Break project 2 into evening-sized milestones and put a target week next to each.
5. Check your Codespaces usage in your GitHub billing settings so you know your allowance. Nothing to clean up.

## Common mistakes

- Starting a huge project that never reaches a working state.
- Building three unrelated projects instead of a ladder that builds on itself.
- Adding every role extra at once and finishing none.
- Leaving a cloud deployment running with no budget alert and no clean-up notes.
- Forgetting to stop or delete codespaces when you finish a session.

## Key terms

- **Milestone:** a small, finishable piece of a project, sized for one session.
- **GitHub Container Registry (GHCR):** GitHub's registry for container images, at `ghcr.io`.
- **Budget alert:** a notification when cloud spending passes a threshold you set; it does not stop spending.
- **Infrastructure as code (IaC):** defining infrastructure in files that can be reviewed, versioned and applied repeatably.
