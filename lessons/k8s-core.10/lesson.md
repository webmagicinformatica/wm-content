# Health checks: liveness, readiness and startup probes

Your database has a five-minute hiccup. When it comes back, every Pod of your API has restarted, twice, and the outage lasted far longer than the database's. The cause was a health check that asked the wrong question. Kubernetes has three kinds of health check, called **probes**, and each one asks a different question. Getting them right keeps traffic away from broken Pods; getting them wrong can cause the outage.

## Three probes, three questions

| Probe | The question | What happens when it fails |
|---|---|---|
| **Readiness** | Is this container ready for traffic now? | The Pod is **removed from Service endpoints**. It is **not restarted** |
| **Liveness** | Is this container stuck? | The kubelet **restarts the container** |
| **Startup** | Has a slow app finished starting? | Liveness and readiness wait until it succeeds; if it keeps failing, the container is restarted |

Think of a shop. Readiness is the open/closed sign on the door: a closed shop isn't broken, it just shouldn't get customers right now. Liveness is checking whether the shopkeeper has fainted: if so, someone has to step in.

Probes are run by the **kubelet** on the Pod's node, not by the Service or a load balancer. The Service only sees the result: whether the Pod is Ready.

## Probe types

- **httpGet**: an HTTP request to a path and port; a status from 200 to 399 is a success.
- **tcpSocket**: succeeds if a TCP connection can be opened on the port.
- **exec**: runs a command inside the container; exit code 0 is a success.
- **grpc**: calls the standard gRPC health checking service.

## Probe settings

| Setting | Meaning | Default |
|---|---|---|
| `initialDelaySeconds` | Wait before the first check | 0 |
| `periodSeconds` | How often to check | 10 |
| `timeoutSeconds` | How long one check may take | 1 |
| `failureThreshold` | Failures in a row before acting | 3 |
| `successThreshold` | Successes in a row to count as healthy again (must be 1 for liveness and startup) | 1 |

A startup probe allows `failureThreshold` × `periodSeconds` for the app to start. With 30 and 5, that's 150 seconds.

## Common mistakes that cause outages

- **A liveness probe that checks a database.** When the database has a problem, every Pod fails liveness and restarts at once. Restarting doesn't fix the database, and the restarts make the outage worse.
- **The same endpoint for liveness and readiness.** A Pod that should only be taken out of traffic gets restarted instead.
- **Timeouts too short under load.** A busy app answers slowly, fails the check, and is restarted just when it is needed most.
- **No startup probe for a slow start.** Liveness kills the app before it has finished starting, again and again.

## Good practice

- **Liveness**: a cheap endpoint that only checks the process itself is alive and responding. No calls to other services.
- **Readiness**: an endpoint that checks the app can really serve: it has loaded its configuration and can reach what it needs.
- **Startup**: for slow starters, with enough `failureThreshold` × `periodSeconds` to cover the slowest normal start.

## Worked example

```yaml
containers:
- name: api
  image: registry.example.com/team/api:1.4.2
  ports:
  - containerPort: 8080
  startupProbe:
    httpGet:
      path: /healthz
      port: 8080
    periodSeconds: 5
    failureThreshold: 30
  readinessProbe:
    httpGet:
      path: /readyz
      port: 8080
    periodSeconds: 5
  livenessProbe:
    httpGet:
      path: /healthz
      port: 8080
    periodSeconds: 10
    timeoutSeconds: 2
```

The startup probe gives the API up to 150 seconds to start. After that, readiness checks `/readyz` every five seconds and takes the Pod out of traffic when it fails. Liveness checks the cheap `/healthz` endpoint every ten seconds, with a two-second timeout, and restarts the container only after three failures in a row.

## Try it

You need a cluster and kubectl.

1. Save this as `web.yaml` and apply it with `kubectl apply -f web.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
  - name: web
    image: nginx:1.29
    readinessProbe:
      httpGet:
        path: /
        port: 80
      periodSeconds: 5
    livenessProbe:
      tcpSocket:
        port: 80
      periodSeconds: 10
```

2. Check that READY shows `1/1`: `kubectl get pod web`.
3. Make readiness fail: `kubectl exec web -- rm /usr/share/nginx/html/index.html`. nginx now answers `/` with 403.
4. After a few seconds, `kubectl get pod web` shows `0/1` READY but **0 restarts**. `kubectl describe pod web` shows `Readiness probe failed` events.
5. Fix it: `kubectl exec web -- sh -c 'echo ok > /usr/share/nginx/html/index.html'`, and watch READY return to `1/1`.
6. Clean up: `kubectl delete pod web`.

## Common mistakes

- Making liveness depend on databases or other services.
- Using one endpoint for both liveness and readiness.
- Keeping the 1-second default timeout for an endpoint that is slow under load.
- Leaving out a startup probe for an app that takes a long time to start.
- Expecting a readiness failure to restart the container. It only removes the Pod from traffic.

## Key terms

- **Probe**: a health check the kubelet runs against a container.
- **Readiness probe**: decides whether the Pod receives Service traffic.
- **Liveness probe**: decides whether the container is restarted.
- **Startup probe**: holds the other probes off until the app has started.
- **failureThreshold**: how many failures in a row before the kubelet acts.
