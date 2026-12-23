# Argo Events fundamentals: events, event sources, sensors and triggers

A developer pushes a commit, and the team wants the tests to start at once. A partner drops a file into a storage bucket, and it should be processed within seconds. You could run a job on a timer that keeps checking for changes, but that is slow and wasteful. Argo Events takes the other approach: the event itself starts the work.

## What Argo Events is

Argo Events is an **event-driven automation framework for Kubernetes**. It listens for things that happen, inside or outside your cluster, and runs an action in response. Everything is declared as Kubernetes custom resources in YAML, so you can keep the configuration in Git and manage it like any other application.

Typical events:

- an HTTP call to a webhook
- a push to a Git repository on GitHub, GitLab or Bitbucket
- a message on a queue or a stream, such as Kafka, NATS or AWS SQS
- a time on the clock (a cron schedule or a fixed interval)
- a Kubernetes object being created, updated or deleted

## The path of an event

Every event follows the same path, from left to right:

1. **Something happens.** For example, a client sends an HTTP POST to a webhook.
2. **An EventSource receives it.** The EventSource is the resource that connects to the outside world. It turns what it received into a standard event and publishes it.
3. **The EventBus carries it.** The EventBus is the transport layer between event sources and sensors.
4. **A Sensor checks its dependencies.** A Sensor listens on the EventBus. Its dependencies are the events it waits for, and filters can drop events it doesn't want.
5. **A trigger acts.** When the dependencies are met, the Sensor fires its triggers, for example creating an Argo Workflow.

```text
webhook call -> EventSource -> EventBus -> Sensor -> trigger (Workflow)
```

Keep the roles apart: the EventSource only receives and publishes, the EventBus only carries, and the Sensor decides and acts.

## Events use the CloudEvents format

On the way, every event is described with the **CloudEvents** format, an open standard for describing events in a common way. An event has two parts:

| Part | What it holds |
|---|---|
| `context` | metadata: `id`, `source` (the EventSource name), `type` (the kind of source), `subject` (the event name), `time`, `datacontenttype` |
| `data` | the payload; for a webhook, the request's `header` and `body` |

A Sensor reads fields from the data with a path. For a webhook call that sends `{"message":"hello"}`, the path `body.message` returns `hello`.

## What triggers can do

A trigger is the action a Sensor runs once its dependencies are resolved. Common trigger types:

| Trigger | What it does |
|---|---|
| Argo Workflows | creates or submits a Workflow (and other Argo CLI operations) |
| Kubernetes object | creates, updates or patches any Kubernetes resource |
| HTTP | calls any HTTP endpoint, such as a serverless function |
| AWS Lambda | invokes a Lambda function |
| Kafka and NATS | publishes a message to another system |
| Slack | posts a message to a channel |
| Argo Rollouts | acts on a Rollout |
| Log | writes the event to the Sensor's log, which helps when debugging |

There are more, including custom triggers you build yourself. Check the current documentation for the full list.

## Where teams use it

- **Start a pipeline on a Git push.** A GitHub event starts a build-and-test workflow.
- **Process a file when it lands in a bucket.** A bucket notification starts a job that, for example, resizes an uploaded image.
- **Run a job from a message.** Each message on a queue starts one unit of work.
- **Act on a schedule or a cluster change.** A calendar event or a change to a Kubernetes object starts a clean-up or a report.

## How it fits with the other Argo projects

Argo Events is often the first link in a delivery chain:

1. A GitHub EventSource receives a push and publishes it to the EventBus.
2. A Sensor, with a filter for the main branch, submits an Argo Workflow.
3. The workflow builds the image, runs the tests and commits the new image tag to a Git repository.
4. Argo CD sees the change in Git and syncs it to the cluster, and Argo Rollouts can release it step by step.

Events starts Workflows, Workflows change Git, and Argo CD deploys what Git says. Each project does one job.

## A worked example

Here is the part of a Sensor that waits for the webhook event and starts a workflow. The full manifest also includes the Workflow itself under `source.resource`, and the service account the Sensor runs as.

```yaml
spec:
  dependencies:
    - name: test-dep
      eventSourceName: webhook
      eventName: example
  triggers:
    - template:
        name: webhook-workflow-trigger
        argoWorkflow:
          operation: submit
```

`eventSourceName` and `eventName` point at one named event in one EventSource. The trigger runs when that event arrives.

## Try it

You only need a cluster with Argo Events installed (the lab on webhooks walks you through the install).

1. List the Argo Events resource types: `kubectl api-resources --api-group=argoproj.io`. Find `eventsources`, `sensors` and `eventbus`.
2. Pick a task from your own work that runs on a timer today.
3. Write down its path: which EventSource would receive the event, what the Sensor would wait for, and which trigger would act.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Learn the order: EventSource, then EventBus, then Sensor, then trigger. Questions often swap two of them.
- The EventSource receives and publishes; it never runs the action. The Sensor resolves dependencies and fires triggers.
- Events are CloudEvents: `context` holds metadata, `data` holds the payload (`body` and `header` for a webhook).
- An Argo Workflow trigger is the most common example, but a Sensor can create any Kubernetes object or call HTTP, Lambda, Kafka, NATS or Slack.

## Key terms

- **Event**: a record that something happened, in CloudEvents format.
- **EventSource**: a resource that receives events from a source and publishes them to the EventBus.
- **EventBus**: the transport that carries events from event sources to sensors.
- **Sensor**: a resource that waits for events (its dependencies) and fires triggers.
- **Dependency**: one event, named by `eventSourceName` and `eventName`, that a Sensor waits for.
- **Trigger**: the action a Sensor runs, such as submitting a workflow.
