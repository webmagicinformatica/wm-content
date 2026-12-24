# Testing configurations with terraform test

Every change to infrastructure code carries a risk: a refactor renames something it shouldn't, a new default publishes the wrong port, a module upgrade changes a resource quietly. Reviewing the plan catches some of that, but only if someone reads carefully every time. **Tests** let you write down what must stay true, and check it automatically on every change. Terraform has a built-in test framework, `terraform test`.

terraform test is a fire drill: you practise the change in a safe way before the real thing.

## The testing ladder

Testing infrastructure code works best as a ladder, from cheap and fast to slow and thorough:

1. **`terraform fmt -check` and `terraform validate`**: formatting and basic correctness, in seconds.
2. **Custom conditions** in the configuration: validation, preconditions, postconditions and checks, run with every plan.
3. **`terraform test`**: test files that plan or apply the configuration with chosen inputs and assert on the results.
4. **Policy checks**: rules about what is allowed, such as no public storage, run against plans.
5. **Integration tests** in real environments, for what only a real system can show.

Each rung catches different mistakes; the lower ones are cheap enough to run on every pull request.

## Test files

Test files end in `.tftest.hcl` and live in the root of the configuration or in a `tests/` folder. A file contains optional `variables`, and one or more `run` blocks that execute in order:

```hcl
variables {
  name = "demo-test-web"
}

run "plan_uses_name" {
  command = plan

  assert {
    condition     = docker_container.web.name == "demo-test-web"
    error_message = "The container name is wrong."
  }
}

run "rejects_low_port" {
  command = plan

  variables {
    external_port = 80
  }

  expect_failures = [var.external_port]
}
```

- `command = plan` or `command = apply` decides what the run does. Apply is the default, so set `command = plan` for fast checks.
- `variables` set inputs for the whole file or for one run.
- Each `assert` has a `condition` and an `error_message`, like custom conditions.
- `expect_failures` lists checkable objects, such as a variable with validation, that are **expected** to fail. The run passes only if they do. It can't point at a resource inside a child module; target variables, outputs or check blocks instead.

## Running tests

```text
$ terraform test
tests/web.tftest.hcl... in progress
  run "plan_uses_name"... pass
  run "rejects_low_port"... pass
  run "apply_publishes_port"... pass
tests/web.tftest.hcl... tearing down
tests/web.tftest.hcl... pass
```

A failing assertion shows the condition, the actual and expected values as a diff, and your message, and the summary counts passed and failed runs. The command exits with a non-zero code when any run fails, so a pipeline step stops there. Use `-filter=tests/web.tftest.hcl` to run one file while you work on it.

## Plan or apply

- **Plan-mode** runs are fast and free. They check what Terraform *would* do, but values known only after apply can't be asserted.
- **Apply-mode** runs create **real infrastructure**, assert against real values, and **destroy** everything at the end of the file ("tearing down"). They cost time and, in the cloud, money, and they need credentials.

## Mocks and overrides

To test without credentials or real resources, replace a provider with a mock:

```hcl
mock_provider "docker" {}

override_resource {
  target = docker_image.nginx
  values = {
    image_id = "sha256:0000"
  }
}
```

A mocked provider returns made-up values for computed attributes, so even `command = apply` creates nothing real. `override_resource` (and `override_data` and `override_module`) fixes specific values so assertions are predictable. Since Terraform 1.17, mocks also cover ephemeral resources.

A run can also use a different module with a `module { source = "./tests/setup" }` block, for example to create something the main configuration needs before testing it.

Run blocks in a file share state: a later run can assert on what an earlier apply run created, which lets you test a change in steps, such as creating with one input and then updating with another.

## In pipelines

Run `terraform fmt -check`, `terraform validate` and `terraform test` on every pull request. Plan-mode and mocked tests are fast enough for every change; keep apply-mode tests for a smaller set, or a scheduled job, in an isolated account.

## Worked example

A web module has three tests: a plan run checks the container name, a plan run with port 80 expects the validation to fail, and a mocked apply run checks that the container uses the image's ID. All three run in seconds on every pull request, with no credentials. One apply-mode test in a sandbox runs nightly and tears down after itself.

## Try it

You need Terraform and Docker.

1. Write a configuration with a `name` variable, an `external_port` variable with validation (8000 to 8999), an nginx image and a container.
2. Add `tests/web.tftest.hcl` with the two runs above. Run `terraform init` and `terraform test`.
3. Add an apply run that asserts on an output, and run the tests again. Watch "tearing down".
4. Break an assertion and read the failure diff. Then fix it.
5. Clean up: nothing to destroy; apply runs tear down after themselves.

## Common mistakes

- Writing only apply-mode tests, so tests are slow and need credentials.
- Asserting in plan mode on values known only after apply.
- Pointing `expect_failures` at a resource inside a child module.
- Forgetting that apply-mode tests create real, sometimes billable, resources.
- Skipping `fmt -check` and `validate` because tests exist.

## Key terms

- **Test file**: a `.tftest.hcl` file with variables and run blocks.
- **run block**: one plan or apply with assertions.
- **assert**: a condition that must be true for the run to pass.
- **expect_failures**: objects whose checks are expected to fail.
- **mock_provider**: a fake provider that returns made-up values.
