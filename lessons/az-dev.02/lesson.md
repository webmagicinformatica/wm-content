# ACR Tasks: quick builds, quick runs, automatic triggers and multi-step tasks

A security notice says the Python base image behind your services has a patched OS library. You have a dozen images built on it, and nobody wants to rebuild them by hand on a laptop. **ACR Tasks**, the build service inside Azure Container Registry, can build images in Azure, run commands in containers, and rebuild images by itself when the code or the base image changes.

## Quick tasks and quick runs

A **quick task** is a one-off build. `az acr build` uploads the folder you name as the build context, builds the Dockerfile on Azure compute and pushes the result to the registry, streaming the log to your terminal. No Docker is needed on your machine, so it works in Cloud Shell and on small pipeline agents.

| Option | What it does |
|---|---|
| `--image` / `-t` | Name and tag; repeat it for several tags |
| `--file` / `-f` | A Dockerfile with another name or path |
| `--platform` | Target platform, for example `linux/arm64` |
| `--build-arg` | A build argument for the Dockerfile |
| `--no-push` | Build only, as a check |

A **quick run** does the same for commands: `az acr run --cmd` starts a container from an image and runs a command. `$Registry` stands for your registry's login server, and `/dev/null` means "no build context":

```bash
az acr run --registry myregistry --cmd '$Registry/web:v1 python --version' /dev/null
```

## Tasks and their triggers

For automation, create a named task with `az acr task create`. A task can be started in three ways:

| Trigger | Fires when | Notes |
|---|---|---|
| **Source code** | A commit (and, optionally, a pull request) reaches a GitHub or Azure Repos repository | Needs a personal access token so the task can create the webhook |
| **Base image update** | The image in your `FROM` line changes | On by default; tracks bases in the same registry, another registry, or public registries |
| **Timer** | A cron schedule (UTC) is reached | Add with `--schedule` or `az acr task timer add` |

```bash
az acr task create --registry myregistry --name build-web \
  --image "web:{{.Run.ID}}" \
  --context https://github.com/my-org/web.git#main \
  --file Dockerfile --git-access-token $GIT_PAT

az acr task timer add --registry myregistry --name build-web \
  --timer-name nightly --schedule "0 2 * * *"

az acr task run --registry myregistry --name build-web
```

Two details matter for base image triggers:

- **Run the task once.** ACR Tasks learns an image's base image dependencies when the task runs, so trigger it manually after creating it.
- **Import public bases into your own registry.** Build `FROM` a copy in your registry (`az acr import`). You decide when an update arrives, you avoid public rate limits, and updating the copy rebuilds every image that depends on it.

`{{.Run.ID}}` gives every run a unique tag such as `web:ca12`, so builds never overwrite each other.

## Multi-step tasks

When a build needs more than one step, describe it in a YAML task file. Steps run in order, and a failing step stops the task.

```yaml
version: v1.1.0
steps:
  - build: -t $Registry/web:$ID -f Dockerfile .
  - cmd: $Registry/web:$ID python -m pytest
  - push:
    - $Registry/web:$ID
```

- `build` runs a `docker build` with the arguments you give.
- `cmd` runs a container; here it runs the tests that ship inside the image.
- `push` sends the image to the registry, only after the tests pass.
- `$ID` is the run ID and `$Registry` the login server.

Run the file once with `az acr run --registry myregistry -f acr-task.yaml .`, or pass it to `az acr task create --file acr-task.yaml` so that a trigger runs all the steps.

## Identity, logs and limits

- **Task identity:** give a task a system-assigned or user-assigned managed identity (`--assign-identity`) to pull from another registry or read a secret from Azure Key Vault during the build. Grant it the matching roles, such as AcrPull on the other registry.
- **Logs:** `az acr task logs --registry myregistry` shows a run's log, and `az acr task list-runs --registry myregistry -o table` shows the history with status and trigger.
- **Network-restricted registries:** when public access is blocked, tasks may need a dedicated agent pool. Check the current documentation for availability and limits.
- **Subscriptions:** ACR Tasks may be unavailable on some free and trial subscriptions.

## Try it

You need an Azure subscription and Cloud Shell (Bash). A Basic registry is billed per day; check the current pricing page.

1. Create a resource group and a Basic registry (the name must be globally unique, letters and digits only):
   ```bash
   ACR=acrtasksdemo12345
   az group create --name rg-acr-tasks --location eastus
   az acr create --resource-group rg-acr-tasks --name $ACR --sku Basic
   ```
2. Import a base image into the registry: `az acr import --name $ACR --source docker.io/library/python:3.12-slim --image base/python:3.12-slim` (if you hit Docker Hub limits, add `--username` and `--password <access token>`).
3. Make a folder with a Dockerfile that builds from your copy:
   ```bash
   mkdir hello && cd hello
   cat > Dockerfile <<EOF
   FROM $ACR.azurecr.io/base/python:3.12-slim
   CMD ["python", "-c", "print('hello from ACR Tasks')"]
   EOF
   ```
4. Build it in Azure with two tags: `az acr build --registry $ACR -t hello:v1 -t "hello:{{.Run.ID}}" .` and watch the streamed log.
5. Run it: `az acr run --registry $ACR --cmd '$Registry/hello:v1' /dev/null`. The log shows the greeting.
6. Clean up: `az group delete --name rg-acr-tasks --yes`.

## Exam tips

- "Build an image without Docker installed" points to `az acr build`; "run a command in a container in the registry" points to `az acr run --cmd`.
- "Rebuild when the OS or runtime base is patched" is a **base image update trigger**, not a commit trigger.
- A scheduled rebuild or clean-up is a **timer trigger** with a cron expression.
- In the exam, a YAML file with `build`, `cmd` and `push` steps is a **multi-step task**; `{{.Run.ID}}` or `$ID` gives each run a unique tag.
- A task that must reach another registry or Key Vault needs its own **managed identity** and roles.

## Key terms

- **Quick task**: a one-off cloud build started with `az acr build`.
- **Base image update trigger**: a task trigger that fires when the image in `FROM` changes.
- **Multi-step task**: a YAML file of build, cmd and push steps run by ACR Tasks.
- **Run ID**: the unique identifier of a task run, used as a tag.
