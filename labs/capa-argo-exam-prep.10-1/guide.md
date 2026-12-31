# Lab: A webhook that starts an Argo Workflow

**Goal:** send one HTTP request to a webhook and watch Argo Events start an Argo Workflow that prints your message. You will build the whole path: EventSource, EventBus, Sensor and trigger.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 20 minutes. It costs nothing on your own computer; a Codespace uses your free monthly hours.

**Before you start:**

- Continue in the `argo-lab` cluster from the earlier labs: `kubectl config current-context` should print `kind-argo-lab`.
- Argo Workflows must be installed from the quick-start manifest in the `argo` namespace, as in the Argo Workflows install lab. Check with `kubectl get deploy -n argo`; you should see `workflow-controller` and `argo-server`. If you deleted the `argo` namespace, install it again from the Argo Workflows quick-start docs.
- The `argo` CLI is installed (`argo version`).

The quick-start install is cluster-wide: the workflow controller watches every namespace. So it will run workflows that the Sensor creates in `argo-events`, as long as that namespace has the permissions a workflow pod needs. You add those in step 6.

## Install Argo Events and the EventBus

1. Create the namespace and apply the official install manifest (check the Argo Events installation docs for the current URL):

   ```bash
   kubectl create namespace argo-events
   kubectl apply -f https://raw.githubusercontent.com/argoproj/argo-events/stable/manifests/install.yaml
   kubectl get pods -n argo-events
   ```

   After a minute, one `controller-manager` pod shows `1/1 Running`.

2. Create a NATS JetStream EventBus named `default`, based on the example in the EventBus docs. Save this as `eventbus.yaml`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: EventBus
   metadata:
     name: default
   spec:
     jetstream:
       version: latest   # fine for a lab; pin a version elsewhere
   ```

   ```bash
   kubectl apply -n argo-events -f eventbus.yaml
   kubectl get eventbus,statefulset,pods -n argo-events
   ```

   The controller creates the StatefulSet `eventbus-default-js`. Wait until its three pods, `eventbus-default-js-0` to `-2`, are `Running`.

## Create the webhook EventSource

3. Apply the webhook EventSource from the Argo Events quick start. It listens on port `12000`, endpoint `/example`, method `POST`, and asks for a Service:

   ```bash
   kubectl apply -n argo-events -f https://raw.githubusercontent.com/argoproj/argo-events/stable/examples/event-sources/webhook.yaml
   kubectl get eventsource,deploy,svc -n argo-events
   ```

   You should see the EventSource `webhook`, a Deployment whose name starts with `webhook-eventsource-`, and the Service `webhook-eventsource-svc`.

4. When the EventSource pod is `Running` (`kubectl get pods -n argo-events -l eventsource-name=webhook`), open a second terminal and port-forward the Service. Leave it running:

   ```bash
   kubectl -n argo-events port-forward svc/webhook-eventsource-svc 12000:12000
   ```

## Permissions and the Sensor

5. Create the service account and RBAC the quick start gives for sensors. It creates `operate-workflow-sa` with a Role that can manage workflows in `argo-events`:

   ```bash
   kubectl apply -n argo-events -f https://raw.githubusercontent.com/argoproj/argo-events/master/examples/rbac/sensor-rbac.yaml
   ```

6. Give workflow pods in `argo-events` the executor permissions. This Role lets pods running as the `default` service account create and patch `workflowtaskresults`, which the workflow controller reads to update the workflow's status:

   ```bash
   kubectl apply -n argo-events -f https://raw.githubusercontent.com/argoproj/argo-events/master/examples/rbac/workflow-rbac.yaml
   ```

   The current quick start also sets a test artifact store as the controller-wide default, which only the `argo` namespace overrides. Remove that default, or workflows in `argo-events` fail with `artifact driver test not found`:

   ```bash
   kubectl -n argo patch configmap workflow-controller-configmap --type json -p '[{"op":"remove","path":"/data/artifactRepository"}]'
   ```

   It prints `configmap/workflow-controller-configmap patched`. (If it says the path doesn't exist, your install has no such default and you can carry on.)

7. Save this Sensor as `sensor.yaml`. It waits for the `example` event from the `webhook` EventSource, submits a busybox workflow, and copies `body.message` into the workflow's `message` parameter:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Sensor
   metadata:
     name: webhook
   spec:
     template:
       serviceAccountName: operate-workflow-sa
     dependencies:
       - name: test-dep
         eventSourceName: webhook
         eventName: example
     triggers:
       - template:
           name: hello-workflow
           argoWorkflow:
             operation: submit
             source:
               resource:
                 apiVersion: argoproj.io/v1alpha1
                 kind: Workflow
                 metadata:
                   generateName: hello-events-
                 spec:
                   entrypoint: print
                   arguments:
                     parameters:
                       - name: message
                         value: placeholder
                   templates:
                     - name: print
                       inputs:
                         parameters:
                           - name: message
                       container:
                         image: busybox
                         command: [echo]
                         args: ["{{inputs.parameters.message}}"]
             parameters:
               - src:
                   dependencyName: test-dep
                   dataKey: body.message
                 dest: spec.arguments.parameters.0.value
   ```

   ```bash
   kubectl apply -n argo-events -f sensor.yaml
   kubectl get pods -n argo-events -l sensor-name=webhook
   ```

   Wait until the Sensor pod is `Running`.

## Send an event

8. In your first terminal, send the message:

   ```bash
   curl -d '{"message":"hello events"}' -H 'Content-Type: application/json' -X POST http://localhost:12000/example
   ```

   The webhook answers `success`.

9. Watch the workflow appear and finish:

   ```bash
   argo list -n argo-events
   argo get -n argo-events @latest
   ```

   A workflow named `hello-events-` plus a random suffix moves from `Running` to `Succeeded`.

## Check your work

Read the workflow's log:

```bash
argo logs -n argo-events @latest
```

You are done when the log prints `hello events`. If no workflow appears, read the Sensor log (`kubectl logs -n argo-events -l sensor-name=webhook`): a "forbidden" error means step 5 is missing. If the workflow stays `Running` or shows a permission error on `workflowtaskresults`, or ends `Error` with `artifact driver test not found`, check step 6.

## Clean up

Stop the port-forward with Ctrl+C. Delete this lab's Sensor and EventSource, and keep the namespace, the EventBus and the RBAC for the next lab:

```bash
kubectl delete sensor webhook -n argo-events
kubectl delete eventsource webhook -n argo-events
```

The next lab, "Gate a deployment with Sensor filters and dependency conditions", removes the rest when it ends.
