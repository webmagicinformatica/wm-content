# Argo Events architecture: EventBus, EventSource and Sensor controllers

You apply an EventSource and a Sensor, and a few seconds later new pods appear in the namespace. Where did they come from? And why does nothing happen when the namespace has no EventBus, or when the Sensor's trigger is refused? Knowing what runs where answers both questions, and the exam asks about it.

## Three custom resources

Argo Events adds three custom resources to Kubernetes, all in the API group and version `argoproj.io/v1alpha1`:

| Resource | What it describes |
|---|---|
| `EventSource` | where events come from: one or more named events of a type, such as webhook or calendar |
| `Sensor` | the events it waits for (dependencies) and what to do (triggers) |
| `EventBus` | the transport that carries events from event sources to sensors |

All three are namespaced. An EventSource and a Sensor work with an EventBus in their own namespace.

## One controller, many workloads

Argo Events runs one controller, the **controller manager** (a Deployment called `controller-manager` in the `argo-events` namespace for the standard cluster-wide install). It watches the three resources and creates the workloads that do the real work:

| You create | The controller creates |
|---|---|
| An `EventBus` (JetStream) | a StatefulSet of NATS JetStream servers (3 replicas by default), with its Services and Secrets |
| An `EventSource` | a Deployment that runs the event source, and a Service if you set `spec.service` |
| A `Sensor` | a Deployment that runs the sensor |

So each EventSource and each Sensor gets its own pod. An EventSource named `webhook` gets a Deployment whose name starts with `webhook-eventsource-`, and a Sensor named `webhook` gets one that starts with `webhook-sensor-`. If a pod is missing, look at the status of the resource and the controller's logs first.

The path of an event through these workloads: the EventSource pod receives an event and publishes it to the EventBus pods, and the Sensor pod reads it from the EventBus and runs its triggers.

## The EventBus

The EventBus is the transport between sources and sensors. You choose its technology in the spec:

- **NATS JetStream** (`spec.jetstream`): the recommended choice for new installs. The controller runs it for you.
- **Kafka** (`spec.kafka`): connects to a Kafka cluster you already run and manage yourself. Suited to high event volumes and scaling sensors out.
- **NATS Streaming** (`spec.nats`): the older native option. NATS Streaming reached end of life and is deprecated in favour of JetStream; existing buses still work, but don't create new ones.

A minimal JetStream EventBus:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: EventBus
metadata:
  name: default
spec:
  jetstream:
    version: latest   # pin a specific version outside a lab
```

The versions you can use are listed in the controller's ConfigMap, `argo-events-controller-config`.

### The name `default`

EventSources and Sensors use the EventBus named **`default`** in their namespace unless you set `eventBusName` in their spec. The common practice is one EventBus called `default` per namespace. If you name it something else, or run more than one, set `eventBusName` on both the EventSource and the Sensor so they meet on the same bus.

## Services for webhook-style sources

Some event sources run an HTTP server: webhook, GitHub, GitLab, AWS SNS, Slack, Stripe and others. To reach that server inside the cluster, add a `service` to the EventSource:

```yaml
spec:
  service:
    ports:
      - port: 12000
        targetPort: 12000
```

The controller then creates a ClusterIP Service named `<eventsource-name>-eventsource-svc`. The documentation says this Service is for testing. For real traffic from outside, manage your own Service, Ingress or load balancer that selects the pods with the label `eventsource-name: <name>`.

## Permissions

The Sensor pod runs as the service account set in `spec.template.serviceAccountName`. Its triggers act with that identity, so it needs the rights to create whatever the triggers create. A Sensor that submits workflows needs a Role or ClusterRole that allows creating `workflows` in the `argoproj.io` group. Without it, the trigger fails with a "forbidden" error in the Sensor's log.

Some event sources need permissions too. A resource EventSource that watches Kubernetes objects needs a service account with `get`, `list` and `watch` on them.

## Try it

You need a cluster with Argo Events installed and a JetStream EventBus named `default` in `argo-events` (the webhook lab sets this up).

1. List the controller: `kubectl get deploy -n argo-events`.
2. List the bus: `kubectl get eventbus,statefulset,pods -n argo-events` and find the `eventbus-default-js` StatefulSet and its three pods.
3. Apply the webhook EventSource from the official examples and run `kubectl get deploy,svc -n argo-events` to see the new Deployment and the `webhook-eventsource-svc` Service.
4. Clean up: `kubectl delete eventsource webhook -n argo-events`, and see its Deployment and Service go.

## Exam tips

- Three resources: EventSource, Sensor, EventBus, all `argoproj.io/v1alpha1` and namespaced.
- The controller manager creates a Deployment for each EventSource and each Sensor, and a StatefulSet for a JetStream EventBus.
- JetStream is the recommended EventBus; Kafka is the other option; NATS Streaming is deprecated.
- The EventBus named `default` is used unless `eventBusName` is set.
- A Sensor needs a service account with rights to create what its triggers create.

## Key terms

- **Controller manager**: the one Argo Events controller that reconciles EventBus, EventSource and Sensor resources.
- **JetStream**: the NATS streaming engine used by the recommended EventBus.
- **`eventBusName`**: the field that points an EventSource or Sensor at a bus other than `default`.
- **`serviceAccountName`**: the identity the Sensor or EventSource pod runs with.
