# Pods: the smallest unit you deploy

You have a container image and you want it running in a cluster. You can't hand Kubernetes a bare container. You hand it a **Pod**: a small wrapper around one or more containers that tells Kubernetes how to run them together. Every workload you will meet, from a Deployment to a Job, ends up as Pods, so it pays to know exactly what one is.

## What a Pod is

A **Pod** is a group of one or more containers that:

- **share one network namespace**: one IP address for the whole Pod, and the containers reach each other on `localhost`;
- **can share volumes**, so they can read and write the same files;
- are **scheduled together** onto one node, and started and stopped as a unit.

Think of a pea pod: the peas grow together, share the same shell and are picked together. Most Pods hold a single container. A second container is added only when it has to work closely with the first, such as a helper that ships its logs.

## The Pod manifest

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api
  labels:
    app: api
spec:
  containers:
  - name: api
    image: registry.example.com/team/api:1.4.2
    imagePullPolicy: IfNotPresent
    ports:
    - containerPort: 8080
    env:
    - name: LOG_LEVEL
      value: info
    command: ["python", "-m", "api"]
    args: ["--port", "8080"]
  imagePullSecrets:
  - name: registry-credentials
```

The fields that matter most:

| Field | What it does |
|---|---|
| `name` | The container's name within the Pod |
| `image` | The image to run |
| `ports` | Mainly documentation: lists the ports the container listens on. Leaving a port out doesn't block it |
| `env` | Environment variables for the process |
| `command` | Replaces the image's `ENTRYPOINT` |
| `args` | Replaces the image's `CMD` |
| `imagePullPolicy` | When the kubelet pulls the image |

## Image pull policy

- **IfNotPresent** is the default for an image with a tag such as `:1.4.2`: the kubelet pulls only if the node doesn't have it yet.
- **Always** is the default for `:latest` or for an image with no tag: the kubelet checks the registry every time a container starts.
- **Never** uses only images already on the node.

A **private registry** needs credentials. You store them in a Secret and list it under `imagePullSecrets`, as in the example above.

## Pods are ephemeral

Pods are meant to be replaced, not repaired. If the node a Pod runs on fails, a **bare Pod**, one you created directly, is **not recreated** anywhere. It is simply gone.

That's why you rarely create Pods yourself. **Controllers** create and replace them for you:

- **Deployment** for stateless apps,
- **StatefulSet** for apps that need stable names and storage,
- **DaemonSet** for one Pod per node,
- **Job** for work that runs to completion.

Each controller holds a Pod template and makes new Pods from it whenever one is missing.

A replaced Pod is a new Pod, with a **new IP address**. So clients should never connect to Pod IPs directly; they use a **Service**, which gives a stable name and address in front of a changing set of Pods.

## Static Pods

A **static Pod** is defined by a manifest file in a folder on a node, and run directly by that node's kubelet, without the API server deciding anything. This is how kubeadm runs the control plane itself: the API server, etcd, the scheduler and the controller manager are static Pods. The API server shows a read-only mirror of each one. Since v1.37, static Pods can't reference ConfigMaps or Secrets.

## Generation and observedGeneration

Each Pod has a `metadata.generation` that goes up when its spec changes, and the kubelet sets `status.observedGeneration` when it has acted on that version. Both are stable since v1.35. When the two numbers match, tools know the kubelet has seen the latest change.

## Worked example

Create the Pod above with `kubectl apply -f pod.yaml`. `kubectl get pod api -o wide` shows its IP and the node it landed on. Delete it with `kubectl delete pod api`, and it stays deleted: nothing brings it back. Now create the same container through a Deployment with `kubectl create deployment api --image=registry.example.com/team/api:1.4.2`, delete its Pod, and a new one appears within seconds, with a new name and a new IP.

## Try it

You need a cluster and kubectl. This uses a public image so it runs anywhere.

1. Save this as `hello.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hello
spec:
  containers:
  - name: hello
    image: busybox:1.36
    env:
    - name: GREETING
      value: hello from a Pod
    command: ["sh", "-c", "echo $GREETING; sleep 3600"]
```

2. Apply it: `kubectl apply -f hello.yaml`.
3. Check its IP and node: `kubectl get pod hello -o wide`.
4. Read the output: `kubectl logs hello`.
5. Compare the numbers: `kubectl get pod hello -o jsonpath='{.metadata.generation} {.status.observedGeneration}'`.
6. Delete it with `kubectl delete pod hello` and run `kubectl get pods`: it doesn't come back.
7. Clean up: nothing else was created, but if you tried the Deployment, run `kubectl delete deployment api`.

## Common mistakes

- Running production apps as bare Pods. Use a controller so failed Pods are replaced.
- Connecting to a Pod's IP. It changes when the Pod is replaced; use a Service.
- Putting unrelated apps in one Pod. They scale and restart together, which you rarely want.
- Using `:latest` and being surprised when different nodes run different builds.
- Expecting `ports` to open or block a port. It mainly documents it.

## Key terms

- **Pod**: one or more containers that share a network namespace and can share volumes, scheduled together.
- **Bare Pod**: a Pod created directly, with no controller to replace it.
- **imagePullPolicy**: when the kubelet pulls an image: IfNotPresent, Always or Never.
- **imagePullSecrets**: Secrets with registry credentials.
- **Static Pod**: a Pod run by a node's kubelet from a local file.
- **observedGeneration**: the spec version the kubelet has acted on.
