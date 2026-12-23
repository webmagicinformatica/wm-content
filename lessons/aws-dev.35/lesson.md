# Testing serverless applications: test events, mocks, integration tests and test environments

A pull request passes every unit test, then breaks in production because the function's role can't write to the queue. Another team's tests call a partner's payment API and fail whenever the partner's sandbox is down. Good tests for cloud applications run at **several levels**, each checking what the others can't.

## The test pyramid for cloud apps

1. **Unit tests** (many, fast): test your logic with AWS calls mocked. They run in seconds on every commit.
2. **Integration tests** (fewer): run against **real AWS services** in a test account, catching IAM permissions, event shapes, timeouts and service limits that mocks hide.
3. **End-to-end tests** (a few): drive the whole system through its API or UI.

## Test events

Each event source sends a different JSON shape, so test with realistic events:

- `sam local generate-event apigateway aws-proxy` (or `sqs receive-message`, `s3 put`, `dynamodb update` events) prints a sample;
- the Lambda console stores **test events**, and **shareable test events** let the whole team use the same ones;
- keep event files in the repository (`events/post-order.json`) and reuse them in unit tests and `sam local invoke`.

## Unit tests with mocked AWS calls

Keep the handler thin: parse the event, call a function with your business logic, return a response. Test the logic directly, and mock AWS at the edges:

```python
from unittest.mock import patch
import app

def test_create_order_returns_201():
    with patch.object(app, "table") as table:
        resp = app.handler({"body": '{"id": "o-1", "total": 25}'}, None)
    assert resp["statusCode"] == 201
    table.put_item.assert_called_once()
```

Other options: **botocore Stubber** checks the exact request and fakes responses; **moto** simulates many AWS services in memory; **dependency injection** passes clients into your code so tests can swap them.

## Mock APIs for external dependencies

When your code calls another team's or a partner's API, don't let tests depend on it. An **API Gateway mock integration** returns a fixed response without a backend, and you can give the stub its own stage. Point the test environment at the stub, and keep a few contract tests against the real API.

## Test environments

Integration tests need an isolated place to run:

- **ephemeral stacks** per branch or pull request, deployed with SAM (`sam deploy --stack-name app-pr-123`) or CDK, and deleted when the pull request closes;
- **Lambda aliases** and **API Gateway stages** for dev, test and prod;
- **container image tags** per environment for Amazon ECS;
- **AWS Amplify** branch deployments, which give each branch its own URL.

AWS Copilot CLI reached end of support on 12 June 2026. For simple container services, AWS suggests **Amazon ECS Express Mode** instead.

## Tests in the pipeline

AWS CodeBuild runs tests in the `build` phase and publishes **test reports** (JUnit XML and others) and code coverage. A failing command ends the build, so a failing test stops the pipeline before deployment.

## Worked example

A team adds three things. Unit tests use saved event files and mock DynamoDB, running in 10 seconds. Each pull request deploys its own SAM stack, runs integration tests that post a real order and read it back from the table, then deletes the stack. The partner payment API is replaced in that stack with an API Gateway mock integration. The bug with the queue permission now fails in the pull request, not in production.

## Try it

1. Run `sam local generate-event sqs receive-message > event.json` in CloudShell and read the shape.
2. Write a small Python handler that reads each record's body, and a pytest test that loads `event.json` and calls it.
3. Run `python3 -m pip install --user --quiet pytest`, then `python3 -m pytest`. Nothing is deployed, so there is nothing to clean up beyond the local files.

## Exam tips

- Tests that shouldn't call a real external API: an **API Gateway mock integration** (or stubs).
- Realistic sample events: `sam local generate-event` or **shareable test events**.
- Permission and integration problems are found by **integration tests against real services**, not by mocks.
- Isolated environments per branch: separate stacks, **aliases**, **stages** or Amplify branches.

## Key terms

- **Unit test**: tests code in isolation with dependencies mocked.
- **Integration test**: tests code with real services.
- **Mock integration**: an API Gateway integration that returns a response without a backend.
- **Ephemeral environment**: a short-lived stack for one branch or pull request.
