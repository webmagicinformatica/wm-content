# ReplicaSets and Deployments: keeping the right number of Pods running

You start one Pod by hand, and it runs well. Then its node is restarted, and the Pod is simply gone. Nothing brings it back, because nothing was told to. A bare Pod is a single attempt. To keep an app running, you tell Kubernetes how many copies you want and let a controller keep that number true. For most apps, that controller is a **Deployment**.

Think of a shift manager who must always keep five cashiers on the tills. When one goes home, the manager calls in a replacement. Nobody has to ask.

## ReplicaSets: a count and a selector

A **ReplicaSet** has three parts: a number of replicas, a label **selector**, and a Pod **template**. Its controller counts the running Pods that match the selector. If there are too few, it creates new ones from the template. If there are too many, it deletes some.

That loop is all a ReplicaSet does. It has no idea of versions, so it can't move you from one image to another. That is why you rarely create a ReplicaSet directly. You create a Deployment, and it creates the ReplicaSets for you.

## Deployments manage ReplicaSets

A Deployment adds versions on top. For every version of the Pod template, it keeps one ReplicaSet:

- When you change the template, for example a new image, the Deployment creates a **new ReplicaSet** and gradually moves Pods from the old one to the new one. That is a rollout.
- The old ReplicaSet is kept, scaled to zero, so the Deployment can **roll back** by scaling it up again. By default the last 10 are kept (`revisionHistoryLimit`).
- Each ReplicaSet's name is the Deployment's name plus a hash of the template, for example `web-6d4b8c7f9d`, and its Pods get one more random suffix.

## The Deployment manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels:
    app: web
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
        image: nginx:1.29
        ports:
        - containerPort: 80
```

- `replicas`: how many Pods you want. It defaults to 1.
- `selector`: which Pods belong to this Deployment. It **must match the labels in the template**, or the API server rejects the manifest. It **can't be changed** after creation; to change it, you create a new Deployment.
- `template`: a Pod spec with its own metadata. Every Pod is created from it.

## Owner references and garbage collection

Each object records who owns it in `metadata.ownerReferences`. A Pod is owned by a ReplicaSet, and the ReplicaSet is owned by the Deployment. You can check it:

```bash
kubectl get pod <pod-name> -o jsonpath='{.metadata.ownerReferences[0].kind}'
```

The **garbage collector** follows these links. When you delete the Deployment, its ReplicaSets are deleted, and then their Pods. You don't clean up the pieces yourself. (`kubectl delete deployment web --cascade=orphan` leaves the dependents behind, which you rarely want.)

## Scaling

Change the number of replicas in either of two ways:

```bash
kubectl scale deployment web --replicas=5
```

or edit `replicas` in the manifest and apply it again. If you manage manifests in Git, prefer the second, so the file stays the source of truth. A HorizontalPodAutoscaler can also change the count for you, based on load. Scaling changes only the count; it doesn't create a new ReplicaSet.

## Self-healing

Delete one Pod, and the ReplicaSet sees one too few and creates a replacement within seconds. The same loop handles bigger failures. When a node stops responding, its Pods are evicted after a timeout (five minutes by default), and the ReplicaSet creates replacements on healthy nodes.

So, you never repair Pods one by one. You state the count and the controller keeps it.

## When to use a Deployment

Deployments are for **stateless** apps: web front ends, APIs and workers where any Pod can serve any request, and Pods can be replaced in any order. Replacement Pods get new names and new IP addresses. When Pods need a stable identity or their own disk, use a StatefulSet instead.

## Try it

You need a cluster and kubectl.

1. Save the manifest above as `web.yaml` and run `kubectl apply -f web.yaml`.
2. Run `kubectl get deployment,replicaset,pod -l app=web`. You see one Deployment, one ReplicaSet and three Pods whose names start with the ReplicaSet's name.
3. Delete one Pod: `kubectl delete pod <one-pod-name>`. Run `kubectl get pods -l app=web` again: a new Pod with a new name has already replaced it.
4. Scale up with `kubectl scale deployment web --replicas=5` and watch two more Pods start. The ReplicaSet is still the same one.
5. Clean up: `kubectl delete deployment web`. The ReplicaSet and all the Pods go with it.

## Common mistakes

- A selector that doesn't match the template labels: the manifest is rejected.
- Trying to change the selector of an existing Deployment: it's immutable.
- Scaling with `kubectl scale` while a GitOps tool or a pipeline applies the manifest: the next apply resets the count.
- Running stateful software, such as a database with its own disk, as a plain Deployment.
- Creating ReplicaSets or bare Pods by hand for an app that should stay up.

## Key terms

- **ReplicaSet**: keeps a set number of Pods matching its selector running.
- **Deployment**: manages ReplicaSets, one per version of the Pod template.
- **Selector**: the labels that decide which Pods belong to a controller.
- **Owner reference**: a link from an object to the object that owns it.
- **Garbage collection**: deleting dependents when their owner is deleted.
- **Stateless**: any copy can serve any request and none keeps data of its own.
