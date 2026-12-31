# Lab: Run a serverless service with Knative that scales to zero

**Goal:** install Knative Serving with the Kourier networking layer, deploy a Knative Service from one short manifest, watch it scale to zero when idle and wake on the next request, and split traffic between two revisions.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Argo CD and Argo Rollouts from the delivery labs should be removed (their clean-up steps), so Knative has room. Watch the lesson "Serverless on Kubernetes: Knative, functions and scale to zero" first.

## 1. Install Knative Serving and Kourier

1. Install the Serving CRDs and core components, pinned to Knative v1.24.2, as the Knative YAML install guide shows:

   ```bash
   kubectl apply -f https://github.com/knative/serving/releases/download/knative-v1.24.2/serving-crds.yaml
   kubectl apply -f https://github.com/knative/serving/releases/download/knative-v1.24.2/serving-core.yaml
   kubectl wait --for=condition=Ready pods --all -n knative-serving --timeout=300s
   ```

   Wait for the Pods before the next step: Knative's webhook checks changes to its ConfigMaps, so it must be running.

2. Install Kourier, the lightweight ingress Knative uses here, and tell Knative to use it. Then set a domain so services get predictable host names (with no real DNS, you send the host name in a header):

   ```bash
   kubectl apply -f https://github.com/knative-extensions/net-kourier/releases/download/knative-v1.24.2/kourier.yaml
   kubectl patch configmap/config-network --namespace knative-serving --type merge \
     --patch '{"data":{"ingress-class":"kourier.ingress.networking.knative.dev"}}'
   kubectl patch configmap/config-domain --namespace knative-serving --type merge \
     --patch '{"data":{"example.com":""}}'
   kubectl wait --for=condition=Ready pods --all -n knative-serving --timeout=300s
   kubectl wait --for=condition=Ready pods --all -n kourier-system --timeout=300s
   kubectl get pods -n knative-serving
   ```

   You see `activator`, `autoscaler`, `controller`, `webhook` and `net-kourier-controller` running in `knative-serving`, and the Kourier gateway in `kourier-system`.
3. Forward a local port to Kourier in the background:

   ```bash
   kubectl -n kourier-system port-forward service/kourier 8081:80 > /tmp/pf-kourier.log 2>&1 &
   ```

## 2. A Knative Service

4. Deploy the Knative sample app. One short manifest replaces a Deployment, a Service, an autoscaler and a route:

   ```bash
   cat > hello-ksvc.yaml <<'YAML'
   apiVersion: serving.knative.dev/v1
   kind: Service
   metadata:
     name: hello
   spec:
     template:
       spec:
         containers:
           - image: ghcr.io/knative/helloworld-go:latest
             ports:
               - containerPort: 8080
             env:
               - name: TARGET
                 value: "KCNA"
   YAML
   kubectl apply -f hello-ksvc.yaml
   kubectl wait ksvc/hello --for=condition=Ready --timeout=180s
   kubectl get ksvc,revision,route
   ```

   The Knative Service `hello` is `READY True` with the URL `http://hello.kcna.example.com`; Knative made the revision `hello-00001` and a route.
5. Call it through Kourier with the host name:

   ```bash
   curl -s -H 'Host: hello.kcna.example.com' localhost:8081
   ```

   It prints `Hello KCNA!`.

## 3. Scale to zero and back

6. Watch the Pods while nothing calls the service:

   ```bash
   kubectl get pods -l serving.knative.dev/service=hello -w
   ```

   After about a minute to a minute and a half with no requests, the Pod goes to `Terminating` and disappears. Press **Ctrl+C**. `kubectl get pods -l serving.knative.dev/service=hello` now shows no Pods: the service costs nothing while idle.
7. Call it again and time it:

   ```bash
   time curl -s -H 'Host: hello.kcna.example.com' localhost:8081
   kubectl get pods -l serving.knative.dev/service=hello
   ```

   The answer still comes, but takes a second or more: the activator held the request while a new Pod started. That delay is the **cold start**, the price of scaling to zero. One Pod is running again.

## 4. Two revisions and a traffic split

8. Change the configuration and split traffic 50/50 between the old and new revision:

   ```bash
   cat > hello-ksvc-v2.yaml <<'YAML'
   apiVersion: serving.knative.dev/v1
   kind: Service
   metadata:
     name: hello
   spec:
     template:
       metadata:
         name: hello-v2
       spec:
         containers:
           - image: ghcr.io/knative/helloworld-go:latest
             ports:
               - containerPort: 8080
             env:
               - name: TARGET
                 value: "Knative v2"
     traffic:
       - revisionName: hello-00001
         percent: 50
       - revisionName: hello-v2
         percent: 50
   YAML
   kubectl apply -f hello-ksvc-v2.yaml
   kubectl wait ksvc/hello --for=condition=Ready --timeout=180s
   for i in $(seq 10); do curl -s -H 'Host: hello.kcna.example.com' localhost:8081; done | sort | uniq -c
   ```

   You see about five `Hello KCNA!` and five `Hello Knative v2!`. Every change to the template makes a new, immutable revision, and the route decides which revisions get traffic.

## Check your work

- `kubectl get ksvc hello` shows `READY True`.
- With no traffic, the `hello` Pods went to zero, and the next request started one.
- The ten requests were split between the two revisions.

## Clean up

Knative is large, so remove it:

```bash
kill %1 2>/dev/null
kubectl delete ksvc hello
kubectl delete -f https://github.com/knative-extensions/net-kourier/releases/download/knative-v1.24.2/kourier.yaml
kubectl delete -f https://github.com/knative/serving/releases/download/knative-v1.24.2/serving-core.yaml --ignore-not-found
kubectl delete -f https://github.com/knative/serving/releases/download/knative-v1.24.2/serving-crds.yaml --ignore-not-found
```

Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **Pods in `knative-serving` stay `Pending`.** The Codespace is short of CPU. Check `kubectl describe pod -n knative-serving <name> | tail -5` for `Insufficient cpu`, remove leftovers from earlier labs (`kubectl get pods -A`), or scale `web` down with `kubectl scale deploy web --replicas=1` for this lab.
- **`curl` returns `404` or nothing.** The host name must be exactly `hello.kcna.example.com` (service, namespace, domain). Check `kubectl get ksvc hello` for the URL and that the port-forward is running (`cat /tmp/pf-kourier.log`).
- **A patch or apply fails with `failed calling webhook` or `connection refused`.** The `webhook` Pod wasn't ready yet. Wait a minute and apply again.
- **The Pod never scales to zero.** Something keeps calling it, or a request is still open. Wait two minutes without sending requests.
