# Lab: Test a module with terraform test

**Goal:** add a validation rule to the web module, then write `terraform test` files for it: fast plan-mode checks, an `expect_failures` check, an apply-mode test that creates and removes a real container, and a test that runs with a mock provider and no Docker at all. Finish with a check script you could run in a pipeline.

**Where and cost:** your `tf-lab` Codespace with Docker. No cloud account. About 30 minutes, within the free monthly Codespaces allowance.

## Before you start

- Continue in your `tf-lab` Codespace, with the web module from the module labs in `07-modules/modules/web` (version 1.1.0, with the `title` input).

## 1. Add a validation rule to the module

1. In `07-modules/modules/web/variables.tf`, replace the `external_port` variable with this version, which rejects ports below 1024:

   ```hcl
   variable "external_port" {
     description = "Port to publish on the host, or null to publish none."
     type        = number
     default     = null

     validation {
       condition     = var.external_port == null || (var.external_port >= 1024 && var.external_port <= 65535)
       error_message = "external_port must be null or between 1024 and 65535."
     }
   }
   ```

2. Initialise the module folder itself, so tests can run there:

   ```bash
   cd /workspaces/tf-lab/07-modules/modules/web
   terraform init
   ```

## 2. Write plan-mode tests

3. Tests live in `*.tftest.hcl` files in the module or in a `tests` folder. An apply-mode test needs a network to attach to, so add a tiny helper module that a test can run first:

   ```bash
   mkdir -p tests/setup
   cat > tests/setup/main.tf <<'EOF'
   terraform {
     required_providers {
       docker = {
         source = "kreuzwerker/docker"
       }
     }
   }

   resource "docker_network" "test" {
     name = "web-module-test"
   }

   output "network_name" {
     value = docker_network.test.name
   }
   EOF
   ```

4. Write the main test file:

   ```bash
   cat > tests/web.tftest.hcl <<'EOF'
   variables {
     name          = "web"
     environment   = "test"
     network_name  = "web-module-test"
     external_port = 8070
   }

   run "names_and_port" {
     command = plan

     assert {
       condition     = docker_container.this.name == "test-web"
       error_message = "The container name should be <environment>-<name>."
     }

     assert {
       condition     = one(docker_container.this.ports).external == 8070
       error_message = "The container should publish the external_port."
     }

     assert {
       condition     = output.url == "http://localhost:8070"
       error_message = "The url output should use the external port."
     }
   }

   run "no_port_when_null" {
     command = plan

     variables {
       external_port = null
     }

     assert {
       condition     = length(docker_container.this.ports) == 0
       error_message = "No port should be published when external_port is null."
     }

     assert {
       condition     = output.url == null
       error_message = "url should be null when no port is published."
     }
   }

   run "rejects_low_port" {
     command = plan

     variables {
       external_port = 80
     }

     expect_failures = [var.external_port]
   }

   run "setup_network" {
     module {
       source = "./tests/setup"
     }
   }

   run "serves_the_page" {
     variables {
       network_name = run.setup_network.network_name
       message      = "Tested by terraform test"
     }

     assert {
       condition     = docker_container.this.name == "test-web"
       error_message = "The applied container has the wrong name."
     }

     assert {
       condition     = can(regex("Tested by terraform test", one(docker_container.this.upload).content))
       error_message = "The page should contain the message."
     }
   }
   EOF
   ```

   Read it from the top:
   - The file-level `variables` block sets inputs for every `run` block; a `run` can override them.
   - `names_and_port`, `no_port_when_null` and `rejects_low_port` use `command = plan`: they create nothing, so they are fast and free.
   - `rejects_low_port` passes only if the validation on `var.external_port` fails: that is what `expect_failures` checks.
   - `setup_network` runs the helper module (apply is the default command), and `serves_the_page` applies the web module itself, using the helper's output `run.setup_network.network_name`.
   - When the file finishes, Terraform destroys everything its runs created.

5. Run the tests in this file:

   ```bash
   terraform init
   terraform test -filter=tests/web.tftest.hcl
   ```

   Run `terraform init` again first: the test file calls a new module (`tests/setup`), and init installs it (`- test.tests.web.setup_network in tests/setup`). Without it, the test fails with `Module not installed`.

   Each run prints `pass`: `names_and_port`, `no_port_when_null`, `rejects_low_port`, `setup_network`, `serves_the_page`. Then the file is torn down, and the summary reads `5 passed, 0 failed.`

6. Watch the apply-mode test create a real container. Run the tests again, and in a second terminal run `docker ps --format '{{.Names}}'` while they run: `test-web` appears, then disappears at tear-down. Afterwards `docker network ls | grep web-module-test` prints nothing.

7. See a failing test. In `tests/web.tftest.hcl`, change `"test-web"` in the first assert to `"wrong-name"` and run `terraform test` again: `names_and_port` reports `fail` with your error message, and the summary counts one failure. Change it back.

## 3. Test with a mock provider

8. A mock provider returns made-up values instead of calling Docker, so the test needs no daemon and no credentials:

   ```bash
   cat > tests/mocked.tftest.hcl <<'EOF'
   mock_provider "docker" {}

   variables {
     name         = "web"
     environment  = "mock"
     network_name = "any-network"
   }

   run "apply_with_mocks" {
     assert {
       condition     = docker_container.this.name == "mock-web"
       error_message = "The container name should be <environment>-<name>."
     }

     assert {
       condition     = output.url == null
       error_message = "url should be null without external_port."
     }
   }
   EOF
   ```

9. Prove it doesn't use Docker by pointing the Docker provider at a socket that doesn't exist:

   ```bash
   DOCKER_HOST=unix:///var/run/no-docker-here.sock terraform test -filter=tests/mocked.tftest.hcl
   ```

   `apply_with_mocks` passes: the mock provider never connected to Docker. (Run the same command with `-filter=tests/web.tftest.hcl`: the plan-mode runs still pass, but `setup_network` fails because the real provider can't reach Docker, and the run after it is skipped.)

## 4. One check script for pipelines

10. Put the checks a pipeline would run into one script:

    ```bash
    cat > check.sh <<'EOF'
    #!/usr/bin/env bash
    # Static checks, then tests. Stops at the first failure.
    set -euo pipefail
    terraform fmt -check -recursive
    terraform validate
    terraform test
    EOF
    chmod +x check.sh
    ./check.sh
    echo "exit code: $?"
    ```

    `fmt -check` prints nothing when every file is tidy, `validate` prints `Success! The configuration is valid.`, `terraform test` reports `6 passed, 0 failed.`, and the last line is `exit code: 0`. Any failure stops the script with a non-zero exit code, which is what fails a pipeline job.

11. Commit (the module's `.terraform` folder is ignored by `.gitignore`):

    ```bash
    cd /workspaces/tf-lab && git add 07-modules/modules/web && git commit -m "Lab 8b: module tests" && git push
    ```

## Check your work

- `terraform test` reports every run as `pass`, including `rejects_low_port` through `expect_failures`.
- The mock test passed with Docker unreachable.
- `./check.sh` ended with `exit code: 0`.

## Clean up

- `terraform test` destroys what it created; `docker ps` shows no `test-web` container.
- Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
