# A comprehensive testing strategy: local, unit, integration and load tests

Your team runs every test on every pull request, and a pull request now waits forty minutes for feedback. Developers stop waiting, merge on a hunch, and the slow end-to-end suite fails on main twice a week. The problem is not too many tests. It is the wrong tests in the wrong places. A testing strategy decides which tests exist, how many of each, and where in the pipeline each one runs.

## The test pyramid

- **Unit tests** form the wide base: many of them, each testing one function or class in milliseconds, with no network or database.
- **Integration tests** sit in the middle: fewer of them, checking that your code works with a real database, queue or another service.
- **End-to-end tests** are the narrow top: a few journeys through the whole system, such as sign in and place an order. They are slow and break more easily, so keep them to the paths that matter most.

Load tests sit beside the pyramid. They don't check whether a feature works; they check whether it keeps working under many users.

## Shift left: test before the pipeline

Shifting left means finding problems as early as possible, where they cost least to fix.

- Run unit tests locally before you push; most test runners have a watch mode.
- Add **pre-commit hooks** that run a linter and fast tests on changed files, with tools such as Husky or the pre-commit framework.
- Keep the local suite fast enough that people actually run it.

## Integration and contract tests

Integration tests need real dependencies. Two common ways to provide them:

- **Service containers**: GitHub Actions and Azure Pipelines can start a container, such as a PostgreSQL database, beside the job for the length of the run.
- **A test environment**: a shared, deployed environment for tests that need more than one container.

When services are owned by different teams, add **contract tests**. The consumer records what it expects from an API, and the provider's pipeline checks that it still meets that contract. Tools such as Pact do this. Contract tests catch breaking changes without a full end-to-end run.

```yaml
jobs:
  integration:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: test-only
        ports:
          - 5432:5432
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run test:integration
        env:
          DATABASE_URL: postgres://postgres:test-only@localhost:5432/postgres
```

The password here is a throwaway value for a container that exists only during the job.

## Load tests with Azure Load Testing

Azure Load Testing runs JMeter or Locust scripts at scale from Azure. You describe the test in a YAML file and set **fail criteria**, so the run fails when the app is too slow or returns too many errors:

```yaml
version: v0.1
testId: octo-app-load
testType: JMX
testPlan: load.jmx
engineInstances: 1
failureCriteria:
  - avg(response_time_ms) > 500
  - percentage(error) > 5
```

Run it from a pipeline with the `AzureLoadTest@1` task in Azure Pipelines or the `azure/load-testing@v1` action in GitHub Actions. If a fail criterion is met, the pipeline step fails. The thresholds above are examples; choose yours from your service-level objectives. Load tests use Azure resources and cost money, so check the current pricing page and run them where they add value.

## Where each test runs

| When | What runs |
|---|---|
| Before a commit | Linter and fast unit tests (pre-commit hook) |
| Every pull request | All unit tests, integration tests with service containers, code coverage |
| Merge to main | The same, plus contract tests and a deployment to a test environment |
| Nightly | Full end-to-end suite and longer load tests |
| Before production | Smoke tests and a short load test on staging |

Fast, cheap feedback goes first. Slow, expensive tests run less often, but on a fixed schedule so problems still surface within a day.

## Test data, environments and flaky tests

- **Test data**: create it in the test, or load a small known dataset. Never copy production data that contains personal information.
- **Environments**: create test environments from infrastructure as code so they match production and can be rebuilt.
- **Flaky tests**: a test that passes and fails on the same code erodes trust in the whole suite. Agree a policy: quarantine a flaky test, open a work item, and fix or delete it within a set time. Azure Pipelines can detect and report flaky tests; check the current documentation for the settings.

## Copilot helps write tests

GitHub Copilot can draft unit and integration tests and generate test data from your code. Ask it for edge cases too: empty input, very large values, time zones, errors from dependencies. Then review what it wrote. Check that each assertion tests real behaviour, not just that the code runs, and that the edge cases you care about are covered.

## Try it

1. Add a pre-commit hook in a test repository that runs your unit tests.
2. Add the integration job above to a GitHub Actions workflow and run it on a pull request.
3. Ask Copilot to suggest three edge-case tests for one function, and review the assertions.
4. Clean up: remove the hook and the test workflow if you don't want to keep them.

## Exam tips

- The pyramid: many unit tests, fewer integration tests, few end-to-end tests.
- Use service containers for integration tests in a pipeline job; contract tests check APIs between teams.
- Azure Load Testing runs JMeter or Locust scripts, and fail criteria fail the pipeline.
- Run fast tests on every pull request and slow ones nightly or before production.
- Copilot drafts tests; people review the assertions and edge cases.

## Key terms

- **Shift left**: testing earlier in the development process.
- **Service container**: a container started beside a pipeline job, such as a database.
- **Contract test**: a test that checks a service still meets what its consumers expect.
- **Fail criteria**: thresholds that make a load test fail.
- **Flaky test**: a test with inconsistent results on the same code.
