# Lab: Gate a deployment with Sensor filters and dependency conditions

**Goal:** make a Sensor that does nothing for most events. One EventSource takes two kinds of webhook: deployment requests and approvals. An audit Sensor logs every request. A gate Sensor ignores requests that aren't for `prod`, and it starts a workflow only when it has both a `prod` request and an approval. You'll see each event go through, or not, and read why.

**Where and cost:** your own computer or a GitHub Codespace (uses your free monthly hours), on the `argo-lab` kind cluster with Argo Workflows and Argo Events from the earlier labs. Free. About 25 minutes.

**Before you start:**

- You did "A webhook that starts an Argo Workflow", and its clean-up kept the `argo-events` namespace, the EventBus `default` and the RBAC from its steps 5 and 6. Check: `kubectl get eventbus,sa -n argo-events` lists `eventbus/default` and `serviceaccount/operate-workflow-sa`. If the namespace is gone, repeat that lab's steps 1, 2, 5 and 6 first.
- Argo Workflows runs in the `argo` namespace and the `argo` CLI works (`argo version`).
- Watch the lesson "Sensors: dependencies, filters, parameters and triggers" first.

## Step 1: One EventSource, two events

1. Save `deploys-eventsource.yaml`. Both events share one port and one Service; the endpoint decides which event fires:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: EventSource
   metadata:
     name: deploys
   spec:
     service:
       ports:
         - port: 13000
           targetPort: 13000
     webhook:
       request:
         port: "13000"
         endpoint: /request
         method: POST
       approve:
         port: "13000"
         endpoint: /approve
         method: POST
   ```

   ```bash
   kubectl apply -n argo-events -f deploys-eventsource.yaml
   kubectl get pods -n argo-events -l eventsource-name=deploys
   ```

   Wait until the pod is `Running`.

2. In a second terminal, port-forward the Service the controller made for it, and leave it running:

   ```bash
   kubectl -n argo-events port-forward svc/deploys-eventsource-svc 13000:13000
   ```

## Step 2: An audit Sensor that logs every request

3. Save `audit-sensor.yaml`. It has one dependency and a `log` trigger, which writes each event to the Sensor's own log instead of creating anything:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Sensor
   metadata:
     name: deploy-audit
   spec:
     dependencies:
       - name: any-request
         eventSourceName: deploys
         eventName: request
     triggers:
       - template:
           name: audit-log
           log: {}
   ```

   ```bash
   kubectl apply -n argo-events -f audit-sensor.yaml
   ```

## Step 3: A gate Sensor with a filter and a condition

4. Save `gate-sensor.yaml`. Read the three parts before you apply it:

   - The `req` dependency has a **data filter**: it only matches when the JSON body's `env` field is the string `prod`. Other requests don't count for this Sensor at all. String filter values are regular expressions, so anchor them with `^...$` for an exact match: plain `prod` would also match `preprod`.
   - The `ok` dependency is any approval.
   - The trigger's `conditions` says it needs **both**. Without `conditions`, a trigger also waits for all of its Sensor's dependencies. With it you can write expressions such as `req || ok`, or have different triggers wait for different dependencies.

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Sensor
   metadata:
     name: deploy-gate
   spec:
     template:
       serviceAccountName: operate-workflow-sa
     dependencies:
       - name: req
         eventSourceName: deploys
         eventName: request
         filters:
           data:
             - path: body.env
               type: string
               value:
                 - "^prod$"
       - name: ok
         eventSourceName: deploys
         eventName: approve
     triggers:
       - template:
           name: deploy-workflow
           conditions: "req && ok"
           argoWorkflow:
             operation: submit
             source:
               resource:
                 apiVersion: argoproj.io/v1alpha1
                 kind: Workflow
                 metadata:
                   generateName: deploy-
                 spec:
                   entrypoint: deploy
                   arguments:
                     parameters:
                       - name: service
                         value: placeholder
                       - name: approver
                         value: placeholder
                   templates:
                     - name: deploy
                       inputs:
                         parameters:
                           - name: service
                           - name: approver
                       container:
                         image: busybox
                         command: [echo]
                         args: ["deploying {{inputs.parameters.service}} to prod, approved by {{inputs.parameters.approver}}"]
             parameters:
               - src:
                   dependencyName: req
                   dataKey: body.service
                 dest: spec.arguments.parameters.0.value
               - src:
                   dependencyName: ok
                   dataKey: body.by
                 dest: spec.arguments.parameters.1.value
   ```

   ```bash
   kubectl apply -n argo-events -f gate-sensor.yaml
   kubectl get pods -n argo-events -l sensor-name=deploy-gate
   ```

   Wait until the Sensor pod is `Running`. In a third terminal, follow both Sensors' logs:

   ```bash
   kubectl logs -n argo-events -f -l 'sensor-name in (deploy-audit,deploy-gate)' --prefix --max-log-requests 4
   ```

## Step 4: Send events and watch

5. A request for `dev`:

   ```bash
   curl -sS -X POST -H 'Content-Type: application/json' -d '{"env":"dev","service":"cart"}' http://localhost:13000/request
   argo list -n argo-events
   ```

   `curl` prints `success`. In the logs, the audit Sensor logs the event (the line names the `audit-log` trigger and includes the event). The gate Sensor's log notes that the event didn't pass its filter, and `argo list` shows no `deploy-` workflow.

6. A request for `prod`:

   ```bash
   curl -sS -X POST -H 'Content-Type: application/json' -d '{"env":"prod","service":"payments"}' http://localhost:13000/request
   argo list -n argo-events
   ```

   The audit Sensor logs it again. The gate Sensor accepts it for `req`, but still no workflow: `ok` hasn't happened yet, so `req && ok` is false and the Sensor keeps waiting.

7. The approval:

   ```bash
   curl -sS -X POST -H 'Content-Type: application/json' -d '{"by":"lena"}' http://localhost:13000/approve
   sleep 5
   argo list -n argo-events
   argo wait -n argo-events @latest
   argo logs -n argo-events @latest
   ```

   A `deploy-...` workflow appears. When it has finished, its log reads `deploying payments to prod, approved by lena`: the trigger took `service` from the `req` event and `by` from the `ok` event. The audit Sensor didn't log the approval; it doesn't depend on it.

8. Send another approval alone:

   ```bash
   curl -sS -X POST -H 'Content-Type: application/json' -d '{"by":"omar"}' http://localhost:13000/approve
   sleep 5
   argo list -n argo-events
   ```

   No new workflow: once a trigger fires, the Sensor starts collecting its dependencies again, so it needs a fresh `prod` request too.

## Check your work

- The `dev` request was logged by `deploy-audit` and ignored by `deploy-gate`.
- The `prod` request alone started nothing. The approval then started one workflow whose log says `deploying payments to prod, approved by lena`.
- A second approval on its own started nothing.

## Clean up

Stop the port-forward and the log follow with Ctrl+C. These are the last Argo Events labs, so remove everything:

```bash
kubectl delete sensor deploy-gate deploy-audit -n argo-events
kubectl delete eventsource deploys -n argo-events
kubectl delete eventbus default -n argo-events
kubectl delete namespace argo-events
rm -f deploys-eventsource.yaml audit-sensor.yaml gate-sensor.yaml
```

The install manifest also created cluster-wide objects such as CRDs and ClusterRoles. To remove them too, run `kubectl delete -f https://raw.githubusercontent.com/argoproj/argo-events/stable/manifests/install.yaml --ignore-not-found`. If you're done with all the labs, delete the cluster with `kind delete cluster --name argo-lab`.

## Troubleshooting

- **`curl` fails with `Connection refused`.** The port-forward in the second terminal stopped, or the EventSource pod isn't `Running`. Check `kubectl get pods -n argo-events -l eventsource-name=deploys` and start the port-forward again.
- **The approval doesn't start a workflow.** Read the gate Sensor's log. A `forbidden` error means the `operate-workflow-sa` RBAC is missing (step 5 of the webhook lab). If the log shows no `req` event, the `prod` request didn't match the filter: the body must be JSON with `Content-Type: application/json`, and `env` must be exactly `prod`.
- **The workflow fails on `workflowtaskresults`.** The executor RBAC from step 6 of the webhook lab is missing in `argo-events`.
- **No logs appear in the third terminal.** Check the label selector: `kubectl get pods -n argo-events --show-labels | grep sensor-name`.
