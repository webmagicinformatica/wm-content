# Lab: Trace requests across microservices with OpenTelemetry and Jaeger

**Goal:** run Jaeger and a small microservices demo (HotROD) that sends OpenTelemetry traces to it, follow one request across its services, find the slow span, then delete the cluster: this is the last lab that uses it.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "Distributed tracing and OpenTelemetry in one picture" and "Telemetry on Kubernetes" first.

## 1. Run Jaeger and HotROD

1. Write a Deployment and Service for Jaeger (all-in-one, which holds traces in memory) and for HotROD. HotROD is the Jaeger project's demo: a ride-booking app whose `frontend`, `customer`, `driver` and `route` services each create spans. The `OTEL_EXPORTER_OTLP_ENDPOINT` variable tells its OpenTelemetry SDK where to send them, over OTLP/HTTP on port 4318:

   ```bash
   cat > tracing.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: jaeger
   spec:
     selector:
       matchLabels:
         app: jaeger
     template:
       metadata:
         labels:
           app: jaeger
       spec:
         containers:
           - name: jaeger
             image: cr.jaegertracing.io/jaegertracing/jaeger:2.23.0
             ports:
               - containerPort: 16686
               - containerPort: 4317
               - containerPort: 4318
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: jaeger
   spec:
     selector:
       app: jaeger
     ports:
       - name: ui
         port: 16686
       - name: otlp-grpc
         port: 4317
       - name: otlp-http
         port: 4318
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: hotrod
   spec:
     selector:
       matchLabels:
         app: hotrod
     template:
       metadata:
         labels:
           app: hotrod
       spec:
         containers:
           - name: hotrod
             image: jaegertracing/example-hotrod:latest
             args: ["all"]
             env:
               - name: OTEL_EXPORTER_OTLP_ENDPOINT
                 value: http://jaeger:4318
             ports:
               - containerPort: 8080
   YAML
   kubectl apply -f tracing.yaml
   kubectl rollout status deployment/jaeger
   kubectl rollout status deployment/hotrod
   ```

   Both roll out. The Jaeger project's own HotROD example uses the `latest` tag, as here.
2. Forward ports to both, in the background:

   ```bash
   kubectl port-forward deployment/hotrod 8080:8080 > /tmp/pf-hotrod.log 2>&1 &
   kubectl port-forward service/jaeger 16686:16686 > /tmp/pf-jaeger.log 2>&1 &
   ```

## 2. Make some requests

3. In the Codespace's **Ports** tab, open port 8080 in the browser. HotROD shows four customer buttons. Select each one a few times; every click books a ride and shows the car's arrival time and the request's latency.

## 3. Follow a trace

4. Open port 16686 (the Jaeger UI). Under **Search**, choose the service `frontend` and select **Find Traces**. Each result is one click: a trace with its total duration and number of spans.
5. Open the slowest trace. The timeline shows every span, nested by parent and child, across services such as `frontend`, `customer`, `mysql`, `driver`, `redis` and `route`. Look for:
   - the `mysql` span under `customer`, often the single longest span;
   - many `redis` calls one after another under `driver`, and `route` calls that run partly in parallel.
   Select a span to see its tags (attributes) and logs. All spans share one **trace ID**, which the SDK passes from service to service in the `traceparent` header (the W3C Trace Context standard).
6. Compare with metrics and logs: metrics told you *that* something is slow (as in the Prometheus lab), a trace tells you *where*, and logs tell you *why*. OpenTelemetry gives one standard SDK and wire format (OTLP) for all three, so you can switch back ends such as Jaeger without changing the app.

## Check your work

- Jaeger's Search lists traces for the `frontend` service.
- You opened one trace and named its longest span and its service.

## Clean up

This is the last lab that uses the cluster, so remove everything:

```bash
kill %1 %2 2>/dev/null
kind delete cluster --name kcna
kind get clusters
```

`kind get clusters` prints `No kind clusters found.` Then stop or delete the Codespace: on github.com/codespaces, select **...** next to it and choose **Stop codespace**, or **Delete** if you don't need the files. A stopped Codespace still uses storage from your free allowance until you delete it. The last lab of the course needs only a browser.

## Troubleshooting

- **No `frontend` service in Jaeger.** Click a few more customer buttons and refresh Jaeger. Check `kubectl logs deploy/hotrod | grep -i -E 'otlp|export' | tail` for export errors; the endpoint must be `http://jaeger:4318`.
- **Port 8080 is busy.** Another port-forward from an earlier lab is still running. Run `pkill -f port-forward` and start the two port-forwards again.
- **`hotrod` shows `ImagePullBackOff`.** Docker Hub rate-limited the pull. Wait a few minutes; the kubelet retries.
