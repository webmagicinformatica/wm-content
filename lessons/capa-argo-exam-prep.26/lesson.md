# Domain review: Argo Rollouts and Argo Events

Argo Rollouts and Argo Events are the two smaller CAPA domains, 18% and 12%. Together that is still about 30% of the exam, and their questions are very detail-driven: a default value, what happens after an abort, which resource is missing. This review collects the facts and traps for both.

## Argo Rollouts: the core facts

**Rollout vs Deployment.** A `Rollout` (`argoproj.io/v1alpha1`) has the same pod template as a Deployment plus `spec.strategy.canary` or `spec.strategy.blueGreen`. The Rollouts controller manages the ReplicaSets, Services and traffic routing. A Deployment only offers a rolling update, with no pause on metrics and no traffic split.

**Canary.** Steps such as `setWeight`, `pause` (with a duration, or indefinitely until promoted), `setCanaryScale`, `analysis` and `experiment`. Without a traffic router, the weight is approximated by the ratio of canary pods to stable pods. With a traffic router (for example NGINX Ingress, Istio, AWS ALB or the Gateway API plugin), you set `canaryService` and `stableService` and the split is exact.

**Blue-green.** `activeService` receives production traffic; `previewService` points at the new version for testing. `autoPromotionEnabled` defaults to **true**; set it to false to wait for `kubectl argo rollouts promote`. `scaleDownDelaySeconds` (default 30) keeps the old version briefly for a fast switch back. `prePromotionAnalysis` and `postPromotionAnalysis` check metrics around the switch.

**Analysis.** An `AnalysisTemplate` (namespaced) or `ClusterAnalysisTemplate` (cluster-wide) defines metrics: a provider such as Prometheus or a Job, an `interval`, a `count`, a `successCondition` or `failureCondition` and a `failureLimit`. During a rollout, the controller creates an `AnalysisRun` from it. A **Successful** run lets the rollout continue, a **Failed** run aborts it, an **Error** run (too many measurement errors in a row) also aborts it, and an **Inconclusive** run pauses it. An `Experiment` runs versions side by side for a while, usually with analysis.

## Argo Rollouts traps

- **`autoPromotionEnabled` defaults to true.** A blue-green rollout switches traffic as soon as the new version is ready unless you set it to false.
- **Abort keeps the new spec.** Traffic and replicas go back to the stable version, but the Rollout still asks for the new image, so it shows **Degraded**, in Argo Rollouts and in Argo CD.
- **Rollouts never writes to Git.** With Argo CD, revert the change in Git, or commit a fixed version, so that Git and the cluster agree again.
- **No traffic router means approximate weights.** `setWeight: 20` with five pods gives one canary pod, not an exact 20% of requests.

## Argo Events: the core facts

**Three resources.** An `EventSource` receives events from outside, an `EventBus` carries them, and a `Sensor` listens, checks its dependencies and fires triggers. All three are `argoproj.io/v1alpha1`. The controller creates a Deployment for each EventSource and each Sensor.

**The event path.** Something happens (a webhook call, a Git push, a message on a queue, a schedule, a file in a bucket) > the EventSource turns it into a CloudEvent > the EventBus carries it > the Sensor matches it to a dependency > a trigger acts.

**Event source types.** More than 20, including webhook, calendar, resource (Kubernetes object changes), GitHub, GitLab, Bitbucket, Kafka, NATS, AMQP, AWS SNS and SQS, GCP Pub/Sub, Azure Events Hub, and MinIO and S3 bucket notifications. One EventSource can define several named events.

**Sensors.** A dependency names an `eventSourceName` and an `eventName`. Conditions combine dependencies with `&&` and `||`. Filters (data, exprs, context, time) drop events before a trigger runs. Triggers include `argoWorkflow` (submit a Workflow), `k8s` (create a resource), `http`, AWS Lambda, Kafka, NATS and Slack. Parameters copy values from the event, such as `body.message`, into the trigger resource.

**The EventBus.** NATS JetStream is the usual choice, Kafka is also supported, and the older NATS streaming bus is deprecated. EventSources and Sensors use the EventBus named `default` in their namespace unless `eventBusName` says otherwise.

## Worked example: a canary with analysis

```yaml
strategy:
  canary:
    canaryService: web-canary
    stableService: web-stable
    steps:
      - setWeight: 20
      - analysis:
          templates:
            - templateName: success-rate
      - setWeight: 50
      - pause: {duration: 5m}
```

The Rollout sends 20% of traffic to the canary, then creates an AnalysisRun from the `success-rate` template. If it succeeds, the weight goes to 50%, waits five minutes and then completes. If it fails, the Rollout aborts, traffic returns to `web-stable` and the Rollout shows Degraded until Git is fixed. This snippet has no `trafficRouting` section, so the 20% is approximated by pod counts; add a traffic router for an exact split.

## Events traps

- **No EventBus, no events.** Create the EventBus in the namespace first; without it, EventSources and Sensors can't pass events.
- **A Sensor needs RBAC.** Its service account must be allowed to create whatever its trigger creates, such as Workflows.
- **Each EventSource and Sensor is its own Deployment.** If a Sensor does nothing, check its pod's logs.

## A last look at the weights

Workflows 36%, Argo CD 34%, Rollouts 18%, Events 12%. Spend your final review hours in that order, but don't skip the smaller domains: they hold nearly a third of the marks.

## Try it

1. Write the four AnalysisRun results and what each does to a rollout.
2. Draw the Argo Events path from an event to a trigger, naming each resource.
3. Check your answers against this page.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Wait for a person before switching" means `autoPromotionEnabled: false`.
- "Aborted, Degraded, and Argo CD shows Synced" means Git still holds the bad version.
- "Exact 5% of traffic" needs a traffic router.
- "Events never reach the Sensor" points to a missing EventBus.
- "Trigger fails with a permission error" points to the Sensor's service account.

## Key terms

- **Traffic router**: an ingress controller or service mesh that splits traffic by weight.
- **AnalysisRun**: one run of an analysis, created from a template during a rollout.
- **EventBus**: the transport between EventSources and Sensors.
- **Trigger**: what a Sensor does when its dependencies are met.
