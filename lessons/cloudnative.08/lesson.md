# Serverless on Kubernetes: Knative, functions and scale to zero

An internal tool gets a burst of requests every morning and almost none for the rest of the day. A webhook handler runs only when a partner sends an event. If each of them keeps three Pods running all day, you pay for capacity that sits idle most of the time. Serverless is the idea that the platform should run your code only when there is work, and scale it away when there isn't.

## What serverless means

**Serverless** doesn't mean there are no servers. It means you deploy code or a container, and the platform handles the servers, the scaling and, in public clouds, often bills you per use rather than per running machine.

**Functions as a service (FaaS)** is one style of serverless: you deploy small functions that run in response to events, such as an HTTP request, a new file or a queue message.

Familiar cloud examples:

- **AWS Lambda** and **Azure Functions**: functions that run on events.
- **Google Cloud Run**: runs containers that scale with requests, down to zero.

You can also run serverless **on your own Kubernetes cluster**, which keeps the same deployment model across clouds and on premises. The two CNCF graduated projects to know are **Knative** and **KEDA**.

## Knative Serving

**Knative** (CNCF graduated) adds serverless building blocks to Kubernetes. **Knative Serving** runs stateless containers that are reached over HTTP:

- **Request-driven autoscaling**: the number of Pods follows the number of requests in flight, including **scale to zero** when there is no traffic.
- **Revisions**: every change to the configuration creates an immutable revision, a snapshot of the code and settings.
- **Traffic splitting**: you can send a percentage of traffic to each revision, for canary releases or quick rollbacks.

When a service has scaled to zero, the next request goes to Knative's **activator**. The activator holds the request, the autoscaler starts a Pod, and the activator forwards the request once the Pod is ready. The delay while that Pod starts is called a **cold start**.

A Knative Service, with a split between two revisions:

```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: hello
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/max-scale: "10"
    spec:
      containers:
      - image: registry.example.com/my-org/hello:1.1.0
  traffic:
  - revisionName: hello-00001
    percent: 90
  - latestRevision: true
    percent: 10
```

One short resource gives you a Deployment, autoscaling, a route and a URL. The `max-scale` annotation caps the number of Pods. Ninety percent of traffic stays on the first revision and ten percent goes to the newest one. Apply it first without `traffic`, change the image, then add the split.

## Knative Eventing

**Knative Eventing** routes events from **sources** (such as a message queue, a storage bucket or a webhook) to services that react to them. A **broker** collects events, and **triggers** filter them and deliver each one to the right service. Events travel in the **CloudEvents** format.

## CloudEvents

**CloudEvents** is a CNCF graduated specification for describing events in a common way. Every event carries a few standard attributes, such as `id`, `source`, `type` and `specversion`, plus its data. Because producers and consumers agree on the envelope, tools from different vendors can exchange events without custom glue.

## KEDA

**KEDA** (Kubernetes Event-driven Autoscaling, CNCF graduated) scales **any** Deployment, StatefulSet or Job based on event sources: the length of a queue, the lag of a stream, a database query, a schedule and many more. It can also scale to zero.

KEDA works with the built-in Horizontal Pod Autoscaler: KEDA activates a workload from zero to one and back, and feeds metrics to the HPA, which scales from one to many.

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: orders-worker
spec:
  scaleTargetRef:
    name: orders-worker
  minReplicaCount: 0
  maxReplicaCount: 20
  triggers:
  - type: rabbitmq
    metadata:
      queueName: orders
      mode: QueueLength
      value: "20"
    authenticationRef:
      name: rabbitmq-auth
```

When the `orders` queue is empty, the worker runs no Pods. As messages arrive, KEDA starts Pods, aiming for about 20 messages per Pod, up to 20 Pods.

**Knative or KEDA?** Use Knative Serving for HTTP services that should scale on requests, with revisions and traffic splits. Use KEDA to scale existing workloads, such as queue consumers, on event sources.

## Trade-offs

| Good fit | Watch out for |
|---|---|
| Spiky or unpredictable traffic | **Cold starts** when scaling from zero |
| Event-driven work: webhooks, queue messages | Limits on long-running work, such as request timeouts |
| Many small services that are often idle | Less control over the runtime and scaling details |

If a service must answer fast on every request, keep a minimum of one Pod and accept the cost.

## Try it

You need Docker, kind, kubectl and Helm. This uses KEDA's cron scaler, so no message queue is needed.

1. Create a cluster: `kind create cluster --name keda-demo`.
2. Install KEDA: `helm repo add kedacore https://kedacore.github.io/charts`, `helm repo update`, then `helm install keda kedacore/keda --namespace keda --create-namespace`.
3. Create a workload: `kubectl create deployment worker --image=nginx:1.29`.
4. Save this ScaledObject as `cron.yaml` and apply it with `kubectl apply -f cron.yaml`:

   ```yaml
   apiVersion: keda.sh/v1alpha1
   kind: ScaledObject
   metadata:
     name: worker-cron
   spec:
     scaleTargetRef:
       name: worker
     minReplicaCount: 0
     triggers:
     - type: cron
       metadata:
         timezone: Etc/UTC
         start: "0 * * * *"
         end: "30 * * * *"
         desiredReplicas: "2"
   ```

5. Watch `kubectl get deployment worker -w`: in the first half of each hour it runs two Pods. It scales to zero about five minutes after the window ends, because the default `cooldownPeriod` is 300 seconds.
6. Clean up: `kind delete cluster --name keda-demo`.

## Exam tips

- Exam questions often describe "scale to zero" or "request-driven autoscaling for containers on Kubernetes" and expect Knative Serving.
- Knative Serving runs and scales services; Knative Eventing routes events. Know which is which.
- KEDA scales existing workloads on event sources such as queue length, and can scale to zero.
- CloudEvents is the CNCF specification for the event format. A cold start is the delay when scaling up from zero.

## Key terms

- **Serverless**: the platform runs and scales your code; you manage no servers.
- **FaaS**: functions as a service, small functions triggered by events.
- **Scale to zero**: no Pods run while there is no traffic or work.
- **Cold start**: the delay while the first Pod starts after scaling from zero.
- **Revision**: an immutable snapshot of a Knative Service's code and configuration.
- **ScaledObject**: the KEDA resource that links a workload to its event triggers.
