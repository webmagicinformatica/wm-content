# kubectl at speed: imperative commands, dry-run YAML, kubectl explain and aliases

You have six minutes to create a Deployment with three replicas, a resource limit and an environment variable. Typing forty lines of YAML from memory takes most of that time, and one wrong indent costs the rest. People who are fast with Kubernetes rarely write YAML from a blank page. They let `kubectl` write the first draft, edit only what is missing, and check the result.

## Set up your shell once

```bash
alias k=kubectl                          # already set in many exam and lab environments
source <(kubectl completion bash)
complete -o default -F __start_kubectl k  # completion for the alias too
export do='--dry-run=client -o yaml'      # print YAML instead of creating
export now='--force --grace-period 0'     # delete at once, for practice clusters
```

The variable names `do` and `now` are personal shortcuts, not part of kubectl. Use them as `k create deploy web --image=nginx:1.27 $do`.

For YAML in vim, put this in `~/.vimrc`:

```vim
set expandtab tabstop=2 shiftwidth=2
```

## Imperative generators

Most common objects have a `kubectl create` or `kubectl run` form:

| Object | Command |
|---|---|
| Pod | `k run web --image=nginx:1.27 --port=80 --labels=app=web` |
| Deployment | `k create deployment web --image=nginx:1.27 --replicas=3` |
| Service | `k expose deployment web --port=80 --target-port=80` |
| Job | `k create job hello --image=busybox:1.37 -- echo hi` |
| CronJob | `k create cronjob tick --image=busybox:1.37 --schedule='*/5 * * * *' -- date` |
| ConfigMap | `k create configmap app --from-literal=MODE=prod` |
| Secret | `k create secret generic db --from-literal=password=example` |
| ServiceAccount, Role, RoleBinding | `k create sa`, `k create role`, `k create rolebinding` |
| Ingress, quota | `k create ingress`, `k create quota` |

Run any of them with `$do` to get YAML instead of an object.

## Generate, edit, apply

When a task needs fields the command has no flag for, generate the YAML into a file, edit it, then apply it:

```bash
k create deployment web --image=nginx:1.27 --replicas=3 $do > web.yaml
vim web.yaml          # add resources, env, probes
k apply -f web.yaml
```

The generated file has every required field and the right indentation, so you only add what is missing.

## Find field names with kubectl explain

You don't need the browser to remember where a field goes:

```bash
k explain pod.spec.containers.livenessProbe
k explain deployment.spec.strategy.rollingUpdate
k explain pod.spec --recursive | less
```

`explain` reads the schema from the cluster itself, so it always matches the cluster's version.

## Quick changes without editing files

- `k set image deploy/web nginx=nginx:1.28` changes a container's image.
- `k set env deploy/web MODE=prod` and `k set resources deploy/web --limits=memory=256Mi`.
- `k scale deploy/web --replicas=5`, `k label pod web tier=frontend`, `k annotate pod web owner=team-a`.
- `k edit` opens the live object in your editor; `k patch` changes one field from the command line.
- Some Pod fields can't change on a running Pod. Export, edit and use `k replace --force -f pod.yaml`, which deletes and recreates it.

## Delete and recreate quickly

On a practice cluster, waiting 30 seconds for a Pod to terminate adds up. `k delete pod web $now` (with `now='--force --grace-period 0'`) removes it at once. Use it only for Pods you are about to recreate: it skips the graceful shutdown that real applications rely on.

## Read output the fast way

`get` has output options that answer a question in one line:

- `-o wide` adds the node and the Pod IP.
- `--show-labels` and `-L app` show labels as columns; `-l app=web` filters by them.
- `-o jsonpath='{.spec.containers[*].image}'` prints exactly one field, which is handy for checking or for saving an answer to a file.
- `-o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image` builds your own table.
- `--sort-by=.metadata.creationTimestamp` puts the newest last.

## Use the documentation like a reference, not a textbook

The Kubernetes documentation has a complete YAML example for almost every object and field. When a generator can't produce what you need (a PersistentVolume, a NetworkPolicy), search the docs for the object, copy the example, and change the names. Keep the page for the kubectl quick reference handy: it lists the commands above and many more.

## Contexts and namespaces

Working in the wrong cluster or namespace is the costliest mistake. Each task names a host: `ssh` to it first, and `exit` back to the base host when you finish. If the task also names a context, switch to it, and either set the namespace on the context or pass `-n` every time:

```bash
k config use-context <context-name>
k config set-context --current --namespace=team-a
```

## Check your work

After every change, look at the live object: `k get deploy web -o yaml`, `k describe pod web`, or `k get pods -l app=web`. A minute spent checking saves a task you thought was finished.

## Try it

1. Set up the alias, completion and the `do` variable above.
2. Generate a Deployment `web` with 3 replicas into `web.yaml`, add `resources.limits.memory: 128Mi` to its container, and apply it.
3. Change the image with `k set image` and the replicas with `k scale`.
4. Use `k explain deployment.spec.strategy` to find the rolling update fields.
5. Clean up: `k delete deploy web`.

## Exam tips

- Read the task, switch to the context it names, then set the namespace before you create anything.
- `--dry-run=client -o yaml` is the fastest way to a correct manifest: generate, then add the missing fields.
- Use `kubectl explain` for exact field names and nesting instead of searching the docs.
- Verify every task with `get -o yaml` or `describe` before moving on.

## Key terms

- **Imperative command**: a command that creates or changes an object directly, such as `kubectl create`.
- **Client dry run**: `--dry-run=client` builds the object locally without sending it to the cluster.
- **kubectl explain**: shows the documentation of any field from the cluster's own schema.
- **Context**: a named cluster, user and namespace in your kubeconfig.
