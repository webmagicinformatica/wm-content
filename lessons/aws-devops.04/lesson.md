# Automated tests in AWS pipelines: CodeBuild test reports, code coverage and pull request builds

A test fails in the pipeline at 6 p.m. The build log is three thousand lines long, and the only clue is "exit status 1" near the bottom. Someone scrolls for ten minutes to find which test broke. With test reports, the same failure is one red row with the test name and the error, and the pull request that caused it never got merged in the first place.

## Which tests run where

Different tests belong at different points, because they cost different amounts of time and need different environments:

| Stage | Tests | Why there |
|---|---|---|
| Pull request and every commit | Linting, unit tests, static and secret scans | Fast, no environment needed, catch problems before merge |
| After deploying to a test environment | Integration and API tests, security scans of the running app | Need real AWS resources and dependencies |
| Before production | Acceptance, user interface and load tests | Slow and closest to real use; run on a production-like copy |

Run the cheapest tests first, so most problems are caught in minutes.

## Exit codes decide pass or fail

AWS CodeBuild runs the commands in each buildspec phase. If any command returns a **non-zero exit code**, the phase fails. A failed `build` phase fails the build, and a failed build fails the pipeline action. Every test runner already works this way: `pytest`, `npm test` and `mvn test` exit with a non-zero code when a test fails. The `on-failure` setting on a phase can be `ABORT` (stop), `CONTINUE`, or a `RETRY` option that runs the phase again, and a `finally` block runs clean-up commands either way.

## Test and coverage reports

The buildspec `reports` section tells CodeBuild where the result files are. CodeBuild then shows them in **report groups**, with trends across builds.

- **Test reports**: JUnit XML, NUnit, TestNG, Cucumber JSON and Visual Studio TRX.
- **Code coverage reports**: JaCoCo, Cobertura, Clover, SimpleCov and LCOV.

```yaml
version: 0.2
phases:
  install:
    commands:
      - pip install -r requirements.txt pytest pytest-cov
  build:
    commands:
      - pytest --junitxml=reports/junit.xml --cov=app --cov-report=xml:reports/coverage.xml
  post_build:
    commands:
      - python scripts/coverage_gate.py reports/coverage.xml 80
reports:
  unit-tests:
    files: [junit.xml]
    base-directory: reports
    file-format: JUNITXML
  coverage:
    files: [coverage.xml]
    base-directory: reports
    file-format: COBERTURAXML
```

## Quality gates

A report shows coverage, but it doesn't fail the build on its own. A **quality gate** is a command that reads the coverage file and exits with a non-zero code when coverage falls below your threshold, such as 80%. The same idea works for lint warnings, vulnerability counts or performance numbers: turn the rule into an exit code.

## Pull request builds

Tests should run before code reaches `main`. A CodeBuild **webhook** on the repository starts a build on pull request events, and **filter groups** narrow which events count (for example, pull requests against `main` that change files under `src/`). CodeBuild reports the result back to the pull request as a status check. In the Git provider, make that check required, so a failing pull request can't be merged. A V2 pipeline can also be triggered by pull request events when you want more than one build step.

## Calling AWS services to test

Integration tests need real resources. Common patterns:

- A test stage after the deploy stage, with a CodeBuild action that reads the stack's outputs (an API URL, a queue name) and calls them.
- An **invoke** action that runs an AWS Lambda function or a Step Functions state machine to run checks and report success or failure back to the pipeline.
- A dedicated test role with only the permissions the tests need.

## Running suites in parallel

**Batch builds** run several builds from one buildspec: a **build matrix** (the same tests across runtimes or settings) or a **build graph** (builds with dependencies). Splitting a slow test suite this way shortens the feedback loop.

## Try it

1. Add a `reports` section like the one above to a buildspec in a test project.
2. Run the build and open the **Reports** tab in the CodeBuild console.
3. Break one test on purpose and see it listed as failed with its message.
4. Clean up: delete the test project and its report groups if you created them only for this exercise.

## Exam tips

- "Show which tests failed and track coverage over time in CodeBuild": the buildspec **reports** section and **report groups**.
- "Fail the build when coverage drops below a threshold": a script that exits **non-zero**; reports alone don't fail a build.
- "Run tests on every pull request before merge": a **CodeBuild webhook with filter groups**, with a required status check.
- Integration tests belong **after deployment to a test environment**, not in the pull request build.

## Key terms

- **Report group**: a CodeBuild container for test or coverage reports across builds.
- **Quality gate**: an automated rule that fails a stage when a measure misses its target.
- **Exit code**: the number a command returns; zero means success.
- **Batch build**: several coordinated builds started from one buildspec.
