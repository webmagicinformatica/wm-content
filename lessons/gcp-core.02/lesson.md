# Ways to work with Google Cloud: the console, Cloud Shell, gcloud, client libraries and APIs

A colleague asks you to list every virtual machine in a project. You could click through the console, type one command, write a short script or call a web API. All four give the same answer, because underneath they all do the same thing. Knowing that makes Google Cloud much easier to learn.

## Everything is an API call

Every Google Cloud product is a set of **APIs** (application programming interfaces). When you click **Create** in the console, the console calls an API. When you run a `gcloud` command, Terraform plan or Python script, they call the same APIs.

Two things follow from this:

- **APIs are enabled per project.** Before you use a product in a project, its API must be enabled, for example `compute.googleapis.com` or `run.googleapis.com`. The console often offers to enable it for you; in the CLI you run `gcloud services enable`.
- **Permissions are the same everywhere.** IAM checks the API call, not the tool. If you can't do something in the console, you can't do it in `gcloud` either.

## The Google Cloud console

The **console** is the web interface. The parts you use most:

- the **project picker** at the top, which sets the project you are working in;
- the **navigation menu** and **search bar** to find products, with pins for the ones you use often;
- the **Activate Cloud Shell** button, which opens a terminal at the bottom of the page;
- the **Gemini Cloud Assist** panel, where you can ask questions about your resources in plain language.

Many create pages have an **Equivalent code** link that shows the `gcloud` command or REST request for what you've filled in. It is a good way to learn the CLI.

## Cloud Shell

**Cloud Shell** is a free terminal in the browser, backed by a small temporary virtual machine. It comes with the `gcloud` CLI, `kubectl`, Terraform, Docker, Git, Python and a code editor, and it is already signed in as you. Your home directory (5 GB) is kept between sessions; anything installed outside it is lost when the session ends. Cloud Shell has a weekly usage limit: check the documentation if you plan long sessions.

## The gcloud CLI

Commands follow one pattern: `gcloud <group> <resource> <verb>`, for example `gcloud compute instances list`. Some commands are in **release tracks** such as `gcloud beta` or `gcloud alpha` before they are generally available.

Useful habits:

- **Formats:** `--format=json`, `yaml`, `table(...)` or `value(...)` to get just the fields you need, for example in scripts.
- **Filters:** `--filter="status=RUNNING"` keeps only matching results.
- **Quiet mode:** `--quiet` skips prompts in scripts.
- **Help:** `gcloud compute instances create --help`, or `gcloud help` with a search term.

**Configurations** hold your defaults: account, project, region and zone. If you work with several projects, create a named configuration for each and switch between them:

```bash
gcloud config configurations create dev
gcloud config set project my-dev-project
gcloud config set compute/region us-central1
gcloud config configurations activate default
gcloud config configurations list
```

On your own computer you install the Google Cloud CLI and run `gcloud init` to sign in and create the first configuration; its settings are kept between sessions. Cloud Shell is different: it keeps gcloud settings only for the current session, so put commands such as `gcloud config set project` in `~/.bashrc`, or pass `--project`, `--region` and `--zone` explicitly.

## Other tools

- **`gcloud storage`** for Cloud Storage. The older `gsutil` tool is legacy; new scripts should use `gcloud storage`.
- **`bq`** for BigQuery and **`kubectl`** for Kubernetes clusters.
- **Client libraries** for your code, in languages such as Python, Java, Go and Node.js. They handle authentication and retries for you.
- **REST and gRPC** directly, for any language or tool. The APIs Explorer in the documentation lets you try calls in the browser.
- **AI-assisted tools** such as the Gemini CLI, and Google's MCP servers that let AI agents call Google Cloud APIs. They still call the same APIs with your permissions.

## Worked example: one task, four ways

List the VMs in a project.

**Console:** Compute Engine > VM instances.

**gcloud:**

```bash
gcloud compute instances list --format="table(name,zone.basename(),status)"
```

**REST**, with a short-lived token from your own login:

```bash
curl -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  "https://compute.googleapis.com/compute/v1/projects/my-project/aggregated/instances"
```

**Python client library** (`pip install google-cloud-compute`):

```python
from google.cloud import compute_v1

client = compute_v1.InstancesClient()
for zone, scoped in client.aggregated_list(project="my-project"):
    for vm in scoped.instances:
        print(zone, vm.name, vm.status)
```

All four call the Compute Engine API's list method and return the same VMs.

## Try it

1. In the console, open Compute Engine > VM instances, then click **Create instance** and find the **Equivalent code** link. Close the page without creating anything.
2. Open Cloud Shell and run `gcloud config list`.
3. Run `gcloud services list --enabled --format="value(config.name)"` to see the enabled APIs.
4. Note the active configuration with `gcloud config configurations list`, create one called `practice`, then activate the original one again.
5. Clean up: `gcloud config configurations delete practice`.

## Exam tips

- "Enable the API" is the usual first step when a command fails with a message that the API has not been used in the project or is disabled.
- Use named configurations to switch between projects or accounts; `gcloud config set project` changes only the active one.
- `--format` and `--filter` are the way to get one field from gcloud output in a script.
- Use `gcloud storage` rather than `gsutil` for Cloud Storage commands.

## Key terms

- **API**: the interface every tool uses to create and manage resources; enabled per project.
- **Google Cloud console**: the web interface.
- **Cloud Shell**: a free, signed-in browser terminal with tools installed.
- **gcloud CLI**: the main command-line tool for Google Cloud.
- **Configuration**: a named set of gcloud defaults (account, project, region, zone).
- **Client library**: a language package for calling Google Cloud APIs from code.
