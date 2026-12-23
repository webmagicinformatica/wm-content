# Tests and code coverage in Azure Pipelines, and Azure Test Plans

A build goes red. Someone opens the log, scrolls through two thousand lines and finds one failing test near the bottom. Nobody knows whether it failed yesterday too, or how much of the code the tests even touch. Azure Pipelines can turn test output into a report you can read at a glance, track it over time, and show coverage on every run.

## Running tests

Tests run on the pipeline's own agents: Microsoft-hosted or self-hosted machines are your **test agents**. You run them in two ways:

- **A script step** that calls your test tool, such as `npm test`, `pytest` or `mvn test`.
- **A task**: `DotNetCoreCLI@2` with `command: test` for .NET, which publishes its results automatically, or `VSTest@3`, which runs tests with the Visual Studio Test Platform on Windows agents.

When a test fails, the test step fails, and so does the job. That is how a failing test stops a bad change.

## Publishing results

A script step only leaves an XML results file on the agent. **PublishTestResults@2** reads it and uploads the results to Azure DevOps. It supports the **JUnit**, **NUnit**, **xUnit**, **VSTest** and **CTest** formats. Give it `condition: succeededOrFailed()`, so the results are published even when tests fail, which is exactly when you need them.

The results appear in the run's **Tests** tab: passed, failed and skipped counts, each failure with its error message and stack trace, and the history of each test. They also feed **Analytics**, which powers test reports over time.

## Code coverage

**Code coverage** is the share of your code that the tests run. Your test tool measures it and writes a report, usually in **Cobertura** or **JaCoCo** format. **PublishCodeCoverageResults@2** uploads it, and the run gets a **Code Coverage** tab with a summary and per-file detail.

- **Pull requests**: in Azure Repos, a pull request can show coverage for the changed lines and post a coverage status. You configure it with an `azurepipelines-coverage.yml` file; check the current documentation for its options.
- **Thresholds**: Azure Pipelines doesn't fail a build on low coverage by itself. Either your test tool enforces a minimum (for example Jest's `coverageThreshold`) and fails the step, or a branch policy requires the coverage status check to pass.

Coverage shows what is not tested. A high number doesn't prove the tests check the right things.

## Flaky tests

A **flaky test** passes and fails on the same code. Turn on **flaky test detection** under **Project settings > Test management**. The system marks a test as flaky when it fails and then passes on a re-run of the same pipeline. You can then choose whether flaky failures count against the run's pass rate.

The pipeline's **Analytics** tab includes a **Test failures** report: the tests that fail most, their pass rate over time and how often they are flaky. Fix or quarantine the worst offenders first.

## Worked example

A Node.js project uses Jest with the `jest-junit` reporter installed as a dev dependency:

```yaml
steps:
- script: npm ci
- script: npx jest --ci --reporters=default --reporters=jest-junit --coverage --coverageReporters=cobertura
  displayName: Run tests
- task: PublishTestResults@2
  condition: succeededOrFailed()
  inputs:
    testResultsFormat: JUnit
    testResultsFiles: '**/junit.xml'
- task: PublishCodeCoverageResults@2
  inputs:
    summaryFileLocation: '$(System.DefaultWorkingDirectory)/coverage/cobertura-coverage.xml'
```

Jest writes `junit.xml` and `coverage/cobertura-coverage.xml`. If a test fails, the test step fails the job, but the results still publish because of the condition. The run summary shows the Tests tab with the failing test, and the Code Coverage tab with the percentage.

## Azure Test Plans

Not every test can be automated. **Azure Test Plans** is for planned manual and exploratory testing. It needs a paid access level; check the current pricing page.

- **Test plan**: the testing for a sprint or release.
- **Test suites** group test cases: static, **requirement-based** (linked to a user story) or query-based.
- **Test cases** are work items with steps and expected results. Testers run them in the Test Runner and mark each step passed or failed.
- **Exploratory testing**: the **Test & Feedback** browser extension records notes, screenshots and actions while you explore, and files bugs with that context.
- **Traceability**: because suites link to requirements, the progress report shows which user stories have passing tests. Automated tests can also be associated with test cases.

| | **Pipeline tests** | **Azure Test Plans** |
|---|---|---|
| Who runs them | The pipeline, on every run | People, when planned |
| Best for | Unit and integration tests | Manual, acceptance and exploratory testing |
| Results | Tests tab and Analytics | Test plan progress, linked to requirements |

## Try it

1. In a Node.js test repository, add `jest` and `jest-junit` as dev dependencies and one passing test.
2. Add the pipeline above and run it. Open the **Tests** and **Code Coverage** tabs.
3. Make the test fail, run again, and confirm the results still publish and the run fails.
4. Clean up: revert the failing test, and delete the test pipeline if you don't need it.

## Exam tips

- `PublishTestResults@2` uploads JUnit, NUnit, xUnit, VSTest or CTest results; use `condition: succeededOrFailed()` so failures are published.
- `PublishCodeCoverageResults@2` uploads Cobertura or JaCoCo reports to the Code Coverage tab.
- Coverage minimums come from the test tool or a pull request status check, not from the publish task.
- Flaky test detection is set in Project settings > Test management; the Test failures report shows trends.
- Azure Test Plans: manual and exploratory testing with test plans, suites and cases, linked to requirements.

## Key terms

- **Test results file**: XML output in a format such as JUnit, read by the publish task.
- **Code coverage**: the share of code the tests execute.
- **Flaky test**: a test that passes and fails on the same code.
- **Requirement-based suite**: a test suite linked to a user story.
