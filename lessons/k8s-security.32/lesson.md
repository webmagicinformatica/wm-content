# Static analysis of Kubernetes manifests: kubesec and KubeLinter

A pull request adds a new deployment. It looks fine at a glance, but one container has `privileged: true` copied from an old example, and another uses the `latest` tag. Admission policies might catch this when someone applies it, or might not. Static analysis catches it earlier, while the YAML is still a file you can fix.

## What static analysis does

**Static analysis** reads a manifest without running it. It looks for settings that are known to be risky or sloppy: privileged containers, root users, missing resource limits, writable root filesystems, unpinned image tags. It runs in seconds, needs no cluster, and works anywhere: on a laptop, in a pre-commit hook or in a CI pipeline.

Two tools are named in the CKS curriculum: **kubesec** and **KubeLinter**. They overlap, but they answer slightly different questions. kubesec asks "how risky is this object overall?" and returns a single score you can compare. KubeLinter asks "which of my rules does this break?" and returns a list of named checks you can switch on or off. Using both is common, and neither replaces the other kinds of checks: image scanning still finds vulnerable packages, and admission control still protects the cluster when someone skips the pipeline.

## kubesec: a score with reasons

```bash
kubesec scan pod.yaml
# or without installing it:
docker run -i kubesec/kubesec:v2 scan /dev/stdin < pod.yaml
```

kubesec prints JSON for each object:

- **`score`**: a number. Risky settings subtract points, good settings add them. A score of zero or below is a warning sign.
- **`scoring.critical`**: findings that pull the score down, each with an `id`, a `selector` showing the field, a `reason` and its `points`.
- **`scoring.advise`**: good settings you have not used yet, each with the points it would add.

A pod with `privileged: true` gets a critical finding with the id `Privileged` and a large negative score. Advice typically suggests settings such as `runAsNonRoot`, a high `runAsUser`, `readOnlyRootFilesystem`, dropped capabilities, resource limits and a seccomp or AppArmor profile.

## KubeLinter: named checks with remediation

```bash
kube-linter lint pod.yaml
kube-linter lint manifests/      # a whole directory, Helm charts included
kube-linter checks list          # every built-in check
```

Each finding names the object, the problem, the **check** and the remediation, for example:

```
pod.yaml: (object: <no namespace>/web /v1, Kind=Pod) container "web" does not have a read-only root file system
(check: no-read-only-root-fs, remediation: Set readOnlyRootFilesystem to true in the container securityContext.)
```

Common checks include `run-as-non-root`, `no-read-only-root-fs`, `privileged-container`, `latest-tag`, `unset-cpu-requirements` and `unset-memory-requirements`. KubeLinter exits with a non-zero code when it finds problems, which makes it a natural CI gate.

## A worked example

Start with this pod:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
  - name: web
    image: nginx:latest
    securityContext:
      privileged: true
```

kubesec gives it a negative score with the `Privileged` critical finding. KubeLinter reports `privileged-container`, `latest-tag`, `run-as-non-root`, `no-read-only-root-fs` and missing resource requirements. Fix it:

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: web
    image: nginxinc/nginx-unprivileged:1.27
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
    resources:
      requests: {cpu: 100m, memory: 64Mi}
      limits: {cpu: 250m, memory: 128Mi}
    volumeMounts:
    - {name: tmp, mountPath: /tmp}
  volumes:
  - {name: tmp, emptyDir: {}}
```

Run both tools again. The kubesec score is now positive with no critical findings, and KubeLinter reports far fewer problems. The `emptyDir` gives nginx a writable `/tmp` while the root stays read-only.

## Ignoring a check on purpose

Sometimes a finding is accepted, for example a node agent that really needs host access. In KubeLinter, add an annotation to the object, `ignore-check.kube-linter.io/<check-name>: "reason"`, or turn checks on and off in a `.kube-linter.yaml` config file. Always write the reason, so the next reviewer knows it was a decision.

## Where to run them

Run static analysis as early as possible: in the editor or a pre-commit hook, then in CI on every pull request. Admission policies in the cluster are the last line, catching the same problems if something slips through. Early checks are cheaper: a failed pull request costs minutes, a rejected deployment during a release costs more.

## Try it

1. Install kubesec and KubeLinter, or use their container images.
2. Save the insecure pod above as `pod.yaml` and run both tools.
3. Apply the fixes and run both again; compare the score and the findings.
4. Clean up: delete `pod.yaml`. Nothing was created in a cluster.

## Exam tips

- `kubesec scan <file>` prints a score and `critical` and `advise` lists; fix every critical finding first.
- `kube-linter lint <file or directory>` names each failing check and how to fix it.
- Most fixes are in `securityContext`: non-root, no privilege escalation, read-only root, dropped capabilities.
- Re-run the tool after fixing: the task is usually checked by its output.

## Key terms

- **Static analysis**: checking code or configuration without running it.
- **kubesec**: a tool that scores a manifest's security settings.
- **KubeLinter**: a linter for Kubernetes YAML and Helm charts with named checks.
- **Check**: one named rule a linter applies, such as `latest-tag`.
