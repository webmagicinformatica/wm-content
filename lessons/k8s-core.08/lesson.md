# Multi-container Pods: init containers and sidecar containers

Your app needs a database migration to finish before it starts. It also writes logs to a file, and something has to ship that file to your log store for as long as the app runs. You could build all of that into the app's image, but then every image carries tools it doesn't need. Kubernetes gives you two cleaner options: **init containers** for setup that runs first, and **sidecar containers** for helpers that run alongside.

## Init containers: setup before the show

**Init containers** are listed under `initContainers` in the Pod spec. They:

- **run to completion**, one after another, in the order listed;
- must all **succeed before the app containers start**.

Typical uses:

- **wait for a dependency**, such as a database's Service name resolving;
- **run a migration** before the new version starts;
- **fetch configuration** or files into a shared volume;
- **set file permissions** on a volume.

If an init container fails, the kubelet restarts it according to the Pod's restart policy, and the Pod stays in an **Init** status. `kubectl get pods` shows it as `Init:0/2` (none of two finished), `Init:Error` or `Init:CrashLoopBackOff`. The app containers don't start until every init container has succeeded.

## Sidecar containers: helpers that stay

A **sidecar container** runs beside the app for the Pod's whole life. Native sidecars are **stable since v1.33**, and you declare one in an unusual place: as an entry in **`initContainers` with `restartPolicy: Always`**.

That one setting changes its behaviour:

- it **starts before** the app containers, in its place in the init order, but doesn't have to finish;
- it **keeps running** beside them, and is restarted if it stops;
- it **stops after** the app containers when the Pod shuts down, so it can ship the last log lines;
- in a **Job**, it **doesn't block completion**: the Job finishes when the main container does.

Think of a show. Init containers are the stage crew who set up before the curtain rises. A sidecar is the sound engineer who stays for the whole performance.

## Common sidecars and patterns

Common sidecars:

- **log shippers** that read log files and send them on;
- **proxies**, as in a service mesh;
- **config reloaders** that watch for changes;
- **adapters** that expose an app's metrics in a standard format.

Three named patterns describe what the helper does:

| Pattern | What the helper does |
|---|---|
| Sidecar | Extends the app, such as shipping its logs |
| Ambassador | Proxies the app's outbound connections, such as to a database |
| Adapter | Reshapes the app's output, such as converting metrics |

## What containers in a Pod share

All containers in a Pod share the **network**: one IP, and they reach each other on `localhost`. They can also share an **emptyDir volume**, a scratch folder created with the Pod. That's how a log shipper reads the file the app writes.

Keep **one main concern per container**, and don't put two unrelated apps in one Pod. They would scale, restart and be scheduled together, which you rarely want.

## Worked example: setup, app and log shipper

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  initContainers:
  - name: prepare
    image: busybox:1.37
    command: ["sh", "-c", "echo started > /var/log/app/app.log"]
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  - name: log-shipper
    image: busybox:1.37
    restartPolicy: Always
    command: ["sh", "-c", "tail -F /var/log/app/app.log"]
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  containers:
  - name: app
    image: busybox:1.37
    command: ["sh", "-c", "while true; do date >> /var/log/app/app.log; sleep 5; done"]
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  volumes:
  - name: logs
    emptyDir: {}
```

1. `prepare` runs first, creates the log file and exits.
2. `log-shipper` starts next. Because of `restartPolicy: Always`, it is a sidecar: it keeps running and tails the file. A real shipper would send the lines to a log store.
3. `app` starts last and appends a line every five seconds to the shared `emptyDir`.

## Try it

You need a cluster and kubectl.

1. Save the manifest above as `web.yaml` and apply it: `kubectl apply -f web.yaml`.
2. Watch it start: `kubectl get pod web -w`. You may see `Init:0/2` and `PodInitializing` before `Running`. Press Ctrl+C.
3. Read the init container's output: `kubectl logs web -c prepare` (empty: it wrote to the file).
4. Read the sidecar: `kubectl logs web -c log-shipper -f`. New dates appear every five seconds. Press Ctrl+C.
5. See the containers in order: `kubectl describe pod web`, under **Init Containers** and **Containers**.
6. Clean up: `kubectl delete pod web`.

## Common mistakes

- Declaring a sidecar under `containers`. It then has no start-before and stop-after ordering, and in a Job it can keep the Job from ever finishing.
- Forgetting `restartPolicy: Always` on a sidecar in `initContainers`. It becomes an ordinary init container, and the app waits forever for it to finish.
- An init container that waits for a dependency with no end, so the Pod sits in `Init` with no clear error.
- Packing unrelated apps into one Pod.

## Key terms

- **Init container**: a container that runs to completion before the app containers start.
- **Sidecar container**: a helper in `initContainers` with `restartPolicy: Always` that runs beside the app.
- **Ambassador**: a helper that proxies the app's outbound connections.
- **Adapter**: a helper that reshapes the app's output.
- **emptyDir**: a scratch volume created with the Pod and shared by its containers.
