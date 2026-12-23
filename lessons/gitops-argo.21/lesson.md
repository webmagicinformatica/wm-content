# AnalysisTemplate, ClusterAnalysisTemplate and AnalysisRun

A canary that waits for a person to promote it is safer than a rolling update, but someone still has to watch the graphs. At two in the morning, nobody does. Analysis lets the Rollout watch the graphs itself. It queries your metrics while the release runs, and it continues, pauses or rolls back depending on the answer.

## Three resources

| Resource | Scope | What it is |
|---|---|---|
| `AnalysisTemplate` | Namespace | The recipe: which metrics to query, how often, and what counts as success or failure |
| `ClusterAnalysisTemplate` | Cluster | The same recipe, shared by Rollouts in every namespace |
| `AnalysisRun` | Namespace | One run of the recipe, created by the controller during a rollout, with the measured results |

The template is like a function. The AnalysisRun is one call of that function, with real arguments and real results. An AnalysisRun finishes like a Job does.

## Inside an AnalysisTemplate

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
spec:
  args:
  - name: service-name
  metrics:
  - name: success-rate
    interval: 1m
    count: 5
    successCondition: result[0] >= 0.95
    failureCondition: result[0] < 0.90
    failureLimit: 1
    provider:
      prometheus:
        address: http://prometheus.monitoring.svc:9090
        query: |
          sum(rate(http_requests_total{service="{{args.service-name}}",code=~"2.."}[2m]))
          /
          sum(rate(http_requests_total{service="{{args.service-name}}"}[2m]))
```

Each metric has:

- **`provider`**: where the number comes from, such as Prometheus, Datadog, a web endpoint or a Kubernetes Job.
- **`interval`** and **`count`**: take a measurement every minute, five times. With no `interval`, the metric is measured once.
- **`successCondition`** and **`failureCondition`**: expressions on `result`. A measurement that matches neither is **Inconclusive**.
- **`failureLimit`**: how many failed measurements are allowed before the metric fails. The default is 0, so one failure fails the metric.
- **`inconclusiveLimit`**: how many inconclusive measurements are allowed. The default is also 0.
- **`consecutiveErrorLimit`**: how many errors in a row, such as an unreachable provider, are allowed. The default is 4.

## Args: passing values in

Templates take `args`, so one template works for many services. In the template you write `{{args.service-name}}`. The Rollout supplies the value:

```yaml
args:
- name: service-name
  value: web-canary
```

An arg without a default value must be supplied by the Rollout. Args can also come from the Rollout itself, for example the pod template hash of the stable or the latest ReplicaSet, through `valueFrom`.

## ClusterAnalysisTemplate

A `ClusterAnalysisTemplate` has the same spec but is cluster-scoped. A platform team can write one success-rate check and every team can use it. To reference it, add `clusterScope: true` next to `templateName`. The AnalysisRun it creates still runs in the Rollout's namespace.

## Where analysis runs

1. **Inline, as a canary step.** An `analysis` step starts an AnalysisRun and blocks the Rollout until it finishes. Success moves to the next step; failure aborts.
2. **In the background of a canary.** `spec.strategy.canary.analysis` runs alongside the steps. `startingStep` delays it, for example until the weight reaches 40%. It keeps running until the Rollout completes or the analysis fails.
3. **Around a blue-green switch.** `prePromotionAnalysis` runs before the active Service switches, and `postPromotionAnalysis` runs after.

```yaml
strategy:
  canary:
    analysis:                    # background
      templates:
      - templateName: success-rate
      startingStep: 2
      args:
      - name: service-name
        value: web-canary
    steps:
    - setWeight: 20
    - pause: {duration: 5m}
    - setWeight: 40
    - pause: {duration: 10m}
    - analysis:                  # inline
        templates:
        - templateName: smoke-test
```

## Results and what the Rollout does

An AnalysisRun moves through `Pending` and `Running` and ends in one of four results:

| Result | Meaning | Effect on the Rollout |
|---|---|---|
| Successful | The conditions passed | Continues |
| Failed | `failureLimit` was exceeded | Aborts and goes back to the stable version |
| Error | Too many measurement errors in a row | Treated like a failure: aborts |
| Inconclusive | Neither condition matched, beyond `inconclusiveLimit` | Pauses and waits for a person to promote or abort |

After an abort, the Rollout shows Degraded until you retry or set the desired version back.

## Worked example

A canary Rollout reaches the inline `analysis` step at 20%. The controller creates an AnalysisRun named after the Rollout and its revision. The first three measurements return 0.97, 0.98 and 0.99, all above 0.95. The fourth returns 0.85, which matches the failure condition. With `failureLimit: 1`, one failure is still allowed. The fifth returns 0.84, a second failure. Now the limit is exceeded, so the AnalysisRun becomes Failed. The Rollout aborts, the canary weight goes to zero, and all traffic returns to the stable version. Only the 20% of traffic on the canary ever reached the bad version.

## Try it

1. Write the `success-rate` template above, adjusted to a metric you have, or use a Job metric that runs `exit 0`.
2. Add it as an inline `analysis` step to a canary Rollout and update the image.
3. Run `kubectl get analysisrun` and then `kubectl describe analysisrun <name>` to read each measurement.
4. Clean up: delete the Rollout, its Services and the AnalysisTemplate.

## Exam tips

- AnalysisTemplate is the definition; AnalysisRun is one instance created during a rollout.
- ClusterAnalysisTemplate is cluster-wide and referenced with `clusterScope: true`.
- Know the results: Successful continues, Failed or Error aborts, Inconclusive pauses.
- Background analysis uses `canary.analysis` with `startingStep`; inline analysis is a step.
- `failureLimit` defaults to 0, so a single failed measurement fails the metric.

## Key terms

- **Metric**: one named check with a provider and conditions.
- **Measurement**: one query result for a metric.
- **AnalysisRun**: one execution of analysis templates during a rollout.
- **Inconclusive**: a result that is neither success nor failure; the Rollout pauses.
