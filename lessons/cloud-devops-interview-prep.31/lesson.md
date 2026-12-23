# Worked design: a CI/CD and logging platform for many teams

"Fifty product teams each run their own pipelines, store cloud keys in repository secrets and send logs wherever they like. Design a shared platform for them." DevOps and platform engineering interviews ask this kind of question often, because it is the job. The users are developers, and the product is a paved road they actually want to use.

## Step 1: requirements

**Functional**

- Build, test and deploy code from many teams and hundreds of repositories.
- Collect logs and metrics from every service, with dashboards and alerts per team.

**Non-functional**

- **Self-service**: a new repository gets a working pipeline in minutes, without a ticket.
- **Secure**: no long-lived cloud keys; production changes are reviewed.
- **Auditable**: who deployed what, when, and who approved it.
- **Fast feedback**: pull request checks finish quickly, even at busy times.
- **Fair and affordable**: one team can't starve others, and costs are visible per team.

## Step 2: rough estimates

```text
Assume 400 repositories x 20 pipeline runs a day = 8,000 runs a day
Most runs happen in about 8 working hours        = about 1,000 runs an hour
Assume 10 minutes a run: 1,000 x 10 / 60           = about 170 jobs running at peak
Assume 200 services x 5 GB of logs a day          = about 1 TB of logs a day
Keep 30 days searchable                           = about 30 TB in the hot tier
```

So runners must autoscale (quiet at night, about 170 busy at peak), and log retention will drive cost more than anything else.

## Step 3: CI/CD design

- **Shared pipeline templates.** The platform team keeps versioned, reusable templates (GitHub Actions reusable workflows, GitLab CI `include`, Azure Pipelines templates) for build, test, scan, image push and deploy. A team's pipeline is a few lines that call a pinned version. Fixes roll out by releasing a new template version.
- **Runners.** Hosted runners are simplest. If you need private network access or special hardware, run **self-hosted, ephemeral runners** that autoscale on Kubernetes, for example with Actions Runner Controller (ARC): each job gets a fresh runner that is destroyed afterwards, so nothing leaks between jobs.
- **Registries.** Images go to a container registry (Amazon ECR, Azure Container Registry, Google Artifact Registry or GHCR) and packages to an artifact repository, with immutable tags and clean-up policies.
- **Environments with approvals.** Dev, staging and production as separate environments. Production deployments need a reviewer and run only from the main branch.

## Step 4: deep dive on security

- **OIDC instead of stored keys.** OpenID Connect (OIDC) lets each pipeline job get a short-lived identity token from the CI system. The cloud is set up to trust that issuer and exchanges the token for temporary credentials, limited by repository, branch or environment. Nothing long-lived sits in repository secrets to leak. On AWS this is an IAM role with a web identity trust policy; on Azure, workload identity federation on a Microsoft Entra app or managed identity; on Google Cloud, Workload Identity Federation.
- **Secret management.** Remaining secrets live in a secrets manager or the CI system's encrypted secrets, scoped to environments, never in code.
- **Signed artifacts.** The pipeline signs images and records provenance (for example with Sigstore cosign or GitHub artifact attestations), and produces an SBOM, a list of the components inside.
- **Policy checks.** Pipelines and clusters enforce rules automatically: only signed images from the approved registry, no containers running as root, required scans passed. Tools such as Open Policy Agent or Kyverno do this.
- **Audit.** CI logs, approvals and cloud audit logs are kept, so every production change can be traced.

## Step 5: logging and metrics

- An **agent** on every node, such as Fluent Bit or the OpenTelemetry Collector, ships logs with labels for team, service and environment.
- Logs land in a **central store**: Grafana Loki or OpenSearch if you run it yourself, or Amazon CloudWatch Logs, Azure Monitor Logs or Google Cloud Logging if you buy it.
- Metrics go to Prometheus or a managed Prometheus service, with **Grafana dashboards and alerts per team**, routed to that team's on-call.
- **Retention and cost tiers**: keep logs searchable for a short period (for example 7 to 30 days), then move them to cheap object storage for as long as compliance requires. Drop or sample noisy debug logs at the agent.

## Multi-tenancy

- **Isolation**: a namespace or project per team, role-based access control (RBAC) so teams see only their own resources and logs, and separate runner pools for production deployments.
- **Quotas**: limits on runners, CPU, memory and log volume per team, so one team's spike doesn't slow everyone.
- **Cost allocation**: tags and labels on every resource and log stream, so each team sees what it uses (showback) or is charged for it (chargeback).

## Trade-offs

| Decision | Option A | Option B |
|---|---|---|
| Build vs buy | Self-run runners and logging: control, more work | Hosted runners and managed logging: less work, usage-based cost |
| One cluster vs many | One shared cluster: efficient, simpler | Cluster per team or environment: stronger isolation, smaller blast radius |
| Retention vs cost | Long hot retention: easy investigations | Short hot tier plus archive: much cheaper |

A sensible default: buy what isn't your company's specialty, keep production deploy runners isolated, and keep the hot log tier short.

## Try it

1. Write five requirements for a platform at a company you know or imagine.
2. Redo the runner estimate with your own numbers.
3. Sketch the OIDC flow: job, token, cloud trust, temporary credentials. Nothing to clean up.

## Common mistakes

- **Long-lived cloud keys in CI secrets** when OIDC is available.
- **Shared, long-running self-hosted runners**, where one job can leave files or credentials for the next.
- **Keeping every log hot forever**, which makes logging the biggest bill.
- **No per-team quotas or cost labels**, so nobody can see or limit usage.
- **Forgetting the developer experience**: if the paved road is slow, teams build their own.

## Key terms

- **Reusable template**: a shared, versioned pipeline that teams call instead of copying.
- **Ephemeral runner**: a CI runner used for one job and then destroyed.
- **OIDC federation**: exchanging a short-lived CI identity token for temporary cloud credentials.
- **SBOM**: software bill of materials, a list of components in an artifact.
- **Multi-tenancy**: many teams sharing a platform safely, with isolation and quotas.
