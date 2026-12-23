# Reliable workflows: retries, timeouts, exit handlers and synchronization

A nightly job calls an API that sometimes times out. One night it fails at three in the morning, the whole workflow stops, and nobody hears about it until the morning report is missing. Real pipelines need to try again, give up in time, tell someone what happened, and not trip over each other. Argo Workflows has a field for each of these.

## Retries with retryStrategy

Add `retryStrategy` to a template and Argo runs a failed step again:

```yaml
- name: call-api
  retryStrategy:
    limit: "3"
    retryPolicy: OnFailure
    backoff:
      duration: "10s"
      factor: "2"
      maxDuration: "5m"
  container:
    image: curlimages/curl
    args: ["-fsS", "https://example.com"]
```

- **`limit`**: the number of retries, not counting the first try. `limit: 3` means up to four attempts.
- **`retryPolicy`**: which kinds of failure to retry:

| Policy | Retries when |
|---|---|
| `OnFailure` | The main container fails (for example a non-zero exit code). The default. |
| `OnError` | Argo itself hits an error, or the init or wait container fails |
| `OnTransientError` | The error looks temporary, such as a network or API server hiccup |
| `Always` | Any failure or error |

- **`backoff`**: the wait between attempts. `duration` is the first wait, `factor` multiplies it each time (10 s, 20 s, 40 s), and `maxDuration` caps the whole retry window.
- **`expression`**: a condition such as `asInt(lastRetry.exitCode) > 1` that must also be true to retry. When you give an expression and no policy, the expression alone decides.

In the UI, a retried step shows as a parent node with one child per attempt.

## Timeouts with activeDeadlineSeconds

`activeDeadlineSeconds` stops work that runs too long:

- On the **workflow spec**, it limits the whole run. When the time is up, running steps are stopped and the workflow fails.
- On a **template**, it limits that step's pod.

A timeout and a retry work well together: a hung attempt is stopped, and the retry starts a fresh one.

## Exit handlers with onExit

An **exit handler** is a template that always runs at the end of the workflow, whether it succeeded, failed or errored. Name it in `spec.onExit`:

```yaml
spec:
  entrypoint: main
  onExit: exit-handler
  templates:
  - name: exit-handler
    container:
      image: busybox
      command: [sh, -c]
      args: ["echo workflow {{workflow.name}} finished: {{workflow.status}}"]
```

`{{workflow.status}}` is `Succeeded`, `Failed` or `Error`, and `{{workflow.failures}}` lists the failed nodes as JSON. Typical uses are sending a chat or e-mail message, posting a build result to a Git provider, and cleaning up resources the run created. The exit handler can itself be a `steps` template that runs different steps with `when` conditions on the status.

## Lifecycle hooks

**Lifecycle hooks** generalise the exit handler. The `hooks` field on the workflow or on a step or task maps a hook name to a template. A hook named `exit` runs when the workflow (or that step) ends. Any other hook has an `expression`, such as `workflow.status == "Running"`, and runs once when the expression becomes true, in parallel with the work.

## Synchronization: semaphores and mutexes

Some work must not run too many times at once: a deployment to one environment, or calls to an API with a rate limit. **Synchronization** puts a lock on a workflow or a template.

- A **mutex** allows one holder at a time.
- A **semaphore** allows a configured number of holders, read from a ConfigMap key.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-config
data:
  template: "2"
---
# inside a Workflow's templates
- name: deploy
  synchronization:
    semaphores:
    - configMapKeyRef:
        name: my-config
        key: template
  container:
    image: busybox
    command: [sh, -c, "echo deploying; sleep 10"]
```

Put `synchronization` under `spec` to limit whole workflows, or on a template to limit steps, even across workflows in the namespace. For a mutex, write `mutexes: [{name: deploy-prod}]`. Current versions use the list fields `semaphores` and `mutexes`; the older single `semaphore` and `mutex` fields were removed. Workflows waiting for a lock show as pending with a message about the lock.

Don't confuse this with `parallelism`, which limits steps inside one workflow.

## Memoization: skip work you already did

**Memoization** caches a template's outputs under a key, so a later run with the same key reuses them instead of running the step:

```yaml
- name: expensive
  memoize:
    key: "{{inputs.parameters.date}}"
    maxAge: "24h"
    cache:
      configMap:
        name: daily-cache
```

The cache lives in a ConfigMap by default, which is limited to 1 MiB, so cache small outputs such as parameters. `maxAge` ignores entries older than that age. With the date as the key, as here, a second run on the same day reuses the first result.

## Try it

1. Write a workflow with one script step that exits with `random.choice([0, 1, 1])` in Python, and give it `retryStrategy: {limit: "5"}`.
2. Add `onExit: exit-handler` with the exit handler template above.
3. Submit it with `argo submit -n argo --watch retry.yaml` and watch the attempts appear.
4. Read the exit handler's output with `argo logs -n argo @latest`.
5. Clean up with `argo delete -n argo @latest`.

## Exam tips

- `retryPolicy` values: `Always`, `OnFailure` (default), `OnError` and `OnTransientError`.
- `limit` counts retries, so the step can run `limit + 1` times.
- `spec.onExit` names a template that always runs; read `{{workflow.status}}` inside it.
- A mutex allows one holder; a semaphore's limit comes from a ConfigMap key.
- Memoization stores outputs in a ConfigMap cache under a `key`.

## Key terms

- **retryStrategy**: the rules for running a failed step again.
- **Backoff**: a growing wait between retries.
- **activeDeadlineSeconds**: a time limit for a workflow or a template.
- **Exit handler**: a template in `onExit` that runs at the end, whatever the result.
- **Semaphore / mutex**: locks that limit how many workflows or steps run at once.
- **Memoization**: reusing cached outputs instead of running a step again.
