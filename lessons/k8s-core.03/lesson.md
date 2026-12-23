# kubectl essentials: contexts, get, describe, explain and logs

A Pod won't start, and you have a terminal open. Which cluster is that terminal even pointing at? Which namespace? And once you know, where do you look first: the Pod list, its events or its logs? `kubectl` is the command line tool for all of this. A small set of commands answers most questions you will ever ask a cluster.

## How kubectl finds the cluster: the kubeconfig

`kubectl` talks only to the API server. It learns where that is, and who you are, from a **kubeconfig** file: `~/.kube/config` by default, or the files listed in the `KUBECONFIG` environment variable. A kubeconfig has three lists:

- **clusters**: API server addresses and their certificates,
- **users**: credentials, such as a certificate or a token,
- **contexts**: each one pairs a cluster with a user, plus an optional **default namespace**.

The **current context** decides where every command goes. Think of kubectl as a remote control: the kubeconfig decides which TV it points at.

```bash
kubectl config get-contexts
kubectl config use-context kind-dev
kubectl config set-context --current --namespace=shop
```

The first lists contexts and marks the current one with `*`. The second switches cluster. The third sets the default namespace for the current context, so you can stop typing `-n shop`.

## The everyday verbs

| Command | What it's for |
|---|---|
| `kubectl get` | List objects. `-o wide` adds columns, `-o yaml` shows the whole object, `-o jsonpath='{...}'` picks fields, `--show-labels` shows labels, `-A` covers all namespaces, `-w` watches for changes |
| `kubectl describe` | A readable summary of one object, with its **Events** at the bottom |
| `kubectl explain` | Field documentation from the API itself, for example `kubectl explain deployment.spec.strategy` |
| `kubectl logs` | A container's output. `-f` follows, `--previous` shows the last crashed run, `-c` picks a container |
| `kubectl exec -it <pod> -- sh` | A shell inside a running container |
| `kubectl port-forward` | Reach a Pod or Service from your machine through the API server |
| `kubectl delete` | Remove objects |

## Finding your way around

`kubectl api-resources` lists every kind of object the cluster knows, with its **short name**, its API group and whether it is **namespaced**. Short names save typing: `po` for Pods, `deploy` for Deployments, `svc` for Services, `cm` for ConfigMaps and `ns` for Namespaces.

**Events** explain most problems. They record what happened to an object: scheduled, image pulled, container started, probe failed, back-off. You see them at the bottom of `kubectl describe`, or for the whole namespace with `kubectl events`, which lists them in time order.

## Worked example: a Pod that keeps crashing

```bash
kubectl get pods
kubectl describe pod api-6d8f9c7b5-x2k4q
kubectl logs api-6d8f9c7b5-x2k4q --previous
kubectl exec -it api-6d8f9c7b5-x2k4q -- sh
kubectl port-forward pod/api-6d8f9c7b5-x2k4q 8080:8080
```

1. `get` shows the Pod's status and a rising RESTARTS count.
2. `describe` shows the events: the container started, then exited, and is now backing off.
3. `logs --previous` shows the output of the run that crashed, which often names the cause, such as a missing setting.
4. Once it runs, `exec` opens a shell inside to check files and environment variables.
5. `port-forward` sends `localhost:8080` on your machine to port 8080 in the Pod, so you can test it with `curl http://localhost:8080`.

## Quality of life

- **Shell completion**: `source <(kubectl completion bash)` (or `zsh`) completes commands, kinds and object names.
- **A short alias**: many people use `alias k=kubectl`.
- **kuberc**: a file at `~/.kube/kuberc`, stable in v1.38, for personal **aliases** and **defaults**, kept separate from the kubeconfig. Aliases can't replace built-in commands, and a flag you type always wins over a default. Scripts can switch it off with `KUBERC=off`.

```yaml
apiVersion: kubectl.config.k8s.io/v1
kind: Preference
defaults:
- command: delete
  options:
  - name: interactive
    default: "true"
aliases:
- name: getn
  command: get
  prependArgs:
  - nodes
  options:
  - name: output
    default: wide
```

With this file, `kubectl delete` asks before deleting, and `kubectl getn` lists nodes with wide output.

kubectl now uses **WebSockets** to stream `exec`, `attach`, `cp` and `port-forward`. The old environment variables that switched this off were removed in v1.38, so if an old script sets them, they no longer have any effect.

## Try it

You need a cluster, such as kind, and kubectl.

1. Run `kubectl config get-contexts` and find the current context.
2. Create a namespace and make it the default: `kubectl create namespace try` then `kubectl config set-context --current --namespace=try`.
3. Start a Pod: `kubectl run web --image=nginx:1.29`.
4. Run `kubectl get pods -o wide`, then `kubectl describe pod web` and read the events.
5. Run `kubectl explain pod.spec.containers.imagePullPolicy`.
6. Read the logs with `kubectl logs web`, then open a shell with `kubectl exec -it web -- sh` and type `exit`.
7. Run `kubectl port-forward pod/web 8080:80`, and in a second terminal `curl http://localhost:8080`. Stop it with Ctrl+C.
8. Clean up: `kubectl delete namespace try`, then `kubectl config set-context --current --namespace=default`.

## Common mistakes

- Running a command against the wrong cluster. Check the current context first, especially before `delete`.
- Forgetting the namespace. An empty `get pods` often means you are looking in the wrong one; try `-A`.
- Reading only the current logs of a crashing container. Use `--previous` to see the run that failed.
- Skipping the events. The bottom of `describe` usually tells you what went wrong.

## Key terms

- **kubeconfig**: the file that lists clusters, users and contexts.
- **Context**: a pairing of a cluster, a user and a default namespace.
- **Events**: records of what happened to objects.
- **Short name**: an abbreviation for a kind, such as `po` or `svc`.
- **kuberc**: a file for personal kubectl aliases and defaults.
