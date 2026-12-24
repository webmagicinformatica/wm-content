# The gcloud CLI in depth: configurations, properties, output formats and filters

You run `gcloud compute instances delete web-1` to clean up a test VM, and only afterwards notice the prompt said the production project. Nothing was wrong with the command. It simply ran against whatever project `gcloud` was pointed at. A few habits with configurations, properties, formats and filters prevent this and make you much faster at the command line.

## Two kinds of login

`gcloud` keeps two separate credentials, and mixing them up is a common source of confusion.

| Command | Who uses the credential | Typical use |
|---|---|---|
| `gcloud auth login` | The `gcloud` CLI itself | Running `gcloud` commands as you |
| `gcloud auth application-default login` | Code and tools that use Application Default Credentials (ADC) | Terraform, client libraries, local scripts |

`gcloud init` walks you through the first login and creates a starting configuration. In Cloud Shell you are already signed in for both.

## Named configurations

A **configuration** is a named set of properties: the account, the project, a default region and zone, and more. You can have many and switch between them.

```bash
gcloud config configurations create dev        # creates and activates it
gcloud config set project my-dev-project
gcloud config set compute/region us-central1
gcloud config configurations create prod
gcloud config set project my-prod-project
gcloud config configurations list
gcloud config configurations activate dev
```

To use another configuration for one command only, add `--configuration=prod`. The environment variable `CLOUDSDK_ACTIVE_CONFIG_NAME` does the same for a whole terminal session.

## Properties

Properties are the defaults inside a configuration. The ones you use most:

- `core/project` (or just `project`): the project every command targets unless you pass `--project`.
- `compute/region` and `compute/zone`: defaults for Compute Engine commands.
- Product-specific ones such as `run/region`.

`gcloud config set`, `gcloud config unset` and `gcloud config list` manage them. The order of precedence is: a flag on the command, then an environment variable such as `CLOUDSDK_CORE_PROJECT`, then the active configuration.

## Components and release tracks

The SDK installs extra tools as **components**, for example `kubectl` and the `gke-gcloud-auth-plugin` that `kubectl` needs for GKE. Install them with `gcloud components install kubectl` on a standard SDK install, or with your package manager when you installed the SDK that way. Cloud Shell already has them.

Commands come in release tracks: GA (`gcloud compute ...`), `gcloud beta ...` and `gcloud alpha ...`. Beta and alpha commands can change, so prefer GA in scripts.

Every command returns exit code 0 on success and a non-zero code on failure, so scripts can use `set -e` or `if`. To discover commands, use `gcloud help compute instances`, or `gcloud alpha interactive` for auto-completion with inline help.

## Shaping output with --format

Every list or describe command accepts `--format`:

- `table(name,zone,status)` for a readable table with the columns you choose.
- `value(name)` for bare values with no header, ideal in scripts.
- `json`, `yaml` and `csv(name,status)` for other tools.

```bash
gcloud compute instances list --format="table(name,zone.basename(),status)"
gcloud compute instances list --format="value(name)"
```

## Narrowing results with --filter

`--filter` keeps only matching resources. Expressions use `=`, `!=`, `:` (contains or matches a word), `~` (regular expression), `AND`, `OR` and `NOT`.

```bash
gcloud compute instances list \
  --filter="status=RUNNING AND zone:us-central1-a" \
  --sort-by=name --limit=5
```

`--sort-by` and `--limit` work with any list command. For many APIs the filter is sent to the server; otherwise `gcloud` applies it to the results.

## Worked example: a safe clean-up loop

You want to stop every running VM with the label `env=test` in your dev project.

```bash
gcloud config configurations activate dev
gcloud config list --format="value(core.project)"
for vm in $(gcloud compute instances list \
    --filter="labels.env=test AND status=RUNNING" \
    --format="value(name,zone.basename())" | tr '\t' ','); do
  gcloud compute instances stop "${vm%,*}" --zone="${vm#*,}" --quiet
done
```

The second line prints the active project before anything changes. `value()` gives plain text for the loop, and `--quiet` skips the confirmation prompt, which is right only in scripts you have checked.

## Try it

1. Run `gcloud config configurations list` and note which configuration is active.
2. Create a configuration called `lab-alt`, set its project and `compute/region`, then activate your original one again.
3. List zones in one region with `gcloud compute zones list --filter="region:us-central1" --format="value(name)"`.
4. Print your project ID with `gcloud config list --format="value(core.project)"`.
5. Clean up: activate another configuration and run `gcloud config configurations delete lab-alt`.

## Exam tips

- "Switch quickly between projects" or "separate dev and prod settings" points to named configurations (`gcloud config configurations create` and `activate`).
- `gcloud auth application-default login` is for code and tools using ADC; `gcloud auth login` is for the CLI itself.
- A flag beats an environment variable, which beats the active configuration's property.
- Know `--format="value(...)"` and `--filter` for questions that ask how to list only some resources or fields.

## Key terms

- **Configuration**: a named set of `gcloud` properties such as account, project, region and zone.
- **Property**: one default inside a configuration, for example `core/project`.
- **Application Default Credentials (ADC)**: the credential that client libraries and tools find automatically.
- **Component**: an optional tool installed with the SDK, such as `kubectl`.
- **--format / --filter**: flags that shape and narrow command output.
