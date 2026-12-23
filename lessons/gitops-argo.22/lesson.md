# Metric providers, Experiments and safe rollbacks

Your team already has dashboards. Maybe they are in Prometheus, maybe in Datadog, maybe behind an internal HTTP endpoint. Automated analysis is only useful if it can read the numbers you already trust. Then, when a release goes wrong, you need a way back that does not fight your GitOps tool. This page covers both: where metrics come from, how Experiments compare versions, and how to roll back safely.

## Metric providers

Each metric in an AnalysisTemplate has one `provider`. Argo Rollouts includes these:

| Provider | Measures with |
|---|---|
| **Prometheus** | A PromQL query |
| **Datadog**, **New Relic**, **CloudWatch**, **Wavefront**, **Graphite**, **InfluxDB**, **SkyWalking** | That system's query |
| **Kayenta** | Statistical comparison of a baseline and a canary |
| **Web** | Any HTTP endpoint that returns JSON (or plain text) |
| **Job** | A Kubernetes Job: exit code 0 passes, anything else fails |

New providers are added as metric plugins rather than in the core controller.

### Prometheus

Prometheus queries return a vector, so the condition reads the first element, `result[0]`. A typical success-rate check for a canary divides good requests by all requests:

```yaml
successCondition: result[0] >= 0.95
provider:
  prometheus:
    address: http://prometheus.monitoring.svc:9090
    query: |
      sum(rate(http_requests_total{service="{{args.service-name}}",code=~"2.."}[5m]))
      /
      sum(rate(http_requests_total{service="{{args.service-name}}"}[5m]))
```

With `interval: 1m`, you get a row of measurements, for example 0.98, 0.98 and 0.91: two passes and one failure. Whether one failure fails the analysis depends on `failureLimit`.

### Web

The Web provider calls a URL. `jsonPath` picks a field from the JSON response, and that becomes `result`:

```yaml
successCondition: result == true
provider:
  web:
    url: "http://checks.example.com/api/health?service={{args.service-name}}"
    jsonPath: "{$.data.ok}"
    timeoutSeconds: 20     # default 10
```

Use it when your health signal lives in a system with no built-in provider.

### Job

The Job provider runs a Kubernetes Job, for example a smoke test or a load test against the preview or canary Service. If the Job completes with exit code 0, the measurement passes. A non-zero exit fails it:

```yaml
provider:
  job:
    spec:
      backoffLimit: 0
      template:
        spec:
          restartPolicy: Never
          containers:
          - name: smoke
            image: curlimages/curl:8.10.1
            command: ["curl", "-fsS", "http://web-preview/"]
```

Use Job when the check is a script, not a number.

## Experiments

An **Experiment** runs one or more versions side by side for a limited time, together with analysis. Its `templates` are pod templates that become temporary ReplicaSets. Its `analyses` reference AnalysisTemplates, and `duration` says how long to run. When the time is up, the ReplicaSets scale down.

The classic use is a fair comparison: run a **baseline** (the stable version) and a **canary** (the new version) with the same number of pods, started at the same time, and compare their metrics, for example with Kayenta. Because the baseline is started fresh, neither side has an advantage from running longer.

You can create an Experiment on its own, or use it as a canary step:

```yaml
steps:
- experiment:
    duration: 30m
    templates:
    - name: baseline
      specRef: stable
    - name: canary
      specRef: canary
    analyses:
    - name: compare
      templateName: compare-versions
```

The step blocks the Rollout until the Experiment ends. If the Experiment fails or errors, the Rollout aborts. Use `kubectl argo rollouts get experiment <name>` to watch one.

## Safe rollbacks

There are two different ways back:

- **`kubectl argo rollouts abort <rollout>`** stops the current update and returns traffic to the stable ReplicaSet at once. The spec still names the new image, so the Rollout shows Degraded until you `retry` or change the desired version back.
- **`kubectl argo rollouts undo <rollout>`** changes the pod template back to the previous revision, or to an earlier one with `--to-revision=3`. It works like a new update to an older version. If the old ReplicaSet is still running, for example within a blue-green scale-down delay, the move is fast.

## Notifications

Argo Rollouts can send messages on events such as `on-rollout-aborted` or `on-rollout-completed`. You configure them in the `argo-rollouts-notification-configmap`, and a Rollout opts in with an annotation:

```yaml
metadata:
  annotations:
    notifications.argoproj.io/subscribe.on-rollout-aborted.slack: my-channel
```

## Rollbacks with GitOps

When Argo CD manages the Rollout, Git is the source of truth. If you `undo` in the cluster, the live image no longer matches Git. Argo CD shows the app OutOfSync. With self-heal on, it puts the new image back and starts the bad release again. So a real rollback is a **revert in Git**: change the image back in the repository, let Argo CD sync it, and the Rollout returns to the old version. Use `abort` for the emergency stop, then fix Git.

## Worked example

A Rollout runs a canary with a background Prometheus analysis and a Job smoke test. At 20% the success rate drops to 0.91 twice and the analysis fails. The controller aborts at once, and traffic goes back to stable. A notification reaches the team's channel. The on-call engineer reverts the image commit in Git. Argo CD syncs, the Rollout's desired version matches stable again, and its health returns to Healthy.

## Try it

1. Write an AnalysisTemplate with a Job metric whose container runs `exit 0`, and use it as an inline step.
2. Update the image and watch the AnalysisRun succeed.
3. Change the command to `exit 1`, update again, and watch the abort.
4. Run `kubectl argo rollouts undo <rollout>` and see the previous revision come back.
5. Clean up: delete the Rollout, its Services and the AnalysisTemplate.

## Exam tips

- Prometheus conditions read `result[0]`. The Job provider passes on exit code 0 and fails otherwise.
- The Web provider checks any HTTP JSON endpoint, with `jsonPath` selecting the value.
- An Experiment runs ReplicaSets side by side for a `duration`, with analysis, alone or as a canary step.
- `abort` returns to stable at once; `undo` rolls back to an earlier revision.
- With Argo CD, revert the change in Git, or it will sync the new version again.

## Key terms

- **Metric provider**: the system an analysis metric reads from.
- **Experiment**: a time-limited run of one or more ReplicaSets with analysis.
- **Baseline**: the stable version, run fresh for a fair comparison.
- **Undo**: roll the pod template back to an earlier revision.
