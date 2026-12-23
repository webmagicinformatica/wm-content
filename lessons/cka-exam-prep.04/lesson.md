# Working CKA tasks: hosts, time, the docs and checking your answers

Most people who fail the CKA know enough Kubernetes to pass. They lose points to the clock, to the wrong cluster, or to a task they thought was done but wasn't. This lesson gives you one routine to run for every task, so the mechanics take care of themselves and your attention goes to the Kubernetes.

## The routine

1. **Connect.** Copy the `ssh` command from the task's infobox and run it from the base system. Every time, even when the task seems to use the same cluster as the last one.
2. **Read the whole task.** Note the namespace, the exact names, any output file path, and what exactly must exist at the end.
3. **Build.** Imperative command, generated YAML, or a docs example.
4. **Verify.** `get`, `describe`, and a real test.
5. **Exit.** Back to the base system, ready for the next task.

## Connect: the task's host

Each task begins with an infobox like this; kubectl is already configured on that host (the `k` alias and completion are usually set up too):

```bash
ssh cka-node-1
```

Use the copy buttons or select and paste; typing a host name by hand invites typos. If you need root on the node, `sudo -i`. When you're done, `exit` until you're back on the base system; nested ssh isn't supported, so always connect to the next host from base. A perfect answer on the wrong cluster scores nothing, and that's the most common way to lose a task you knew how to do.

## Read the task like a grader

The grader checks specific things, and the task text tells you what they are. Underline them in your head:

- the **namespace** (create it if the task says so; don't assume `default`);
- the **names** of every object, spelled exactly;
- **file paths** where output must be saved, such as `/opt/course/1/pods.txt`;
- **numbers**: replicas, ports, sizes, percentages;
- **what must be true at the end**: Running, Bound, Ready, reachable.

If the task says "don't change anything else", believe it.

## Build fast

Use the shortest route that gives you correct YAML:

```bash
export do='--dry-run=client -o yaml'
kubectl create deployment web --image nginx:1.27 --replicas 3 $do > web.yaml
kubectl run tmp --image busybox:1.36 $do -- sleep 3600 > pod.yaml
kubectl create service clusterip web --tcp 80:8080 $do > svc.yaml
```

Then edit only what the generator can't do, and `kubectl apply -f`. Many people also set `alias k=kubectl`; the exam terminal usually has it already, so check with `alias`.

When a field's name or place escapes you, `kubectl explain` answers without leaving the terminal:

```bash
kubectl explain pod.spec.containers.securityContext
kubectl explain deployment.spec.strategy --recursive
```

For objects no command generates (NetworkPolicy, PersistentVolume, HTTPRoute, node affinity), copy an example from the docs and change labels, names and numbers.

## The allowed docs

In the exam browser you may open **kubernetes.io/docs** (and the Kubernetes blog), **helm.sh/docs** and **gateway-api.sigs.k8s.io**. There are no bookmarks, so practise using each site's search box now. Searching for the object's name plus "example" usually lands on a page with ready-to-edit YAML. Copy carefully: indentation errors from a bad paste are a common, silent loss.

## Time: two passes

You have about six to eight minutes per task on average, but tasks differ in weight and length.

- **First pass:** do every task you can finish quickly. If a task is clearly long (a full upgrade, a multi-part troubleshooting scenario), flag it and move on.
- **Second pass:** go back to the flagged tasks, highest weight first.
- Never leave a task blank. Partial work can earn partial credit.
- If you're stuck for more than a few minutes, flag it and move on. Coming back fresh often helps.

Keep an eye on the clock at the halfway point: you should be well over halfway through the first pass.

## Verify every time

A task isn't done until you've seen proof:

```bash
kubectl get deploy web -n app -o wide
kubectl describe pod web-xxxx -n app | tail -20
kubectl auth can-i create pods -n app --as system:serviceaccount:app:ci
cat /opt/course/1/pods.txt
```

Check the thing the task asked for, not something close to it. For node and control plane fixes, make sure the fix is in a file and survives a restart.

## Practise the routine

Use the routine in every lab from now on, and time yourself. In the last two weeks, take full mock exams under exam conditions: two hours, only the allowed docs, and the routine for every task. Your score on a timed mock is a much better guide than how comfortable a topic feels.
