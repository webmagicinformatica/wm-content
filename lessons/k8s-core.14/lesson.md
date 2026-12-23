# DaemonSets: one Pod on every node

Your cluster needs a log collector on every node, because each node writes its own container logs to its own disk. You could run a Deployment with one replica per node, but the scheduler might put two on one node and none on another, and when a new node joins, nobody adds a collector for it. A **DaemonSet** solves exactly this: one copy of a Pod on every eligible node, added automatically when a node joins and removed when it leaves.

Think of a smoke detector: every room gets exactly one, and a new room gets one automatically.

## How a DaemonSet works

A DaemonSet has a selector and a Pod template, like a Deployment, but **no replica count**. The number of Pods comes from the number of eligible nodes:

- A node joins: the DaemonSet controller creates a Pod for it.
- A node is removed: its Pod is garbage collected.
- You delete one of the Pods: a replacement is created on the same node.

The controller pins each Pod to its node with node affinity, and the normal scheduler binds it. DaemonSet Pods also get some tolerations automatically, for example for `not-ready` and `unreachable` nodes, so an agent keeps running when its node has trouble.

## Typical uses

DaemonSets run **node-level agents**, software that has to be on each machine:

- **Log collectors** that read container logs from the node's disk.
- **Monitoring agents** that report node CPU, memory and disk, such as the Prometheus node exporter.
- **Network and storage plugins**: CNI plugins and CSI node drivers usually run as DaemonSets.
- **kube-proxy** itself runs as a DaemonSet in many clusters.

Run `kubectl get ds -A` on any cluster and you'll usually find a few already, mostly in `kube-system`.

## Choosing the nodes

By default a DaemonSet runs on every node that its Pods can be scheduled on. To narrow or widen that:

- **nodeSelector** or **node affinity** in the template limits the Pods to nodes with given labels, for example `disktype: ssd` or only Linux nodes with `kubernetes.io/os: linux`.
- **Tolerations** let the Pods onto **tainted** nodes. Control plane nodes usually carry the taint `node-role.kubernetes.io/control-plane:NoSchedule`, so a log collector that should also run there needs a toleration for it.

## Updates

`updateStrategy` decides what happens when you change the template:

| Strategy | What happens |
|---|---|
| **RollingUpdate** (default) | Pods are replaced node by node. `maxUnavailable` (default 1) is how many nodes may be without a ready agent at once; `maxSurge` (default 0) lets a new Pod start on a node before the old one stops |
| **OnDelete** | Nothing happens until you delete a Pod yourself; its replacement uses the new template |

A rolling update replaces agents everywhere, so set resource requests and a readiness probe, and test the new version on a few nodes first if the agent is critical.

## Host access, carefully

Agents often need more access than an app: a **hostPath** volume to read `/var/log`, the host network, or extra Linux capabilities. Each of these weakens the isolation between the Pod and its node. Give the agent only what it needs: mount paths read-only, avoid privileged mode unless the agent can't work without it, and expect namespaces with strict Pod Security settings to reject such Pods. Agents of this kind usually live in their own namespace with its own rules.

## Worked example

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: node-agent
spec:
  selector:
    matchLabels:
      app: node-agent
  updateStrategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
  template:
    metadata:
      labels:
        app: node-agent
    spec:
      tolerations:
      - key: node-role.kubernetes.io/control-plane
        operator: Exists
        effect: NoSchedule
      containers:
      - name: agent
        image: busybox:1.37
        command: ["sh", "-c", "while true; do ls /host/var/log | wc -l; sleep 60; done"]
        resources:
          requests:
            cpu: 10m
            memory: 16Mi
          limits:
            memory: 32Mi
        volumeMounts:
        - name: varlog
          mountPath: /host/var/log
          readOnly: true
      volumes:
      - name: varlog
        hostPath:
          path: /var/log
          type: Directory
```

This stand-in agent counts the files in the node's `/var/log` every minute. The toleration lets it run on the control plane node as well, and the hostPath mount is read-only.

## Reading the status

```bash
kubectl get ds node-agent
kubectl get pods -l app=node-agent -o wide
```

`kubectl get ds` shows **DESIRED** (eligible nodes), **CURRENT** (Pods created), **READY**, **UP-TO-DATE** (on the latest template) and **AVAILABLE**. If DESIRED is lower than your node count, a taint or a node selector is excluding some nodes. `-o wide` on the Pods shows one per node.

## Try it

You need a cluster with more than one node, for example a multi-node kind cluster, and kubectl.

1. Save the worked example as `node-agent.yaml` and apply it to the `default` namespace.
2. Run `kubectl get ds node-agent` and compare DESIRED with `kubectl get nodes`. With the toleration, every node is included.
3. Run `kubectl get pods -l app=node-agent -o wide`: one Pod per node, each on a different node.
4. Read one agent's output: `kubectl logs <pod-name>`.
5. Remove the toleration from the file, apply it again, and watch the control plane Pod go: DESIRED drops by one.
6. Clean up: `kubectl delete ds node-agent`.

## Common mistakes

- Using a Deployment for a per-node agent, so some nodes get none and new nodes are missed.
- Forgetting the toleration, then wondering why control plane or dedicated nodes have no agent.
- Giving an agent privileged mode or a writable hostPath when read-only access would do.
- No resource requests, so the agent competes with apps on every node at once.

## Key terms

- **DaemonSet**: a controller that runs one Pod on each eligible node.
- **Node-level agent**: software that must run on every machine, such as a log collector.
- **Toleration**: lets a Pod run on a node with a matching taint.
- **hostPath**: a volume that mounts a directory from the node.
- **OnDelete**: an update strategy that waits for you to delete each Pod.
