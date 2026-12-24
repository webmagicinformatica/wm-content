# Final review: processes, implementation and operations

The last three sections (technical and business processes, managing implementation, and solution and operations excellence) make up about 40% of the exam. Their questions are less about which product and more about **how teams work**: releasing safely, testing, advising developers, running production and improving over time. This review gives you the decision rules, then a plan for your last week.

## Technical processes

- **SDLC and CI/CD:** source in Git, **Cloud Build** to build and test, **Artifact Registry** for images, **Cloud Deploy** to promote through environments with approvals and rollback.
- **Testing:** unit, integration, load and security tests in the pipeline; emulators for local tests; test clones and data validation for migrations.
- **Troubleshooting:** start from symptoms in Cloud Monitoring, follow traces and logs, then fix the cause and write a blameless post-mortem.
- **Governed provisioning:** approved templates (Terraform modules, Infrastructure Manager, a service catalogue) so teams self-serve within guardrails.

## Business processes

- **Stakeholders:** map influence and interest; agree a RACI with one accountable person per decision.
- **Change management:** explain why, train people, run a pilot, measure adoption.
- **Skills:** assess gaps, plan training and certification, build a cloud centre of excellence.
- **Cost:** budgets and alerts, labels for chargeback, committed use discounts for steady load, recommendations to remove waste.

## Managing implementation

- **Environments:** separate projects for development, test and production; promote the same artifact.
- **Release strategies:** rolling, blue-green and canary (traffic splitting on Cloud Run, Cloud Deploy canary).
- **APIs:** **Apigee** for full API management (security, quotas, analytics, developer portal); API Gateway for simple serverless APIs.
- **Infrastructure as code:** Terraform with state in Cloud Storage, reviewed in pull requests, policy checks before apply.
- **Developer tools:** Cloud Shell Editor, Cloud Code, Cloud Workstations, local emulators.
- **Calling Google APIs:** client libraries, Application Default Credentials, retries with exponential backoff, quotas planned per project.

## Operations excellence

- **Operational excellence pillar:** operational readiness, incident management, automation, continuous improvement.
- **Observability:** Cloud Monitoring, Logging and Trace; SLOs with error budgets; alerts on symptoms routed to on-call channels.
- **Releases:** small, frequent, automated, with fast rollback.
- **Support:** Google Cloud Customer Care plans, Personalized Service Health for incidents that affect you, clear case priorities and escalation.
- **Reliability testing:** load tests before peaks, chaos engineering (fault injection) in controlled experiments, penetration tests on your own resources under the Acceptable Use Policy.

## Decision rules at a glance

| Question says | Think |
|---|---|
| Release with less risk | Canary or blue-green with automated rollback |
| Teams create resources inconsistently | Templates and IaC with policy checks |
| Partners need secure, metered APIs | Apigee |
| Alerts are ignored | SLO-based alerts routed to on-call |
| Will it survive Black Friday | Load test, then autoscaling and quotas |
| Prove resilience | Chaos experiments with a small blast radius |

## The last week

1. **Re-read the four case studies**, and your one-page note for each.
2. Take **practice exam 1** under timed conditions.
3. Build a **gap list** from every wrong or guessed answer, and review those lessons.
4. Take **practice exam 2**, then review gaps again.
5. The day before: rest, check your exam booking, ID and test setup.

## Exam tips

- Process questions reward the answer that is **repeatable and automated**.
- People matter: training and communication are valid parts of an answer.
- Prefer small, reversible changes over big-bang releases.

## Key terms

- **RACI:** responsible, accountable, consulted, informed.
- **Error budget:** the unreliability an SLO allows.
- **Canary:** releasing to a small share of users first.
- **Blameless post-mortem:** a review focused on causes, not people.
