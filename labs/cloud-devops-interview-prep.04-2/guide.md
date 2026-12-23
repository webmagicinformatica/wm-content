# Lab: Write a project README with a Mermaid architecture diagram

**Goal:** Create the public `devops-portfolio-app` repository and give it a complete README: every section a reviewer expects and a Mermaid architecture diagram that renders on github.com. You build the app itself in this repository later; for now, the README is the plan and the shop window.

**Where and cost:** A new public repository on github.com, in a browser. Allow about 15 minutes. Free.

## Before you start

- Sign in to github.com. Note your username in lowercase; container image names in GitHub Container Registry (GHCR) must be lowercase, so the diagram uses the lowercase form.
- Keep this rule in mind: the README describes what you **plan** to build, and says "coming soon" where it isn't built yet. Never describe a part as working before it is.

## Step 1: Create the repository

1. Select **+** (top right) **> New repository**.
2. Fill in the form:
   - **Owner:** your personal account.
   - **Repository name:** `devops-portfolio-app`
   - **Description:** `A containerised Flask app with CI/CD to GHCR and Prometheus and Grafana monitoring`
   - **Visibility:** **Public**
   - **Add README:** turn it on.
   - Leave **.gitignore** and **License** as **None** for now.
3. Select **Create repository**.

## Step 2: Write the README sections

1. Select `README.md`, then the pencil icon (**Edit this file**).
2. Replace the content with the template below. Then change `your-username` to your lowercase username in the image name and the link, and rewrite any sentence that doesn't match your plan.

````markdown
# devops-portfolio-app

A small web service, packaged as a container, that is tested, built and published automatically and monitored with dashboards.

## What it is and why

A Python Flask app with a home page (`/`) and a health check (`/healthz`). I built it to practise the full path from a code change to a running, monitored container: tests, a Dockerfile, a CI/CD pipeline, a versioned release, metrics, a runbook and a postmortem.

## Architecture

```mermaid
flowchart LR
    user([User]) -->|HTTP| app["Container app<br/>Flask + gunicorn on port 8000<br/>/ and /healthz"]
    dev([Developer]) -->|push or pull request| ci["GitHub Actions pipeline<br/>pytest, docker build"]
    ci -->|push image| ghcr[("GHCR<br/>ghcr.io/your-username/devops-portfolio-app")]
    ghcr -.->|docker pull| app
    prom["Prometheus :9090"] -->|"scrapes /metrics"| app
    graf["Grafana :3000"] -->|queries| prom
```

Users call the app on port 8000. GitHub Actions tests every change and publishes the image to GitHub Container Registry. Prometheus scrapes the app's metrics and Grafana shows them on a dashboard.

## Tools

- Python, Flask, gunicorn and pytest for the app and its test
- Docker for the container image, Docker Compose for the local monitoring stack
- GitHub Actions and GitHub Container Registry (GHCR) for CI/CD
- Prometheus and Grafana for metrics and dashboards
- GitHub Codespaces as the development environment

## How to run it

Coming soon. The planned commands, run in a Codespace:

```bash
docker build -t devops-portfolio-app .
docker run --rm -p 8000:8000 devops-portfolio-app
curl http://localhost:8000/healthz
```

## How the pipeline works

Coming soon. Plan: pull requests run pytest. Pushes to `main` and `v*` tags also build the image and push it to `ghcr.io/your-username/devops-portfolio-app`, tagged with the commit SHA and the version tag, using the built-in `GITHUB_TOKEN`.

## Decisions and trade-offs

Coming soon. Planned decisions to explain:
- A slim, pinned Python base image instead of `latest`, for smaller and repeatable builds.
- gunicorn instead of the Flask development server, because the development server is not meant for production.
- The built-in `GITHUB_TOKEN` instead of a personal access token, so no long-lived token is stored.

## Costs and clean-up

- Runs in GitHub Codespaces and GitHub Actions on a public repository, within the free allowance for personal accounts. Stop the codespace when you finish.
- The public image in GHCR is free to keep.
- To remove everything: delete the codespace, delete the package under **Packages**, then delete this repository.

## What I'd improve

Coming soon: a list of next steps once the project is built.
````

3. Select the **Preview** tab. The diagram should appear as boxes and arrows, not as code. If the preview shows an error box instead, compare the Mermaid block with the template character by character: labels that contain `/`, `:` or `+` must stay inside double quotes, and every `[`, `(` and `"` needs its partner.

## Step 3: Commit and check it on github.com

1. Select **Commit changes...**. In the dialog:
   - **Commit message:** `Write README with sections and architecture diagram`
   - Keep **Commit directly to the `main` branch**.
   - Select **Commit changes**.
2. Open the repository's main page (**Code** tab). Scroll to the README and check that:
   - the **Architecture** section shows a rendered diagram with User, Container app, GitHub Actions pipeline, GHCR, Prometheus and Grafana, and the arrows between them;
   - every section heading from the template is there.
3. Open the repository on your phone too, and check that the diagram is readable. You can zoom or pan it if it is small.
4. Optional: add `devops-portfolio-app` to your pinned repositories (**Your profile > Customize your pins**) and update the link on your portfolio site from "in progress" when the app works.

**Fallback in a terminal** (a Codespace or your laptop with `gh` signed in):

```bash
gh repo create devops-portfolio-app --public --add-readme \
  --description "A containerised Flask app with CI/CD to GHCR and Prometheus and Grafana monitoring"
gh repo clone devops-portfolio-app
cd devops-portfolio-app
```

Paste the template into `README.md`, then run `git add README.md`, `git commit -m "Write README with sections and architecture diagram"` and `git push`. Open the repository on github.com to check the diagram renders.

## Check your work

- The public repository `devops-portfolio-app` exists under your account.
- Its README has every section: What it is and why, Architecture, Tools, How to run it, How the pipeline works, Decisions and trade-offs, Costs and clean-up, What I'd improve.
- The Mermaid diagram renders as a diagram on github.com.

## Clean up

None: you build on this repository in the next steps of the project, adding the app, the Dockerfile, the pipeline and the monitoring stack. Keep it public.
