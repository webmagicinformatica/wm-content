# Running coding agents in secure sandboxes: GKE, Cloud Workstations and Antigravity

You ask a coding agent to clean up a build folder. It runs one command, in the wrong directory, with your permissions. Nothing was malicious, but files are gone. A coding agent does more than suggest code: it runs shell commands, and those commands run with whatever access the environment gives it. That is why agents belong in a sandbox.

## Why a coding agent needs a sandbox

An agent that runs commands can do three kinds of harm:

- **Delete**: files on disk, or cloud resources if it holds cloud credentials.
- **Leak**: source code or data. For example, a prompt injection hidden in a README or an issue can ask the agent to send files somewhere.
- **Spend**: create cloud resources that bill.

A **sandbox** is an environment that limits what the agent can reach: files, network and credentials. Think of a workshop with the doors locked: the agent can use every tool inside, but nothing leaves without you. A sandbox doesn't make the agent smarter. It limits how much damage one mistake can do, which is called the **blast radius**.

Picture the agent inside a box. A few connections leave it on purpose, for example to the code repository it is working on and to a package mirror for dependencies. Everything else, such as the open internet and your production project, is blocked by default.

## Three places to build the box

| Option | What it is | Good for |
|---|---|---|
| Cloud Workstations | Managed development environments that run in a VPC network you choose | A developer who drives the agent in an IDE |
| GKE Sandbox | Pods that run under gVisor on Google Kubernetes Engine | Code the agent writes and then runs by itself |
| Antigravity settings | The agent-first environment's own approval and allow-list controls | The first layer on any machine |

### Cloud Workstations

Workstations run in your project and in a VPC network you choose, so your firewall rules, Cloud NAT and VPC Service Controls apply to them. Admins define a workstation configuration (image, machine type, policies), so every developer gets the same locked setup, and source code stays off laptops. The workstation's service account decides what it can do in Google Cloud. Options such as turning off public IP addresses change over time, so check the current Cloud Workstations documentation.

### GKE Sandbox

GKE Sandbox runs pods under **gVisor**, a kernel that runs as an ordinary program in user space and sits between the container and the host's kernel. If code the agent wrote tries to escape its container, it reaches gVisor, not the node's real kernel. On a Standard cluster you create a node pool with sandboxing turned on; on Autopilot you request it in the pod spec. Either way, the pod opts in with `runtimeClassName: gvisor`. gVisor can add overhead for workloads that make many system calls, and some features are not supported, so check the GKE Sandbox documentation.

### Antigravity settings

Antigravity has its own controls: which terminal commands the agent may run without asking, which need your approval, and which are never allowed. Setting names change, so check the current Antigravity documentation. Treat these settings as the first layer, not the only one. They live inside the app, so pair them with an isolated environment.

Many teams use both Google Cloud options: a workstation for the human, and sandboxed pods for the agent's test runs, often one pod per task.

## Worked example: an isolated pod for agent-run code

The pod asks for the gVisor runtime class. Its only job is to run `dmesg`; under gVisor, the output mentions gVisor rather than a normal Linux kernel, which is a quick way to prove the sandbox is on. The network policy selects the same label and lists `Egress` as a policy type with no egress rules, so the pod can't open any outbound connection, not even a DNS lookup.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: agent-task
  labels: {app: agent-task}
spec:
  runtimeClassName: gvisor
  restartPolicy: Never
  containers:
  - name: runner
    image: busybox
    command: ["dmesg"]

---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: agent-deny-egress
spec:
  podSelector: {matchLabels: {app: agent-task}}
  policyTypes: ["Egress"]
```

On Autopilot, network policies are enforced by default (it uses GKE Dataplane V2). On a Standard cluster, check that network policy enforcement is on. To add a sandboxed node pool to a Standard cluster:

```bash
gcloud container node-pools create sandbox-pool --cluster=agent-cluster --region=us-central1 --sandbox type=gvisor
```

## Controls that make the box hold

- **Network egress** (outbound traffic): deny by default and allow only the hosts the task needs, using VPC firewall rules or Kubernetes network policies. VPC Service Controls add a perimeter around Google APIs, so data can't be copied to a project outside it.
- **Short-lived credentials**: give the agent an identity attached to the environment (the workstation's service account, or Workload Identity Federation for GKE), with only the roles the task needs. Never give it a service account key file. Keep it in a project separate from production.
- **Audit logs**: Cloud Audit Logs record each API call made by the agent's identity, so you can tell its actions apart from yours.

## Try it

A GKE Autopilot cluster bills while it runs; check the current pricing page and free tier, and delete it at the end.

1. In Cloud Shell in your lab project, run `gcloud services enable container.googleapis.com`.
2. Create a cluster: `gcloud container clusters create-auto agent-sandbox --region=us-central1`. It takes several minutes.
3. Connect: `gcloud container clusters get-credentials agent-sandbox --region=us-central1`.
4. Save the YAML above as `sandbox.yaml`, run `kubectl apply -f sandbox.yaml`, wait until `kubectl get pod agent-task` shows `Completed`, then run `kubectl logs agent-task`. The output mentions gVisor.
5. Test egress: `kubectl run egress-test --image=busybox --labels=app=agent-task --restart=Never -- wget -T 5 -O- http://example.com`. When it finishes, `kubectl logs egress-test` shows a bad address or timeout error.
6. Clean up: `gcloud container clusters delete agent-sandbox --region=us-central1 --quiet`.

## Exam tips

- Code that an agent writes and runs automatically points to GKE Sandbox (gVisor) pods; an interactive developer environment inside your VPC points to Cloud Workstations.
- Approval prompts and allow lists in Antigravity are a first layer. When a question asks for a hard boundary, look for isolation plus network and IAM controls.
- "Stop data leaving" points to egress limits and VPC Service Controls; "who did what" points to Cloud Audit Logs and a separate agent identity.
- Prefer an attached identity with short-lived credentials over service account keys.

## Key terms

- **Sandbox**: an environment that limits what a process can reach.
- **Blast radius**: how much damage one mistake or compromise can do.
- **gVisor**: a user-space kernel that isolates containers from the host kernel; used by GKE Sandbox.
- **Runtime class**: the Kubernetes setting (`runtimeClassName`) that picks how a pod's containers run.
- **Egress**: outbound network traffic.
- **Network policy**: Kubernetes rules for which traffic pods may send and receive.
