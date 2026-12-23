# Timed drill 1: design, build and deploy tasks under exam conditions

Knowing Kubernetes and scoring well in a two-hour hands-on exam are different skills. The second one is about routine: the same few moves at the start and end of every task, so that nothing is lost to the wrong namespace, a typo or a task you forgot to check. This drill works five tasks from the design, build and deployment domains the way you would on exam day. Set a timer for 30 minutes and try each task yourself before reading the worked answer.

## The routine for every task

1. **Read the whole task**, including the weight and the infobox that names the host and context.
2. **Connect and set the context:** `ssh <host>` if the task says so, then `kubectl config use-context <context>` if one is named.
3. **Set the namespace**, or add `-n <ns>` to every command.
4. **Generate, don't type:** `--dry-run=client -o yaml`, then edit.
5. **Verify** with `get`, `describe` or `logs`.
6. **Exit** back to the base host before the next task.

Budget time by weight: a 6% task gets about 7 minutes of a 120-minute exam. If you pass the budget, flag it and move on.

## Task 1: a Pod with a native sidecar (weight 7%)

*In namespace `drill`, create a Pod `web` with an `nginx:1.27` container that serves files from an emptyDir mounted at `/usr/share/nginx/html`, and a native sidecar `writer` (`busybox:1.37`) that writes the date to `index.html` in the same volume every 5 seconds.*

```bash
k -n drill run web --image=nginx:1.27 $do > web.yaml
```

Add the volume, the mount, and the sidecar under `initContainers` with `restartPolicy: Always`:

```yaml
spec:
  initContainers:
  - name: writer
    image: busybox:1.37
    restartPolicy: Always
    command: ["sh", "-c", "while true; do date > /data/index.html; sleep 5; done"]
    volumeMounts: [{name: html, mountPath: /data}]
  containers:
  - name: web
    image: nginx:1.27
    volumeMounts: [{name: html, mountPath: /usr/share/nginx/html}]
  volumes:
  - name: html
    emptyDir: {}
```

Verify: `k -n drill get pod web` shows `2/2`, and `k -n drill exec web -c web -- cat /usr/share/nginx/html/index.html` prints a date.

## Task 2: a CronJob with a time zone (weight 5%)

*Create a CronJob `cleanup` in `drill` that runs `busybox:1.37` with `echo cleaning` every day at 01:30 India time, never runs two at once, and keeps one successful Job.*

```bash
k -n drill create cronjob cleanup --image=busybox:1.37 --schedule='30 1 * * *' $do -- echo cleaning > cj.yaml
```

Add `timeZone: "Asia/Kolkata"`, `concurrencyPolicy: Forbid` and `successfulJobsHistoryLimit: 1` under `spec`, apply, and verify with `k -n drill get cronjob cleanup` and a manual run: `k -n drill create job cleanup-test --from=cronjob/cleanup`.

## Task 3: change a Dockerfile and save the image (weight 6%)

*The Dockerfile in `/opt/app` runs as root. Make it run as user 10001, build it with Podman as `app:2.0`, and save it in OCI format to `/opt/app/app-2.0.tar`.*

```bash
cd /opt/app && echo 'USER 10001' >> Dockerfile    # or edit it so USER comes after the last RUN
podman build -t app:2.0 .
podman save --format oci-archive -o /opt/app/app-2.0.tar localhost/app:2.0
ls -l /opt/app/app-2.0.tar
```

Check that `USER` ends up after any `RUN` that needs root, and that the path is exactly the one asked for.

## Task 4: rolling update and rollback (weight 6%)

*Deployment `api` in `drill` runs `nginx:1.26`. Update it to `nginx:1.27` with at most one extra Pod and no unavailable Pods during the update. Then roll back to the previous revision.*

```bash
k -n drill patch deploy api -p '{"spec":{"strategy":{"rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
k -n drill set image deploy/api nginx=nginx:1.27
k -n drill rollout status deploy/api
k -n drill rollout undo deploy/api
k -n drill rollout history deploy/api
```

The container name in `set image` must match the Deployment's container name: check it with `k -n drill get deploy api -o jsonpath='{.spec.template.spec.containers[*].name}'`.

## Task 5: Helm and Kustomize (weight 8%)

*Install the chart `podinfo` from `oci://ghcr.io/stefanprodan/charts/podinfo` as release `shop` in namespace `apps` with 2 replicas. Then, in `/opt/kust/overlays/prod`, set the image tag of `web` to `1.27` and apply the overlay.*

```bash
helm install shop oci://ghcr.io/stefanprodan/charts/podinfo -n apps --create-namespace --set replicaCount=2   # add --version if the task names one
helm -n apps list
# in /opt/kust/overlays/prod/kustomization.yaml add (or extend) one images: list
#   images:
#   - name: web
#     newTag: "1.27"
kubectl apply -k /opt/kust/overlays/prod
```

If the standalone `kustomize` binary is installed, `kustomize edit set image web=nginx:1.27` makes the same edit; `kubectl` has no `edit` subcommand for Kustomize, so on most hosts you add the entry by hand, keeping one `images:` key. Verify with `kubectl kustomize /opt/kust/overlays/prod | grep image:` and `helm -n apps status shop`.

## Common slips in these tasks

- **Task 1:** putting the sidecar under `containers` instead of `initContainers`. It still runs, but it is not a native sidecar, and a grader that checks `restartPolicy: Always` on an init container marks it wrong. Mounting the volume in only one container is the other usual mistake: the file is written but nginx never sees it.
- **Task 2:** forgetting to quote the schedule, so the shell expands the asterisks into file names. `timeZone` takes an IANA name such as `Asia/Kolkata`, not an offset like `+05:30`.
- **Task 3:** saving in the default format when the task asked for OCI, or writing the archive to the current directory instead of the exact path. Read the path twice and copy it from the task.
- **Task 4:** using the image name as the container name in `set image`. They are often the same, but not always, and a wrong name leaves the Deployment unchanged with an error you might miss.
- **Task 5:** a second `images:` key in the kustomization file. Kustomize rejects the file with a duplicate key error; extend the one `images:` list instead. Forgetting `-n apps` on `helm list` makes a correct install look missing.

## Scoring yourself

Mark each task pass or fail against the exact wording, the way an automated grader would: right name, right namespace, right field values. A task that is nearly right scores nothing for the parts that are wrong, so partial work only pays when the grader checks separate items. Write down the time each task took against its budget. The tasks that overran are the ones to repeat tomorrow, from a clean cluster, until each fits its budget twice in a row.

## Exam tips

- The routine never changes: read, host, context, namespace, generate, verify, exit.
- Budget by weight, and flag a task that passes its budget.
- Copy names from the task text (Ctrl+Shift+C in the terminal) instead of retyping them.
- Verify every task with a command that shows the exact field the task asked for.

## Key terms

- **Task weight:** the share of the total score a task is worth.
- **Native sidecar:** an init container with `restartPolicy: Always` that runs alongside the app.
- **Rollback:** returning a Deployment to an earlier revision with `kubectl rollout undo`.
