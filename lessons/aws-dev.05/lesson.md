# Configuring Lambda: memory, timeout, environment variables, layers and extensions

Two copies of the same AWS Lambda function run the same code, yet one is twice as fast and the other keeps timing out behind an API. The difference is configuration. A handful of settings decide how much power your code gets, how long it may run, where it reads its settings from and what shared code sits beside it.

## Memory, and the CPU that comes with it

You set **memory** from **128 MB to 10,240 MB**, in 1 MB steps. Lambda gives CPU **in proportion to memory**: at 1,769 MB a function gets the equivalent of one full vCPU, and at the top of the range it gets up to six. So a CPU-bound function that feels slow often needs more memory, even if it uses little RAM.

You pay per GB-second (memory times duration), so more memory costs more per millisecond but can finish sooner. The `REPORT` line in the logs shows `Max Memory Used`; compare it with the configured size.

## Timeout

The **timeout** is how long one invocation may run, from 1 second up to **15 minutes** (the default is 3 seconds). When it runs out, Lambda stops the invocation with a `Task timed out` error.

Set it close to what the work needs. A function behind Amazon API Gateway should have a **short** timeout: the client stops waiting after the API's integration timeout (29 seconds by default for a REST API), so a 10-minute Lambda timeout only wastes money on calls nobody is waiting for.

## Ephemeral storage

`/tmp` is 512 MB by default and can be set up to 10,240 MB. It is per execution environment and is lost when the environment goes away.

## Environment variables

**Environment variables** are key-value pairs that your code reads at run time, such as a table name or a log level, so the same code runs in dev and prod with different settings.

- Lambda **encrypts them at rest with AWS KMS**, using an AWS managed key by default or a **customer managed key** you choose.
- Anyone who can read the function's configuration can see their values, and the total size is limited to 4 KB.
- So keep **secrets** (passwords, API keys) in **AWS Secrets Manager** or **Parameter Store SecureString**, and store only the secret's name in an environment variable.

```python
import os
TABLE = os.environ["TABLE_NAME"]     # read once, at init
```

## Layers

A **layer** is a .zip archive of libraries, a custom runtime or other shared files that several functions can use.

- A function can use **up to five layers**.
- Each layer version is **immutable** and has its own version number.
- Lambda extracts layers into **/opt**. For Python, put packages under `python/` in the .zip so they land in `/opt/python`, which is on the import path.
- The function plus all its layers must fit in **250 MB unzipped**.

Layers keep deployment packages small and let a team share one tested copy of a dependency. A layer change only takes effect when you point the function at the new layer version.

## Extensions

An **extension** is a companion process that runs inside the execution environment next to your code. It starts during init, can receive lifecycle events, and is usually delivered as a layer. Monitoring, security and observability tools use them to collect telemetry without changing your code.

A useful one is the **AWS Parameters and Secrets Lambda Extension**: your code calls a local HTTP endpoint, and the extension fetches values from Parameter Store and Secrets Manager and **caches** them, cutting latency and API calls.

## Versions and aliases

`$LATEST` is the editable copy of your function. **Publishing a version** takes an **immutable snapshot** of the code **and** most of the configuration (memory, timeout, environment variables, layers). An **alias** such as `prod` is a named pointer to one version, with its own ARN, and it can split traffic between two versions.

So a configuration change is a change of version, just like a code change: publish a new version, then move the alias.

## Architectures

Choose `x86_64` or `arm64` (AWS Graviton processors). arm64 usually costs less per GB-second and often performs as well or better. Check that every native dependency and layer has an arm64 build first.

## Worked example

```python
import boto3
lam = boto3.client("lambda")

lam.update_function_configuration(
    FunctionName="orders-api",
    MemorySize=512,
    Timeout=10,
    EphemeralStorage={"Size": 1024},
    Environment={"Variables": {"TABLE_NAME": "orders", "LOG_LEVEL": "INFO"}},
)
lam.get_waiter("function_updated_v2").wait(FunctionName="orders-api")
version = lam.publish_version(FunctionName="orders-api")["Version"]
lam.update_alias(FunctionName="orders-api", Name="prod", FunctionVersion=version)
```

This sets 512 MB, a 10-second timeout, 1,024 MB of `/tmp` and two variables, waits for the update to finish, publishes a version and points the existing `prod` alias at it.

## Try it

1. Create a Python function `dev-config` with 128 MB and an environment variable `STAGE=dev`; make the handler return `os.environ["STAGE"]`.
2. Test it and note the duration and `Max Memory Used` in the log report.
3. Raise memory to 1,024 MB, test again and compare the duration.
4. Choose **Actions > Publish new version**, then change `STAGE` and see that version 1 still returns `dev`.
5. Clean up: delete the function and its log group.

## Exam tips

- CPU scales with memory; raising memory is how you get more CPU for a Lambda function.
- Environment variables are encrypted at rest with KMS, but secrets still belong in Secrets Manager or Parameter Store.
- Up to five layers per function, extracted under `/opt`, within the 250 MB unzipped limit.
- A published version freezes code and configuration; aliases point to versions.
- Keep timeouts of API-backed functions short.

## Key terms

- **Layer**: a versioned .zip of shared code or data mounted under `/opt`.
- **Extension**: a companion process in the execution environment.
- **Version**: an immutable snapshot of a function's code and configuration.
- **Alias**: a named pointer to a version.
