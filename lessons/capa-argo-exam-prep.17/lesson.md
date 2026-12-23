# Volumes in workflows: emptyDir, PVCs and volumeClaimTemplates

A pipeline clones a large repository, then builds it, then runs the tests. Each step needs the same working directory. You could save the whole tree as an artifact after each step, upload it to the bucket and download it again, but that is slow for gigabytes of files. Sometimes it is simpler to let the steps share a disk. In Argo Workflows that disk is a Kubernetes **volume**.

## Two ways to share data

- **Artifacts** move files through the artifact repository: up after one step, down before the next.
- **Volumes** mount the same storage into several step pods, so a file written by one step is already there for the next.

Volumes in a workflow use the same syntax as volumes in a pod spec. You declare them once and mount them in templates with `volumeMounts`.

## Existing volumes with spec.volumes

`spec.volumes` lists volumes that already exist or need no creation: a ConfigMap, a Secret, or a PersistentVolumeClaim (PVC) you created earlier.

```yaml
spec:
  volumes:
  - name: workdir
    persistentVolumeClaim:
      claimName: my-existing-volume
  templates:
  - name: append
    container:
      image: busybox
      command: [sh, -c]
      args: ["date >> /mnt/vol/log.txt"]
      volumeMounts:
      - name: workdir
        mountPath: /mnt/vol
```

The data outlives the workflow, so the next run sees what earlier runs wrote. A template can also declare its own `volumes`, which only that template's pod uses.

## volumeClaimTemplates: a PVC per workflow

`spec.volumeClaimTemplates` asks the workflow to create a fresh PVC when it starts. The claim is named after the workflow, `<workflow name>-<claim name>`, so two runs never share one by accident.

```yaml
spec:
  entrypoint: main
  volumeClaimTemplates:
  - metadata:
      name: workdir
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 1Gi
```

Templates mount it by the name `workdir`, exactly like an existing volume.

What happens to the claim afterwards is set by **`volumeClaimGC`**:

| `volumeClaimGC.strategy` | When the PVC is deleted |
|---|---|
| `OnWorkflowSuccess` (default) | Only when the workflow succeeds; after a failure it is kept so you can look at the files |
| `OnWorkflowCompletion` | When the workflow finishes, whatever the result |

So a failed run leaves its claim behind by default. Delete it by hand, or set `OnWorkflowCompletion` if you never need to debug from the disk.

## Access modes and parallel steps

A PVC has an access mode, and it decides which pods can mount it at the same time:

- **ReadWriteOnce (RWO)**: read-write by pods on **one node** at a time. Most block storage, and the default storage class on many clusters, works like this.
- **ReadWriteMany (RWX)**: read-write by pods on **many nodes**. It needs shared file storage such as NFS or a cloud file service.

Steps that run one after another are fine with RWO. Parallel steps are the trap: if the scheduler places two of them on different nodes, the second pod can't attach the RWO volume and stays pending. For parallel steps across nodes, use an RWX volume, or pass the data as artifacts. On a one-node lab cluster such as kind, every pod lands on the same node, so RWO hides this problem.

## emptyDir: scratch space in one pod

An `emptyDir` volume is an empty directory that lives as long as the pod. It is lost when the pod ends, so it can't pass data to the next step. It is useful in two places:

- **Inside one pod**: the containers of a `containerSet` or a main container and its sidecars share files through an emptyDir.
- **For outputs**: some setups, such as pods with a strict security context, can't read outputs from the container's own file system. Writing them to a mounted emptyDir and pointing the output's `path` there works everywhere.

```yaml
- name: main
  volumes:
  - name: workspace
    emptyDir: {}
  containerSet:
    volumeMounts:
    - name: workspace
      mountPath: /workspace
    containers:
    - name: a
      image: busybox
      command: [sh, -c, "echo hi > /workspace/out"]
    - name: main
      image: busybox
      command: [cat, /workspace/out]
      dependencies: [a]
```

## Volumes or artifacts

| Volumes | Artifacts |
|---|---|
| Fast: files stay on the disk | Upload and download each time |
| Tied to the cluster, and to one node for RWO | Durable storage, reachable from any node |
| Shared working space during a run | Results to keep, view or download after the run |
| Needs a storage class | Needs an artifact repository |

Many pipelines use both: a volume for the working directory, and an artifact for the final report.

## Try it

1. Write a workflow with the `volumeClaimTemplates` block above and a two-step `steps` template: the first step runs `echo hello > /mnt/vol/hello.txt`, the second runs `cat /mnt/vol/hello.txt`, both mounting `workdir` at `/mnt/vol`.
2. Submit it with `argo submit -n argo --watch volumes.yaml`.
3. While it runs, list the claim with `kubectl get pvc -n argo`. Its name starts with the workflow's name.
4. When the workflow succeeds, run `kubectl get pvc -n argo` again: the claim is gone.
5. Clean up with `argo delete -n argo @latest`.

## Exam tips

- `volumeClaimTemplates` creates a PVC per workflow; `spec.volumes` refers to volumes that already exist.
- The default `volumeClaimGC` strategy is `OnWorkflowSuccess`: a failed workflow keeps its PVC.
- Parallel steps on different nodes need ReadWriteMany storage, or artifacts instead of a shared volume.
- `emptyDir` lives only as long as one pod, so it can't pass data between steps.
- Mount any volume in a template with `volumeMounts`, as in a pod spec.

## Key terms

- **PersistentVolumeClaim (PVC)**: a request for storage that pods mount as a volume.
- **volumeClaimTemplates**: PVC definitions the workflow creates when it starts.
- **volumeClaimGC**: the rule for deleting those PVCs after the workflow.
- **ReadWriteOnce / ReadWriteMany**: access modes for one node or many nodes.
- **emptyDir**: a temporary directory that lives as long as its pod.
