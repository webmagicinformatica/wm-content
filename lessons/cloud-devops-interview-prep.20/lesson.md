# Containers and Kubernetes questions: pods, services, probes and rollouts

"Your pod shows CrashLoopBackOff. What does that mean, and what would you check?" Or a simpler opener: "Why don't you create pods directly?" Container and Kubernetes questions follow a clear pattern: the objects, how traffic reaches them, how they are kept healthy, how new versions roll out, and what the common error states mean. Prepare each layer and you can handle most of them.

## Containers vs virtual machines

- A **virtual machine** runs a full guest operating system on a hypervisor. Strong isolation, but heavier and slower to start.
- A **container** is a process (or group of processes) that shares the host's kernel. Linux namespaces isolate what it can see, and cgroups limit what it can use. It is lighter and starts faster, but the isolation boundary is weaker than a VM's.
- An **image** is built from read-only **layers**. In a Dockerfile, instructions such as `RUN` and `COPY` each add a layer. Layers are cached and shared, which is why you copy `requirements.txt` and install it before copying the code.
- A **registry** stores images by name and tag, such as `ghcr.io/my-org/devops-portfolio-app:v1.0.0` on GitHub Container Registry. Tags can be moved to another image; a digest (`@sha256:...`) always points to the same image.

## Pods, ReplicaSets and Deployments

- A **pod** is the smallest unit Kubernetes runs: one or more containers that share an IP address and storage volumes.
- A **ReplicaSet** keeps a set number of identical pods running and replaces any that disappear.
- A **Deployment** manages ReplicaSets for you and adds rolling updates and rollbacks. It is what you normally create.

Why not create pods directly? A bare pod isn't replaced if it is deleted or its node fails, and you can't roll it out or back. Let a Deployment own your pods.

## Services and ingress

Pods come and go, and their IP addresses change. A **Service** gives a set of pods one stable name and virtual IP, and picks its pods by **labels**.

| Type | Reachable from | Notes |
|---|---|---|
| ClusterIP | Inside the cluster only | The default |
| NodePort | A port on every node | Default range 30000 to 32767 |
| LoadBalancer | Outside, through a cloud load balancer | The cloud provider creates the load balancer |

An **Ingress** routes HTTP and HTTPS traffic to Services by host name and path. It needs an **ingress controller** running in the cluster. The newer **Gateway API** does the same job with more options; mention it if the team uses it.

## ConfigMaps, Secrets, requests and limits

- A **ConfigMap** holds non-secret settings, passed in as environment variables or files.
- A **Secret** holds sensitive values. By default they are only base64-encoded, which is not encryption, so restrict who can read them, turn on encryption at rest, or use an external secrets manager.
- **Requests** tell the scheduler how much CPU and memory to reserve when it places a pod.
- **Limits** cap usage. A container over its CPU limit is slowed down (throttled); a container over its memory limit is killed and shows **OOMKilled**.

## Probes

| Probe | Question it asks | When it fails |
|---|---|---|
| Readiness | Can this pod take traffic? | The pod is removed from the Service's endpoints; it is not restarted |
| Liveness | Is the container still working? | The kubelet restarts the container |
| Startup | Has the app finished starting? | Liveness and readiness checks wait until it succeeds; if it never does, the container is restarted |

Depth point: keep liveness checks simple. If the liveness probe checks the database, a database outage restarts every pod and makes things worse.

## Worked example: the portfolio app on Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: ghcr.io/my-org/devops-portfolio-app:v1.0.0
          ports:
            - containerPort: 8000
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {memory: 256Mi}
          readinessProbe:
            httpGet: {path: /healthz, port: 8000}
          livenessProbe:
            httpGet: {path: /healthz, port: 8000}
            initialDelaySeconds: 5
```

The app is tiny, so one `/healthz` endpoint serves both probes. In a bigger app, readiness might also check that dependencies are reachable, while liveness stays a cheap "am I alive" check.

## Rolling updates and rollbacks

Changing the Deployment's image starts a rolling update: a new ReplicaSet scales up while the old one scales down, a few pods at a time. `maxSurge` and `maxUnavailable` set the pace; both default to 25%. New pods must pass readiness before old ones are removed.

```bash
kubectl set image deployment/web web=ghcr.io/my-org/devops-portfolio-app:v1.1.0
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
```

`rollout undo` returns to the previous revision; add `--to-revision=N` to pick an older one.

## Common states to explain

| State | Meaning | Usual causes |
|---|---|---|
| Pending | Not scheduled yet | Not enough CPU or memory on any node, taints or node selectors, an unbound volume claim |
| ImagePullBackOff | The image can't be pulled | Wrong name or tag, missing registry credentials |
| CrashLoopBackOff | The container keeps exiting; Kubernetes waits longer between restarts | App error at start, missing config or secret, failing liveness probe, wrong command |
| OOMKilled | Killed for going over its memory limit | Limit too low, or a memory leak |

Start with `kubectl describe pod <name>` (the events at the bottom tell most of the story) and `kubectl logs <name> --previous` for a container that crashed.

## Try it

1. In your `career-kit` repository, create `notes/kubernetes.md`.
2. Copy the Deployment above and write one line beside each section saying what it does.
3. Write a two-sentence answer for each of the four states in the table.
4. Say the readiness vs liveness answer out loud in under a minute.

## Common mistakes

- Saying containers are "lightweight VMs" without mentioning the shared kernel.
- Mixing up readiness and liveness, or saying a failed readiness probe restarts the pod.
- Calling Secrets encrypted by default.
- Explaining CrashLoopBackOff as one cause instead of a symptom with several causes.
- Fixing a bad release by editing pods by hand instead of `kubectl rollout undo`.

## Key terms

- **Pod:** one or more containers sharing a network address and volumes.
- **Deployment:** manages ReplicaSets, rolling updates and rollbacks.
- **Service:** a stable address for a set of pods chosen by labels.
- **Probe:** a check the kubelet runs against a container.
- **Requests and limits:** reserved resources and the maximum allowed.
- **Rolling update:** replacing pods a few at a time with no full outage.
