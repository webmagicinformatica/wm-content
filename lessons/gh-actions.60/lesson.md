# Autoscaling self-hosted runners: ephemeral runners and Actions Runner Controller

Monday morning, forty pull requests arrive and your five self-hosted runners have a queue an hour long. At night the same five machines sit idle. Worse, one of them still has files, Docker images and a cached credential from yesterday's jobs. Two ideas fix both problems: **ephemeral runners**, which run one job and go away, and **autoscaling**, which creates them when work arrives. On Kubernetes, the standard tool is **Actions Runner Controller (ARC)**.

## Why ephemeral runners

A normal self-hosted runner is persistent: it runs job after job on the same machine. Anything a job leaves behind (files, processes, tools, environment changes) is there for the next job, possibly from a different repository. A malicious or careless workflow can plant something that a later job picks up.

An **ephemeral** runner accepts exactly one job, then deregisters. You throw away the machine or container and start a fresh one for the next job. That gives you:

- a clean, known state for every job
- less damage from a compromised workflow, because nothing survives
- easy scaling, because every runner is identical and disposable

## Two ways to register an ephemeral runner

**The `--ephemeral` flag.** Configure the runner as usual and add the flag:

```bash
./config.sh --url https://github.com/my-org --token <REGISTRATION_TOKEN> --ephemeral --labels linux,build
./run.sh
```

After one job, the runner removes itself from GitHub.

**Just-in-time (JIT) registration.** Your automation calls the REST API to create a one-time runner configuration, then starts the runner with it:

```bash
gh api -X POST orgs/my-org/actions/runners/generate-jitconfig \
  -f name=jit-runner-01 -F runner_group_id=1 -f 'labels[]=linux' \
  --jq .encoded_jit_config > jitconfig.txt
./run.sh --jitconfig "$(cat jitconfig.txt)"
```

A JIT runner is always ephemeral and needs no separate `config.sh` step. It is the building block that autoscalers use.

## Actions Runner Controller

**ARC** is a Kubernetes operator, maintained by GitHub, that runs self-hosted runners as pods and scales them with demand. The supported mode is **runner scale sets**.

How it works:

1. You install two Helm charts: `gha-runner-scale-set-controller` (the controller) and `gha-runner-scale-set` (one per scale set).
2. For each scale set, a **listener** pod opens an outbound HTTPS long-poll connection to GitHub and waits for jobs. No inbound connection or public webhook endpoint is needed.
3. When a job for that scale set is queued, the listener asks Kubernetes for more runners.
4. The controller creates **ephemeral runner pods**. Each pod registers with a JIT configuration, runs one job and is deleted.
5. When the queue is empty, the scale set shrinks back to its minimum.

Workflows target a scale set by its installation name: `runs-on: arc-runner-set`.

## Key options

| Setting (Helm values) | What it does |
|---|---|
| `githubConfigUrl` | The organization, repository or enterprise the runners register to |
| `githubConfigSecret` | A Kubernetes secret with GitHub App credentials (recommended) or a token |
| `minRunners` | Idle runners kept warm; `0` scales from zero |
| `maxRunners` | The upper limit, which also caps cost and cluster load |
| `containerMode` | How jobs run containers: Docker-in-Docker (`dind`) or Kubernetes mode, which starts job containers as separate pods |
| `runnerGroup` | The runner group the scale set joins, which controls which repositories can use it |

**Scaling from zero** saves money but adds start-up time to the first job. A small `minRunners` keeps a few warm runners for fast pickup.

## Webhooks versus polling

Older autoscalers, including the earlier community version of ARC, scaled on **webhooks** (GitHub sent a `workflow_job` event to an endpoint you exposed) or by polling the API for queued jobs. The scale set **listener** replaces both with one outbound long-poll connection per scale set, which is simpler to secure and does not spend your API rate limit on polling. Check the current documentation for which modes GitHub supports.

## Keeping it healthy

- **Patch images.** Build your runner image from the official runner image, add only the tools you need, and rebuild it regularly.
- **Keep the runner version current.** GitHub stops sending jobs to runners that are too far behind the latest release (check the current documentation for the window). Ephemeral runners do not update themselves in place, so upgrade the image and the ARC charts on a schedule.
- **Limit the blast radius.** Use separate scale sets and runner groups for trusted and less trusted repositories, and never let public repository fork pull requests reach self-hosted runners.

## Try it

You need a Kubernetes cluster you can discard (for example a local `kind` or `minikube` cluster), Helm, and an organization you own.

1. Install the controller: `helm install arc --namespace arc-systems --create-namespace oci://ghcr.io/actions/actions-runner-controller-charts/gha-runner-scale-set-controller`
2. Create a GitHub App or a token for runner registration and store it as a Kubernetes secret in a namespace `arc-runners`.
3. Install a scale set named `arc-runner-set` from the `gha-runner-scale-set` chart, with `githubConfigUrl` set to your organization, `githubConfigSecret` set to that secret's name and `maxRunners` set to `2`.
4. Run a workflow with `runs-on: arc-runner-set` and watch `kubectl get pods -n arc-runners` as a pod appears and disappears.
5. Clean up: `helm uninstall` both releases, delete the secret and the cluster, and revoke the token or delete the app.

## Exam tips

- Ephemeral runners run one job each; use `--ephemeral` or JIT configuration.
- ARC runs self-hosted runners on Kubernetes; runner scale sets are the supported mode, installed with Helm.
- The scale set listener uses an outbound long-poll connection, so no inbound webhook endpoint is needed.
- `minRunners` and `maxRunners` set the scaling range; `0` means scale from zero.
- Ephemeral or not, keep runner images and versions current.

## Key terms

- **Ephemeral runner**: a self-hosted runner that takes one job and then deregisters.
- **JIT configuration**: a one-time runner configuration created through the REST API.
- **Actions Runner Controller (ARC)**: a Kubernetes operator that runs and autoscales self-hosted runners.
- **Runner scale set**: a group of identical ARC runners that scale together and share a name.
- **Listener**: the ARC pod that waits for jobs and tells Kubernetes how many runners to run.
