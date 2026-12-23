# Behavioural detection and the phases of an attack: MITRE ATT&CK for containers

A pod in the `web` namespace starts using all its CPU at three in the morning. On its own, that could be a traffic spike. But an hour earlier, the same pod started a shell, read its service account token and listed Secrets in another namespace. Seen together, those events tell a story with a beginning, a middle and an end. Detection is about recognising the story early, and knowing which signal shows each chapter.

## Behaviour, not only signatures

**Signature-based** detection looks for something already known to be bad: a file hash, a known malicious image. It misses anything new. **Behavioural** detection alerts on what a workload *does* that it should not: a web server starting a shell, an app reading `/etc/shadow`, a pod connecting to the cloud metadata address. Containers make this easier, because a container usually runs one program that does the same few things every day. Anything outside that pattern stands out.

## The phases: MITRE ATT&CK for containers

**MITRE ATT&CK** is a public knowledge base of attacker behaviour, organised into **tactics** (the attacker's goal at each phase) and techniques (how they reach it). Its matrix for containers uses these tactics:

| Tactic | Kubernetes example | Signal that reveals it |
|---|---|---|
| **Initial access** | An exploited web app, an exposed dashboard, a poisoned image | App logs, audit events from `system:anonymous`, image scanning |
| **Execution** | A shell spawned in a container, `kubectl exec` | Falco shell rules, audit events for `pods/exec` |
| **Persistence** | A new CronJob or DaemonSet, a backdoor in a writable image | Audit events for new workloads, Falco drift rules |
| **Privilege escalation** | A privileged pod or `hostPath` mount used to reach the node | Admission denials, audit events for privileged pods |
| **Defence evasion** | Deleting events or logs, running binaries from `/dev/shm` | Falco rules, gaps in logs |
| **Credential access** | Reading the service account token, listing Secrets, querying 169.254.169.254 | Falco file and network rules, audit `list secrets` |
| **Discovery** | Using a token to list pods, namespaces or permissions | Audit events, bursts of `403` responses |
| **Lateral movement** | Using a stolen token in other namespaces, reaching other pods | Audit events from unexpected identities, network flows |
| **Impact** | Crypto mining, deleting data, denial of service | CPU and network spikes, connections to unknown hosts |

You do not need to memorise technique numbers. You do need to look at an event and say which phase it belongs to, and which signal would catch it.

## The signals

- **Falco** and other runtime tools: system calls such as process starts, file opens and network connections, inside containers and on nodes.
- **Audit logs**: every API request, with who made it.
- **Network flows**: which pods talk to which addresses, from the CNI (for example Cilium's Hubble) or the cloud network.
- **Resource metrics**: sudden CPU, memory or network spikes.

Threats can appear in every layer the curriculum lists: physical infrastructure, applications, networks, data, users and workloads. No single signal covers them all, which is why you combine them.

## A worked example: one chain, six alerts

1. **Initial access**: an attacker exploits a bug in the web app. *Signal*: unusual errors in the app's logs.
2. **Execution**: the exploit starts `sh` in the container. *Signal*: a Falco alert for a shell spawned in a container.
3. **Credential access**: the shell reads the token in `/var/run/secrets/kubernetes.io/serviceaccount/`. *Signal*: a Falco rule for reads of the token by unexpected processes.
4. **Discovery**: the token is used to list Secrets. *Signal*: audit events for `list secrets` by `system:serviceaccount:web:frontend`, some refused with `403`.
5. **Persistence**: the attacker creates a CronJob in a namespace they can reach. *Signal*: an audit event for `create cronjobs` by that service account.
6. **Impact**: the CronJob runs a crypto miner. *Signal*: a CPU spike and connections to unknown addresses.

Any one of these alerts could have stopped the chain early.

## Responding in the right order

1. **Contain**: stop the damage without destroying evidence. Apply a deny-all NetworkPolicy that selects the pod's labels, and `kubectl cordon` the node so nothing new is scheduled there.
2. **Preserve evidence**: save `kubectl describe` and `kubectl logs` output, the relevant audit events, Falco alerts and `crictl inspect` output before anything is deleted.
3. **Clean up**: delete or scale down the workload, remove anything the attacker created, rotate the credentials they could reach, and fix the weakness that let them in.

Deleting the pod first feels fast, but it destroys the evidence you need to find out what else was touched.

## Try it

1. Write the six-step chain above on paper, and next to each step name the tactic and the signal.
2. On a test cluster with Falco, run `kubectl exec` into a pod and `cat` the service account token, then find the Falco alert and the audit event.
3. Clean up: delete any test pods you created.

## Exam tips

- Read an event and name its phase: a `list secrets` by an app account is discovery or credential access, a new CronJob is persistence.
- Containment comes first, but keep evidence: isolate with a NetworkPolicy or scale to zero rather than deleting blindly when a task asks you to investigate.
- Audit logs answer API questions; Falco answers what happened inside containers.
- When a task asks you to stop a compromised workload, change the owning deployment, not just the pod.

## Key terms

- **Behavioural detection**: alerting on what a workload does, not only on known signatures.
- **MITRE ATT&CK**: a public knowledge base of attacker tactics and techniques.
- **Tactic**: the attacker's goal at one phase of an attack.
- **Containment**: stopping an attack from spreading while keeping evidence.
