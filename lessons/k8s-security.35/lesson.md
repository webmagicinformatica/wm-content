# Kubernetes audit logging: policy levels, stages and API server flags

On Monday morning, a Secret in production has a different value, and nobody admits to changing it. Without audit logging, the cluster cannot tell you anything: the object's current state does not record who changed it. With audit logging, the API server writes a record of every request it handles, and the answer is one search away.

## What gets audited

Every request to the API server can produce audit **events**. A request passes through **stages**, and an event can be written at each:

| Stage | When |
|---|---|
| `RequestReceived` | As soon as the request arrives, before any processing |
| `ResponseStarted` | When response headers are sent, only for long-running requests such as `watch` |
| `ResponseComplete` | When the response is finished |
| `Panic` | When the API server panicked while handling the request |

Most policies drop `RequestReceived` with `omitStages`, because `ResponseComplete` records the same request together with its result.

## Audit levels

Each event is recorded at a **level**:

| Level | What is recorded |
|---|---|
| `None` | Nothing |
| `Metadata` | Who, what, when, from where and the response code, but no bodies |
| `Request` | Metadata plus the request body |
| `RequestResponse` | Metadata plus the request and response bodies |

Higher levels give more detail and a much bigger log. For **Secrets** (and often ConfigMaps), use `Metadata` only: at `Request` or `RequestResponse` the secret values would be written into the audit log, which turns the log into a copy of your Secrets.

## The Policy file

An audit policy (`audit.k8s.io/v1`, kind `Policy`) is a list of **rules**. For each request, the API server checks the rules **in order**, and the **first rule that matches decides the level**. Later rules are not considered. Put specific rules first and a catch-all rule last.

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages:
  - "RequestReceived"
rules:
  - level: None
    users: ["system:kube-proxy"]
    verbs: ["watch"]
    resources:
    - group: ""
      resources: ["endpoints", "services"]
  - level: Metadata
    resources:
    - group: ""
      resources: ["secrets", "configmaps"]
  - level: RequestResponse
    resources:
    - group: ""
      resources: ["pods/exec"]
  - level: Metadata
```

Rules can match on `users`, `userGroups`, `verbs`, `resources` (with `group`, `resources` and optional `resourceNames`), `namespaces` and `nonResourceURLs`. A rule with only a level matches everything.

## A worked example: turning it on

Save the policy as `/etc/kubernetes/audit/policy.yaml` on the control-plane node. Back up `/etc/kubernetes/manifests/kube-apiserver.yaml`, then add:

```yaml
    - --audit-policy-file=/etc/kubernetes/audit/policy.yaml
    - --audit-log-path=/var/log/kubernetes/audit/audit.log
    - --audit-log-maxage=30
    - --audit-log-maxbackup=10
    - --audit-log-maxsize=100
# volumeMounts:
    - name: audit-policy
      mountPath: /etc/kubernetes/audit/policy.yaml
      readOnly: true
    - name: audit-log
      mountPath: /var/log/kubernetes/audit/
# volumes:
  - name: audit-policy
    hostPath:
      path: /etc/kubernetes/audit/policy.yaml
      type: File
  - name: audit-log
    hostPath:
      path: /var/log/kubernetes/audit/
      type: DirectoryOrCreate
```

- `--audit-log-maxage` is the number of days to keep old files, `--audit-log-maxbackup` the number of old files, and `--audit-log-maxsize` the size in megabytes before a file is rotated.
- The log directory mount must be writable. The policy mount can be read-only.

When the API server is back, run `kubectl get secret -A` and look at the newest lines of `/var/log/kubernetes/audit/audit.log` on the node: each event is one JSON object per line, with the user, verb, resource and response code.

## Choosing levels

The level is a trade-off. Too little detail and you cannot answer questions after an incident; too much and the log fills the disk and may hold data you never meant to store. A common shape is: `None` for noisy system traffic such as health checks and the kube-proxy's watches, `Metadata` for Secrets and as the default, and `Request` or `RequestResponse` only for the few actions you need in full, such as `pods/exec` or changes to RBAC objects.

## Sending events elsewhere

A log file on the control-plane node is easy to lose and easy for an attacker on that node to change. The **webhook backend** (`--audit-webhook-config-file`, a kubeconfig for the receiver) sends events to an external collector such as a SIEM, where they can be kept and searched.

## Try it

1. On a test cluster, write the policy above and add the flags and mounts to the API server.
2. Read a Secret and exec into a pod.
3. Find both events in the audit log with `grep` or `jq`, and compare their levels.
4. Clean up: keep auditing on if you want it for later practice, or restore the manifest from your backup.

## Exam tips

- First matching rule wins: put Secrets at `Metadata` above any broad `RequestResponse` rule.
- Two hostPath volumes: the policy file and the log directory. Forgetting one stops the API server.
- `--audit-log-path` is required for a log file; without it there is no log backend.
- `omitStages: ["RequestReceived"]` is a common requirement.

## Key terms

- **Audit event**: one record of a request at one stage.
- **Audit level**: how much of the request is recorded.
- **Audit policy**: the ordered rules that choose a level for each request.
- **Stage**: a point in handling a request where an event can be written.
- **Webhook backend**: sends audit events to an external service.
