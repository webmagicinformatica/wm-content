# Event sources: webhook, calendar, Git, storage and message queues

A nightly report should run at 2 a.m. local time. A build should start when someone pushes to GitHub. A ConfigMap change should restart a job. Each of these starts with a different kind of event, and in Argo Events each kind has its own EventSource type. Choosing the right one, and configuring it safely, is the first step of any event-driven pipeline.

## Many types, one resource

An `EventSource` (`argoproj.io/v1alpha1`) holds one block per source type under `spec`. Argo Events supports more than 20 types. The main groups:

| Group | Types |
|---|---|
| HTTP | `webhook`, and webhook-based sources such as Slack and Stripe |
| Time | `calendar` (cron schedule or interval) |
| Kubernetes | `resource` (changes to Kubernetes objects) |
| Git | GitHub, GitLab, Bitbucket and Bitbucket Server |
| Cloud | AWS SNS and SQS, GCP Pub/Sub, Azure Events Hub, Azure Queue Storage, Azure Service Bus |
| Messaging | Kafka, NATS, AMQP, MQTT, Redis, Redis Streams, Pulsar, NSQ |
| Storage | MinIO bucket notifications (S3-compatible), file watching, SFTP, HDFS |
| Custom | `generic`, for an event source you build yourself |

Check the current documentation for the full list and each type's fields.

## Named events

One EventSource can define several events. Each one has a name, the key under the type block:

```yaml
spec:
  webhook:
    example:          # event name
      port: "12000"
      endpoint: /example
      method: POST
    example-foo:      # a second event
      port: "12000"
      endpoint: /example2
      method: POST
```

A Sensor refers to an event with two values: `eventSourceName` (the EventSource's `metadata.name`) and `eventName` (the key, here `example`). An EventSource can also mix types, with some limits described in the documentation.

## The webhook EventSource

A webhook EventSource runs an HTTP server in its pod. Each event sets:

- `port`: the port to listen on, written as a string (`"12000"`)
- `endpoint`: the path, such as `/example`
- `method`: the HTTP method to accept, such as `POST`

To reach it inside the cluster, add `spec.service`. The controller then creates a ClusterIP Service named `<eventsource-name>-eventsource-svc`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: EventSource
metadata:
  name: webhook
spec:
  service:
    ports:
      - port: 12000
        targetPort: 12000
  webhook:
    example:
      port: "12000"
      endpoint: /example
      method: POST
```

A request to `http://<service>:12000/example` with POST becomes an event whose data holds the request `header` and `body`. That generated Service is meant for testing; for traffic from outside, use your own Service, Ingress or load balancer.

## The calendar EventSource

The calendar source creates events on a timetable:

- `schedule`: a cron expression, such as `"30 * * * *"` for 30 minutes past each hour
- `interval`: a fixed duration, such as `10s` or `30m`
- `timezone`: the time zone for the schedule, such as `Asia/Kolkata`
- `exclusionDates`: dates to skip

If you set both `schedule` and `interval`, the schedule wins. You can also attach static `metadata` that arrives with each event.

```yaml
spec:
  calendar:
    nightly:
      schedule: "0 2 * * *"
      timezone: Asia/Kolkata
```

## The resource EventSource

The resource source watches Kubernetes objects:

```yaml
spec:
  template:
    serviceAccountName: resource-watcher
  resource:
    new-workflows:
      namespace: argo-events
      group: argoproj.io
      version: v1alpha1
      resource: workflows
      eventTypes:
        - ADD
      filter:
        labels:
          - key: app
            operation: "=="
            value: my-workflow
```

- `group`, `version` and `resource` name the kind to watch (`workflows` in `argoproj.io/v1alpha1` here).
- `eventTypes` lists `ADD`, `UPDATE` and `DELETE`, or a subset.
- `filter` narrows the objects by labels, fields, a name prefix or creation time; `afterStart: true` ignores objects created before the EventSource started.
- The EventSource's service account needs `get`, `list` and `watch` on the watched resource.

## Securing webhooks

An open webhook lets anyone start your pipeline. Protect it:

- The plain webhook source supports `authSecret`, a reference to a Kubernetes Secret key holding a token. Callers must send `Authorization: Bearer <token>`. `basicAuth` is the alternative.
- Git sources verify the provider's signature with a webhook secret (`webhookSecret` for GitHub), and can use an API token Secret (`apiToken`) to register the webhook for you.
- Cloud and queue sources take credentials as Secret references too, such as `accessKey` and `secretKey` for MinIO.

The manifests only hold the Secret's name and key. Create the Secret itself outside Git, or store it encrypted with a tool such as Sealed Secrets or an external secret store. Never commit the token in plain text.

## Try it

You need Argo Events and an EventBus in `argo-events`.

1. Save the calendar example above as `calendar.yaml`, change `schedule` to `interval: 30s` (remove `schedule` and `timezone`), and set `metadata.name: calendar`.
2. Apply it: `kubectl apply -n argo-events -f calendar.yaml`.
3. Read the pod's log: `kubectl logs -n argo-events -l eventsource-name=calendar` and see an event every 30 seconds.
4. Clean up: `kubectl delete eventsource calendar -n argo-events`.

## Exam tips

- Match the scenario to the type: a time is `calendar`, an object change is `resource`, an HTTP call is `webhook`, a push is GitHub or GitLab, a bucket upload is MinIO or a cloud notification.
- A Sensor needs both `eventSourceName` and `eventName` to pick one event.
- Webhook events set `port`, `endpoint` and `method`; `spec.service` creates the test Service.
- Calendar uses `schedule` (cron) or `interval`, plus `timezone`.
- Resource uses `eventTypes` `ADD`, `UPDATE`, `DELETE` and needs `get`, `list`, `watch` rights.

## Key terms

- **Event name**: the key of one event inside an EventSource type block.
- **`authSecret`**: a Secret reference holding the bearer token a webhook caller must send.
- **`eventTypes`**: the object changes a resource EventSource reports.
- **`interval`**: a fixed time between calendar events.
