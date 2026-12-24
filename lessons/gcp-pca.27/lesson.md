# Testing and validating software and infrastructure: load, integration and policy tests

A retailer launches a sale. Every unit test passed, the code review was clean, and the deployment went smoothly. Twenty minutes later checkout slows to a crawl: the database connection pool was sized for normal traffic, and nobody had tested peak load. The same week, a Terraform change opens a storage bucket to the public, because nothing checked the plan against policy. Good testing proves that the **application**, the **infrastructure** and the **change itself** behave as intended, before and after release.

## The test pyramid

| Level | What it checks | Where it runs | How many |
|---|---|---|---|
| **Unit** | One function or class, dependencies faked | Every commit, in the build | Many, fast |
| **Integration** | Components together: service and database, service and queue | After the build, in an ephemeral or test environment | Fewer |
| **End-to-end** | A full user journey through the real system | Staging, before release | A few critical journeys |

Most tests sit at the bottom, where they are fast and cheap. A pyramid turned upside down, with mostly end-to-end tests, is slow and fragile.

## Load and performance testing

- **Baseline test**: normal traffic, to record latency, error rate and cost per request.
- **Peak (stress) test**: ramp up to the expected peak and beyond, to find the breaking point and see whether autoscaling keeps up.
- **Soak test**: steady load for hours, to find memory leaks, connection exhaustion and slow drift.

Open-source tools such as **Locust** or **JMeter** can run as distributed load generators on **GKE**, so you can scale the number of simulated users. Watch **quotas**: both the load generators and the system under test can hit project quotas or autoscaler limits, so check them first and test in a separate project from production where you can. A good result is a graph where requests climb to peak while the autoscaler adds capacity and latency stays flat.

## Testing infrastructure as code

Infrastructure changes deserve tests too:

1. `terraform fmt -check` and `terraform validate` catch syntax and type errors.
2. `terraform test` runs test files (`.tftest.hcl`) that create or plan resources and check assertions.
3. `terraform plan` shows exactly what will change; reviewers read it before approval.
4. **Policy checks** compare the plan with your rules. `gcloud beta terraform vet` checks a plan against a policy library of constraints, such as "no public buckets". **Policy Controller** enforces policies on GKE clusters at admission time.

## Emulators and ephemeral environments

Local **emulators** for Pub/Sub, Firestore, Bigtable and Spanner let developers and CI run integration tests without cloud resources or cost, for example `gcloud beta emulators pubsub start`. Emulators do not match production in every detail, so keep some tests against real services.

**Ephemeral environments** are short-lived copies of the stack, created per pull request with infrastructure as code and destroyed after the tests. Cloud Run revision tags can also give a new revision its own URL with no production traffic.

## Validating a migration

- **Data checks**: row counts, checksums and sample comparisons between source and target (the open-source Data Validation Tool helps).
- **Parallel runs**: old and new systems process the same input, and you compare the outputs.
- **Canary users**: move a small group first, watch errors and feedback, then widen.

## Security testing

- **Dependency and container scanning** in the pipeline, for example Artifact Analysis on images in Artifact Registry.
- **Dynamic application security testing (DAST)**: probe the running app, for example with Web Security Scanner.
- **Penetration tests**: you do not need to notify Google before testing your own projects, but you must follow the Acceptable Use Policy and terms of service, and test only your own resources.

## Where testing fits in the SDLC

Testing starts before code. **Architecture reviews** and **threat models** at design time decide what must be tested: the failure modes, the trust boundaries and the load targets. Those turn into test cases and pipeline gates.

## Worked example: a pipeline with gates

A team's pipeline for a service and its Terraform:

```bash
terraform fmt -check && terraform validate
terraform test

terraform plan -out=tfplan
terraform show -json tfplan > tfplan.json
gcloud beta terraform vet tfplan.json --policy-library=policy-library
```

Gates in order: unit tests and image scanning at build; integration tests in an ephemeral environment; the policy check on the plan; a peak load test in staging; then a canary release to production. A failure at any gate stops the change.

## Try it

1. Open Cloud Shell. Start the Pub/Sub emulator: `gcloud beta emulators pubsub start --project=test-project` (install the component if prompted).
2. In a second tab, run `$(gcloud beta emulators pubsub env-init)`. Client libraries in that tab now talk to the emulator instead of the real service.
3. In a folder with any small Terraform file, run `terraform init` and `terraform validate`.
4. Clean up: stop the emulator with Ctrl+C. Nothing was created in your project.

## Exam tips

- "Will it handle the expected peak" calls for a load test in a production-like environment, not more unit tests.
- Catch non-compliant infrastructure before deployment by checking the Terraform plan against policy.
- Penetration testing your own projects needs no notice to Google, but follow the Acceptable Use Policy.
- Emulators for fast, free integration tests; ephemeral environments for realistic ones.

## Key terms

- **Soak test:** a long test at steady load to reveal slow failures.
- **Ephemeral environment:** a temporary copy of the stack for testing one change.
- **Policy check:** an automated test that infrastructure meets organisational rules.
- **Parallel run:** running old and new systems side by side and comparing results.
