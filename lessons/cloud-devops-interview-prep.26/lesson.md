# Scenario: a pipeline fails or a deployment goes wrong

"Your pipeline was green yesterday. Today it fails, and nobody changed the code. What do you do?" A second version of the question follows the release: "The deployment succeeded, but errors jumped. What now?" Both come up in DevOps interviews because they test whether you can read logs calmly, roll back without panic and stop the same thing happening again.

## Read the failing step from the first error

A failed CI/CD run can print hundreds of lines. The last line is usually just a summary, such as `Error: Process completed with exit code 1.` The real cause is higher up.

In GitHub Actions:

1. Open the repository's **Actions** tab and click the failed run.
2. Click the failed job (marked with a red cross). The failed step is expanded.
3. Scroll up from the end of the step to the **first** error, warning or failed test. Later errors are often side effects of the first one.

If the log isn't enough, use **Re-run jobs > Re-run failed jobs** and tick **Enable debug logging** to get more detail. Re-running also tells you whether the failure is **flaky** (fails only sometimes) or repeatable.

A worked example from a Python project:

```text
Run pytest -q
.F                                                   [100%]
FAILED test_app.py::test_healthz - assert 500 == 200
1 failed, 1 passed in 0.41s
Error: Process completed with exit code 1.
```

The useful line is `FAILED test_app.py::test_healthz - assert 500 == 200`: the health endpoint returned 500 instead of 200. The final line only says the step failed.

## Common pipeline failures

| Failure | Typical clue in the log | Typical fix |
|---|---|---|
| A test fails | `FAILED`, `AssertionError` | fix the code, or the test if the behaviour changed on purpose |
| A dependency or cache change | an import error or new behaviour with no code change | pin versions in `requirements.txt`, clear or re-key the cache |
| An expired secret or token | `401`, `403`, "bad credentials", "unauthorized" | rotate the secret, or move to OIDC federation instead of long-lived keys |
| Missing permissions | "denied" or "resource not accessible by integration" | add the needed `permissions:`, for example `packages: write` to push to GHCR |
| A runner issue | "no space left on device", or a job stuck waiting for a runner | free space, check the self-hosted runner is online, re-run |

"Nobody changed the code" is a strong clue: something **outside** the code changed. That is usually a new version of a dependency or base image, an expired secret, or a change to the runner.

## "It works on my machine"

When a build passes locally but fails in the pipeline, compare three things:

- **Versions:** your laptop has Python 3.12 while the runner uses another version, or a different tool version. Pin them in the workflow (for example `python-version` in `actions/setup-python`) and in your Dockerfile.
- **Environment variables and secrets:** your shell has a variable set that the pipeline doesn't, or a repository secret was never created.
- **Files not committed:** a file you forgot to `git add`, or one hidden by `.gitignore`. Also check letter case in file names: Linux runners treat `App.py` and `app.py` as different files, while some laptops don't.

Running the same container image locally that the pipeline uses removes most of these differences.

## A deployment goes wrong

The pipeline succeeded and the new version is live, but users see errors.

1. **Watch the signals after every deploy:** error rate, latency and health checks. A spike that starts at the deploy time points at the release.
2. **Roll back first** to the previous image tag. Because your images are tagged with the commit SHA, you know exactly which image ran before:

   ```bash
   kubectl rollout undo deployment/shop-app
   kubectl rollout status deployment/shop-app
   ```

   Without Kubernetes, the same idea applies: deploy the previous tag again, for example by setting `image:` in your Compose file to `ghcr.io/<your-username>/devops-portfolio-app:<previous-sha>` (in place of `build: .`) and running `docker compose up -d`.
3. **Confirm recovery:** the error rate drops and health checks pass.
4. **Then investigate:** compare the two versions, read the logs from the failed release, and reproduce the problem in a test environment.

## Prevention

- **Pinned versions** for dependencies, base images and actions, so builds don't change by themselves.
- **Required checks** on the main branch, so nothing merges without passing tests.
- **Canary or blue/green releases**, so a bad version reaches few users, or can be switched back in one step.
- **Alerts after deploys** on error rate and health, so you find out before users report it.

## Tell it as a story from your own project

Interviewers prefer a real story to a list. If you built the portfolio pipeline, you already have one: you broke a test on purpose and watched the pipeline stop the change. Tell it in four parts:

1. **What broke:** "A pull request changed the health endpoint and the test job failed."
2. **How you found it:** "I opened the failed run and read the first failed test, not the last line."
3. **What you did:** "I fixed the handler, pushed, and the checks went green before merge."
4. **What you changed:** "I made the test job a required check, so a red build can't be merged." Only say this if you did it: in your repository, **Settings > Rules > Rulesets** can require the `test` check on `main`.

## Try it

1. In your `devops-portfolio-app` repository, create a branch and change `/healthz` in `app.py` so it returns a status code other than 200.
2. Open a pull request and wait for the test job to fail.
3. Open the failed run, find the first `FAILED` line, and write down what it tells you.
4. Close the pull request without merging and delete the branch (clean-up).

## Common mistakes

- Reading only the last line of a failed log and reporting "exit code 1" as the cause.
- Re-running a failed job again and again without reading the log.
- Debugging a bad release in production instead of rolling back first.
- Tagging images only as `latest`, so there is no clear previous version to roll back to.
- Telling a generic story instead of one from a project you can explain in detail.

## Key terms

- **Flaky test:** a test that passes and fails on the same code.
- **Required check:** a status check that must pass before a pull request can merge.
- **Rollback:** returning to the previous working version.
- **Canary release:** sending a small share of traffic to a new version before all of it.
- **Blue/green deployment:** running old and new versions side by side and switching traffic between them.
- **OIDC federation:** letting a pipeline get short-lived cloud credentials instead of storing long-lived keys.
