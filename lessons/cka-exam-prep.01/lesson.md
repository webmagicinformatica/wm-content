# The CKA exam: five domains, hands-on tasks, two hours

The Certified Kubernetes Administrator (CKA) exam from the Linux Foundation and the CNCF tests one thing: can you run a Kubernetes cluster? It has no multiple-choice questions. You get a terminal, a set of real clusters and a list of tasks, and you're graded on what the clusters look like when time is up. This lesson explains how the exam works, what it covers, and how this course is laid out to get you ready.

## How the exam works

| | |
|---|---|
| Format | performance-based: **15 to 20 tasks** on live clusters, from a command line |
| Time | **2 hours** |
| Pass mark | **66%** |
| Kubernetes version | **v1.37** (curriculum v1.37); the exam moves to each new minor release within about 4 to 8 weeks |
| Delivery | online, proctored, in a secure remote desktop |
| Price | US$445 at the time of writing, including **one free retake** and **two simulator sessions** |
| Valid for | 2 years |

Prices and policies change, so check the official CKA page before you book.

Each task carries its own weight, shown next to it. A task is graded by checking the end state: does the Deployment exist with three replicas, is the PVC Bound, does the node report Ready? There's partial credit within some tasks, but how you got there doesn't matter, only the result.

## The five domains

| Domain | Weight |
|---|---|
| Troubleshooting | **30%** |
| Cluster Architecture, Installation and Configuration | **25%** |
| Services and Networking | **20%** |
| Workloads and Scheduling | **15%** |
| Storage | **10%** |

Troubleshooting is the largest by far: broken nodes, failing Pods, a control plane component that won't start, a Service with no endpoints. Cluster Architecture covers kubeadm installs and upgrades, the cluster's lifecycle (etcd backup and restore belongs here), a highly available control plane, RBAC, Helm, Kustomize, CRDs and operators. Services and Networking now includes the **Gateway API** alongside Ingress and Network Policies.

## What you may use

In the exam's browser you may open these sites, and nothing else:

- **kubernetes.io/docs** and the Kubernetes blog (kubernetes.io/blog)
- **helm.sh/docs**
- **gateway-api.sigs.k8s.io**

You can't bring bookmarks or notes. Knowing how to find a page quickly with the docs' search box is a skill worth practising.

## How each task starts

Every task opens with an infobox that gives you an `ssh` command to the host for that task. kubectl is already set up there, with the `k` alias and completion:

```bash
ssh cka-node-1
# do the task, then check it
exit
```

You do the work there, check it, and `exit` back to the base system before the next task. Nested ssh isn't supported, so always go back to base before connecting to the next host. If a task needs root, use `sudo -i`. Skipping the ssh command is the most common way to lose points: you do the task perfectly, on the wrong cluster.

## How this course maps to the exam

| Course sections | Domain |
|---|---|
| The cluster from an administrator's view; installing with kubeadm; cluster lifecycle; access control; Helm, Kustomize and CRDs | Cluster Architecture, Installation and Configuration |
| Workloads; resources, autoscaling and scheduling | Workloads and Scheduling |
| Pod networking, Services and CoreDNS; Ingress, the Gateway API and Network Policies | Services and Networking |
| Storage | Storage |
| Troubleshooting applications; troubleshooting clusters, nodes and networking | Troubleshooting |
| Final review and exam strategy | all five |

You'll build your own three-node practice cluster on your computer with Multipass in this first section, then use it for every lab: install, break, fix and upgrade. Each section ends with a quiz on its lessons. Labs are where the exam is really won: aim to do every one, then do them again faster.

## A study rhythm that works

- Watch a lesson, then do it on your cluster the same day.
- Type commands; don't paste them. Speed with kubectl comes from your fingers.
- Keep a gap list: every task you couldn't do without help.
- In the last two weeks, take timed mock exams and the simulator sessions, and work through your gap list.

## Key terms

- **Performance-based exam**: graded on the state of real systems, not on chosen answers.
- **Base system**: the machine your exam terminal opens on; you ssh from it to each task's host.
- **Domain**: one of the five weighted areas of the exam curriculum.
