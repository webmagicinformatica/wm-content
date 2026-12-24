# Debugging Terraform with TF_LOG

When a run fails, the first and best clue is almost always the error message itself. When that isn't enough, for example with a provider error you don't understand, an authentication problem, a crash or a run that is mysteriously slow, Terraform can write a detailed log of everything it does. That log is controlled by the `TF_LOG` environment variable.

TF_LOG is the aircraft's black box: you only read it when something went wrong, and it records everything.

## Read the error first

Terraform's diagnostics are designed to be read. A typical error names the problem, the file and line, shows the code, and explains what went wrong:

```text
Error: Reference to undeclared resource

  on outputs.tf line 2, in output "c":
   2:   value = docker_container.app.name

A managed resource "docker_container" "app" has not been declared in the root
module.
```

Most problems are solved right here: a typo, a missing variable, a wrong type. Read the whole message, including the lines under the code, before reaching for logs. Warnings deserve the same attention: a deprecation or an ignored value in a warning is often the real cause of an error that appears later. When there are several errors, fix the first one and run again, because later errors are often consequences of the first.

## Turning on logs

Set `TF_LOG` to a level before running a command:

```text
export TF_LOG=DEBUG
terraform plan
```

The levels, from most to least detailed, are **TRACE**, **DEBUG**, **INFO**, **WARN** and **ERROR**. `TRACE` records everything and is very long; `DEBUG` is usually enough. `TF_LOG=JSON` writes TRACE-level logs as one JSON object per line, which suits log tools. An unknown value isn't rejected: Terraform warns that it is invalid and falls back to TRACE.

Logs go to **standard error**, mixed with normal output. To write them to a file instead, set `TF_LOG_PATH`:

```text
export TF_LOG=DEBUG
export TF_LOG_PATH=terraform.log
terraform plan
grep -i error terraform.log
```

Each line starts with a timestamp and a level:

```text
2026-12-24T04:08:46.346Z [INFO]  Terraform version: 1.17.3
2026-12-24T04:08:46.830Z [DEBUG] provider: starting plugin: path=.terraform/providers/...
```

## Core and provider logs

Terraform itself, the **core**, and each **provider** are separate programs. Two more variables set their levels independently:

- `TF_LOG_CORE` sets the level for Terraform core: configuration loading, the graph walk, state handling.
- `TF_LOG_PROVIDER` sets the level for the logs that providers write themselves, which often include the API requests and responses they make.

For an API error from a provider, `TF_LOG_PROVIDER=DEBUG` with core logs quieter keeps the file focused on what the provider sent and received.

## What logs show

- which Terraform and provider versions ran, and where plugins were loaded from;
- how the configuration was loaded and the graph walked;
- provider **API requests and responses**, often including the exact error the remote service returned;
- timings, which help find a slow resource or a slow API.

## Logs can contain secrets

Because logs include requests and responses, they can contain **tokens, passwords and other secrets**. Don't paste them into public issues, chat channels or tickets without reading them first and removing anything sensitive. Store log files like you would store state.

## When to use them

- a provider error whose message is too short to act on;
- authentication or permission problems, to see which identity and endpoint were used;
- crashes, where the log is what the provider's maintainers will ask for;
- slow runs, to see where the time goes;
- filing a bug report, with a minimal configuration that reproduces the problem.

When you open an issue with a provider's maintainers, include the Terraform and provider versions from the top of the log, the smallest configuration that reproduces the problem, and the relevant part of the log with secrets removed. That is usually what they ask for first.

## Turn it off afterwards

A variable exported in your shell stays set for every later command, slowing runs and filling files. When you're done:

```text
unset TF_LOG TF_LOG_PATH
```

For a single command, set it inline instead: `TF_LOG=DEBUG terraform plan`.

## Worked example

A plan fails with a short provider error about a permission. The engineer runs `TF_LOG_PROVIDER=DEBUG TF_LOG_PATH=terraform.log terraform plan`, searches the file for the failing request, and sees the API returned a permission error for a specific action and identity. With that detail, the access policy is fixed in minutes. The log file is deleted afterwards because it contained a token.

## Try it

You need Terraform.

1. In any configuration, run `TF_LOG=DEBUG TF_LOG_PATH=terraform.log terraform plan`.
2. Count the lines with `wc -l terraform.log` and find the `Terraform version` line.
3. Search for provider start-up with `grep -i plugin terraform.log`.
4. Run `TF_LOG=JSON terraform validate` and look at the format.
5. Clean up: delete `terraform.log` and run `unset TF_LOG TF_LOG_PATH` if you exported them.

## Common mistakes

- Turning on TRACE before reading the error message.
- Pasting logs publicly without removing tokens and passwords.
- Leaving `TF_LOG` exported, so every later run is slow and noisy.
- Expecting logs in the normal output when `TF_LOG_PATH` sends them to a file.
- Mixing up `TF_LOG_PATH`, the file, with `TF_LOG`, the level.

## Key terms

- **TF_LOG**: turns on logging at a level: TRACE, DEBUG, INFO, WARN, ERROR or JSON.
- **TF_LOG_PATH**: writes the log to a file.
- **TF_LOG_CORE / TF_LOG_PROVIDER**: separate levels for core and providers.
- **Standard error**: where logs go by default.
- **Diagnostics**: Terraform's error and warning messages, with file and line.
