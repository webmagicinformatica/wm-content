# Troubleshooting workloads: Pending, CrashLoopBackOff, ImagePullBackOff and Services with no endpoints

You deploy a new version and the page returns errors. A colleague starts changing settings at random: more memory, a different image tag, a restart. Sometimes that works, but nobody learns why, and the next problem takes just as long. Most workload failures fall into a handful of patterns, and a fixed method finds them quickly.

Work like a doctor: symptoms first (`get`), then the patient's chart (`describe`), then tests (`logs`, `debug`), and only then the treatment.

## The method

1. **Symptom**: what exactly fails, and for whom? One Pod, all Pods, one route?
2. **`kubectl get pods`**: the STATUS column, READY, RESTARTS and AGE. Add `-o wide` for the node.
3. **`kubectl describe pod <name>`**: the container state, the last state with its exit code, and the **Events** at the bottom. Or `kubectl events --for pod/<name>`.
4. **`kubectl logs <name>`**, and **`--previous`** if the container has restarted.
5. **Dependencies**: the Service and its endpoints, DNS, ConfigMaps and Secrets, volumes, NetworkPolicies.

Write down what you find and what you change.

## Pending: the Pod can't be placed

A Pending Pod has not been scheduled, or is waiting for something before it can start. Look for a **FailedScheduling** event. It says how many nodes failed each check, for example:

```text
0/3 nodes are available: 1 node(s) had untolerated taint {node-role.kubernetes.io/control-plane: }, 2 Insufficient memory.
```

| Cause | Fix |
|---|---|
| Not enough CPU or memory for the requests | Lower the requests, or add nodes |
| A nodeSelector or affinity no node matches | Fix the labels or the rule |
| Taints with no matching toleration | Add the toleration, or use other nodes |
| A PersistentVolumeClaim that isn't bound | Check the StorageClass and `kubectl describe pvc` |

A used-up ResourceQuota is different: the Pod is never created, so look for the error in the ReplicaSet's events, not on a Pod.

## Waiting: the container can't start

**ErrImagePull** and **ImagePullBackOff** mean the node couldn't pull the image. The cause is almost always a wrong name or tag, a private registry without `imagePullSecrets`, or the registry's rate limits. The event shows the registry's error message.

**CreateContainerConfigError** means the Pod refers to a ConfigMap or Secret, or a key in one, that doesn't exist. The event says which, such as `couldn't find key DB_PASSWORD in Secret default/db`. Create the key, or fix the reference.

## CrashLoopBackOff: the container keeps exiting

The container starts, exits, and the kubelet restarts it with a growing delay. Read the **previous** container's log and its **exit code** in `describe`:

| Exit code | Usually means |
|---|---|
| 1 | The app failed: a missing setting, a bad config file, a database it can't reach |
| 137 | Killed with SIGKILL; with reason OOMKilled, the memory limit is too low |
| 143 | Stopped with SIGTERM, for example by a failing liveness probe |

Other common causes: a wrong `command` or `args`, or a liveness probe that starts before the app is ready.

## Running, but not reachable

The Pods look fine, but requests fail. Check the chain from the client to the Pod:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
kubectl get service web -o jsonpath='{.spec.selector}'
kubectl get pods -l app=web --show-labels
```

- **No endpoints**: the Service's selector doesn't match the Pods' labels, or the Pods aren't **Ready** (check the readiness probe).
- **Endpoints, but connections fail**: `targetPort` doesn't match the port the container listens on.
- **Works from one namespace, not another**: use the full name, such as `web.shop.svc.cluster.local`, or check DNS.
- **Timeouts only from some Pods**: a **NetworkPolicy** may be blocking them.

## kubectl debug

Many production images have no shell. `kubectl debug` gives you tools without changing the image:

```bash
# an ephemeral container in the running Pod, sharing the app container's processes
kubectl debug -it web-7d9c6b5f4-x2klm --image=busybox:1.37 --target=web

# a copy of the Pod that runs a shell instead of the app
kubectl debug web-7d9c6b5f4-x2klm -it --copy-to=web-debug --container=web -- sh

# a Pod on a node, with the node's filesystem at /host
kubectl debug node/worker-1 -it --image=busybox:1.37
```

An **ephemeral container** is added to a running Pod and can't be removed; it goes away when the Pod is deleted. `--target` puts it in the same process namespace as the named container, so you can see its processes. `--profile` chooses the security settings (`general`, `baseline`, `restricted`, `netadmin`, `sysadmin`); in a namespace that enforces the restricted Pod Security level, use `--profile=restricted`.

## Clean up after yourself

Delete debug copies and node debug Pods when you finish. Fix the cause in your manifests or values, not with live edits, so the next deployment doesn't bring the problem back.

## Try it

You need a practice cluster and kubectl.

1. Create a broken Deployment: `kubectl create deployment web --image=nginx:1.29-nope`.
2. Run `kubectl get pods` and `kubectl describe pod -l app=web`. Find the image pull error in the events.
3. Fix it: `kubectl set image deployment/web nginx=nginx:1.29`.
4. Expose it with a wrong port: `kubectl expose deployment web --port=80 --target-port=8080`. Requests to the Service fail; `kubectl describe service web` shows the target port.
5. Add a debug container: `kubectl debug -it <pod-name> --image=busybox:1.37 --target=nginx`, and run `wget -qO- localhost:80`.
6. Clean up: `kubectl delete service web` and `kubectl delete deployment web`.

## Common mistakes

- Restarting things before reading the events and the previous logs.
- Reading the current log after a crash instead of `--previous`.
- Looking for a quota error on the Pod, when the ReplicaSet's events hold it.
- Fixing the live object with `kubectl edit` and leaving the manifest wrong.

## Key terms

- **FailedScheduling**: the event that explains why a Pod is Pending.
- **ImagePullBackOff**: repeated failures to pull an image, with growing delays.
- **CrashLoopBackOff**: a container that keeps exiting and being restarted with growing delays.
- **CreateContainerConfigError**: a missing ConfigMap, Secret or key.
- **Ephemeral container**: a temporary debugging container added to a running Pod.
