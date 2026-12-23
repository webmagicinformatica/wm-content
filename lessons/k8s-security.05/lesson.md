# The 4Cs of cloud native security and the Kubernetes attack surface

A developer leaves a debugging dashboard open to the internet "just for the afternoon". By evening, a stranger has used it to start a pod, read a service account token from that pod, and listed every Secret in the namespace. No single mistake gave the whole cluster away. Each layer let the attacker take one more step. Security in Kubernetes is about knowing those layers and putting a control in front of each one.

## What it is and why it matters

The Kubernetes documentation describes cloud native security as four layers, the **4Cs**:

| Layer | What it is | Examples of what goes wrong |
|---|---|---|
| **Cloud** | The data centre or cloud account the nodes run in | Open firewall rules, an over-powerful node identity, a public control plane |
| **Cluster** | The Kubernetes components and the API | Anonymous API access, broad RBAC, unencrypted Secrets |
| **Container** | The images and the container runtime | Vulnerable base images, privileged containers, images from untrusted registries |
| **Code** | The application you wrote | Injection bugs, secrets in source code, dependencies with known vulnerabilities |

Each layer sits inside the one around it, and **each layer can only be as safe as the one around it**. Perfect application code does not help if anyone can reach the node's kubelet. A locked-down cluster does not help if the cloud account that runs it is wide open.

## The Kubernetes attack surface

The attack surface is every place an attacker can try to get in or move further:

- **The API server.** Everything in Kubernetes is an API call. Weak authentication, anonymous access or broad permissions here give an attacker the whole cluster.
- **The kubelet.** Each node's agent has its own API (port 10250). If it allows anonymous requests, anyone who reaches it can run commands in pods.
- **etcd.** The cluster's database holds every object, including Secrets. Direct access to etcd bypasses RBAC completely.
- **The node operating system.** Extra packages, open ports and shared accounts give attackers tools and ways in.
- **The container runtime and kernel.** Containers share the node's kernel. A privileged container, or a kernel bug, can lead to the node.
- **Images and the supply chain.** An image from an untrusted source, or with known vulnerabilities, brings the attacker's code in for you.
- **The workloads.** An application bug can give an attacker a shell inside a container, with whatever that pod is allowed to do.

## Common attack paths

Real attacks chain small weaknesses together:

1. **An exposed web UI or kubelet**: a dashboard or kubelet reachable without authentication lets an attacker start or exec into pods.
2. **A stolen service account token**: every pod gets a token by default. An attacker with a shell reads it and calls the API as that account.
3. **A privileged pod escaping to the node**: with `privileged: true`, `hostPath` mounts or host namespaces, a container can reach the node's files and processes.
4. **A poisoned image**: a typo in an image name, or a compromised public tag, runs someone else's code with your permissions.

## The controls that map to each layer

| Control | What it protects |
|---|---|
| Network policies | Which pods can talk to each other and to the outside, including cloud metadata |
| RBAC and service accounts | Who and what can call which API |
| Admission control and Pod Security | Which objects are accepted, such as no privileged pods |
| Node hardening, AppArmor and seccomp | What a container can do on the node |
| Supply chain checks | Which images are allowed, scanned and signed |
| Runtime security and audit logs | Detecting and investigating what actually happens |

This is **defence in depth**: assume any one layer will fail, and make sure the next layer still holds. A stolen token is much less useful when RBAC gives it almost no permissions, network policies stop the pod reaching the API, and an audit log records every call it makes.

## A worked example

Follow the dashboard story again, this time with controls in place:

- The dashboard is not exposed without authentication (cluster layer), so the first step fails.
- Even if it were, the pod it starts runs under a namespace that enforces the restricted Pod Security profile, so it cannot be privileged (container layer).
- The pod's service account has token mounting turned off, so there is no token to steal.
- A runtime rule raises an alert when a shell starts in a container, and the audit log shows who created the pod.

Each control alone is incomplete. Together, they turn a full compromise into a failed attempt with a clear record.

## Try it

1. Open the Kubernetes documentation's security overview and security checklist pages, and read the checklist headings.
2. On a test cluster, run `kubectl get pods -A -o wide` and list the components that run as pods on the control plane.
3. For each layer of the 4Cs, write down one control your test cluster already has and one it lacks.
4. Nothing to clean up: you only read information.

## Exam tips

- Tasks rarely name the layer. Ask yourself which layer the task touches: node files, the API, a pod spec or an image.
- Direct access to etcd bypasses RBAC: anything that exposes etcd or its certificates is serious.
- A pod that can reach the API with a token is a common starting point for a scenario: think RBAC, service accounts and network policies together.
- The Kubernetes documentation's security checklist is a useful page to know your way around.

## Key terms

- **4Cs**: cloud, cluster, container and code, the layers of cloud native security.
- **Attack surface**: every place an attacker can try to get in or move further.
- **Defence in depth**: several independent controls, so one failure is not a full compromise.
- **Kubelet**: the agent on each node that runs pods and exposes its own API.
- **etcd**: the key-value database that stores every cluster object.
