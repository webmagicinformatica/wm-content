# Quality and release gates with GitHub Copilot and MCP servers

A change passes its tests, merges, and is deployed on a Friday evening while an alert for the database is already firing. Nothing was broken in the code. What was missing was a rule that said "not now". Gates are those rules: checks that a change must pass before it moves to the next step. Some protect the main branch, others protect production.

## Quality gates: before merge

A quality gate decides whether code is good enough to merge. Typical gates:

- **Tests pass**: unit and integration tests run on the pull request.
- **Coverage threshold**: the test run fails if coverage drops below a level you set, for example with Jest's `coverageThreshold` setting.
- **No new high-severity alerts**: code scanning and dependency scanning find no new high or critical issues.
- **Linting and licence checks**: code style rules and allowed open-source licences.

## Release gates: before deployment

A release gate decides whether a build may go to an environment now. Typical gates:

- **Approvals** from named people or groups.
- **Deployment windows**, such as business hours only.
- **Azure Monitor alert checks**: no active alerts for the service.
- **Change records** in your change-management system, through a REST API or a ticketing integration.
- **Governance policies**, such as requiring that the pipeline extends an approved template.

## Where gates live

| Gate | Azure DevOps | GitHub |
|---|---|---|
| Before merge | Branch policies: build validation, required reviewers, status checks | Rulesets or branch protection: required status checks, required reviews, code scanning results |
| Before release | Environment checks and approvals: Approvals, Business Hours, Query Azure Monitor alerts, Invoke REST API, Required template | Environment protection rules: required reviewers, wait timer, deployment branches, custom deployment protection rules |

A YAML pipeline in Azure Pipelines picks up an environment's checks when a deployment job targets that environment. In GitHub Actions, a job picks up the protection rules when it sets `environment:`.

## Worked example

```yaml
name: ci-cd
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm test -- --coverage

  deploy:
    needs: test
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4
      - run: ./deploy.sh
```

The `test` job is the quality gate: if a test fails, or Jest's coverage threshold in `package.json` is not met, the job fails. On pull requests, a ruleset makes that same check required before merge. The `deploy` job runs only for pushes to `main`, and only after `test` succeeds, and because it targets the `production` environment it waits for that environment's required reviewers and any other protection rules.

## AI assistance around the gates

AI helps you build and explain gates. It doesn't replace them.

- **GitHub Copilot writes gate scripts and tests**: for example a script that checks licence files, or the missing tests that bring coverage back above the threshold.
- **Copilot code review** reviews pull requests and leaves comments. A ruleset can request it automatically. Its reviews are comments; they don't count as an approval toward required reviews.
- **MCP servers**: the GitHub MCP server and the Azure DevOps MCP server let an agent in your editor read pipeline runs, test results, code scanning alerts and work items, then summarise why a gate failed or draft release notes and a change record. Give the agent read-only access where you can, and treat what it reads as untrusted input.

## Gates stay deterministic

The pass or fail rule must be something you control and can repeat: a test result, a coverage number, an alert count, a named approver. An AI summary can tell a reviewer "two tests failed because the date format changed", and that helps a person decide quickly. But never let a model's opinion be the gate itself. Its answer can change from run to run, and text in the code or logs it reads could try to steer it.

## Try it

1. In a test repository, add a coverage threshold to your test configuration and a workflow like the one above.
2. Create an environment named `production` in **Settings > Environments** and add yourself as a required reviewer.
3. Push to main and watch the deploy job wait for your approval.
4. Lower the coverage on purpose and confirm the test job fails.
5. Clean up: delete the `production` environment and the test workflow.

## Exam tips

- Quality gates protect merge (branch policies, rulesets); release gates protect deployment (environment checks and protection rules).
- Azure Pipelines environment checks include approvals, business hours, Azure Monitor alerts, REST API calls and required templates.
- GitHub environments offer required reviewers, wait timers, deployment branches and custom protection rules.
- Copilot code review comments; it doesn't approve. MCP servers let an agent read results and document them.
- Keep the pass or fail rule deterministic; AI informs the person.

## Key terms

- **Quality gate**: a check that code must pass before merge.
- **Release gate**: a check that must pass before a deployment proceeds.
- **Environment check**: an approval or automated check on an Azure Pipelines environment.
- **Environment protection rule**: a rule on a GitHub environment that a job must satisfy.
- **MCP server**: a service that gives an AI agent tools and data through the Model Context Protocol.
