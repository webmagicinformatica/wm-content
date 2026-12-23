# The CKS exam: six domains, 15 to 20 hands-on tasks, two hours

The Certified Kubernetes Security Specialist (CKS) exam has no multiple-choice questions. You get a remote Linux desktop, a terminal and a set of real clusters, and two hours to make 15 to 20 security changes that a grader will check afterwards. Knowing how that works, and where the marks are, shapes how you prepare.

## The exam at a glance

| Item | Detail (check the official page before you book) |
|---|---|
| Format | Online, remotely proctored, performance-based |
| Tasks | 15 to 20 tasks on the command line |
| Time | 2 hours |
| Passing score | 67% |
| Prerequisite | An active CKA (Certified Kubernetes Administrator) certification |
| Kubernetes version | v1.37 at the time of writing; the exam follows new minor versions within about 4 to 8 weeks of release |
| Price | US$445 for the exam at the time of writing, including two attempts and two exam-simulator sessions |
| Validity | 2 years |
| Results | Emailed within 24 hours |

The Linux Foundation runs the exam with the CNCF. Facts such as price, version and attempts change, so read the official CKS page and the candidate handbook before you book.

## How tasks are delivered and graded

- Each task names a **host**. You connect from the base machine with `ssh <host>`, do the work there, and return to base with `exit` before the next task. Nested ssh is not supported.
- `sudo -i` gives you root on any task host; every host has `kubectl` (with the `k` alias and completion), `yq`, `curl`, `wget` and man pages.
- Tasks are **graded by end state**: the grader checks the cluster and files after the exam, not the commands you typed. A change that isn't saved, applied or persistent doesn't count.
- Tasks carry different weights, and partial credit is possible on many of them.

## The six domains

| Domain | Weight | Examples of what you do |
|---|---|---|
| Cluster Setup | 15% | Network policies, CIS benchmark fixes, Ingress TLS, protecting metadata, verifying binaries |
| Cluster Hardening | 15% | RBAC, service accounts, restricting API access, upgrades |
| System Hardening | 10% | Smaller host OS, least-privilege access, fewer open ports, AppArmor and seccomp |
| Minimize Microservice Vulnerabilities | 20% | Pod Security Standards, Secrets, isolation and sandboxes, pod-to-pod encryption |
| Supply Chain Security | 20% | Minimal images, SBOMs, trusted registries, signing, static analysis |
| Monitoring, Logging and Runtime Security | 20% | Behavioural detection, investigating attacks, immutable containers, audit logs |

The last three domains carry 60% of the marks between them.

## What you may use during the exam

From the browser inside the exam desktop only: the Kubernetes documentation (kubernetes.io/docs, including its search but not external results) and the Kubernetes blog, plus the documentation of Falco, bom, etcd, the NGINX Ingress Controller, Cilium and Istio, and links given in each task's Quick Reference box. Nothing else: no personal notes or bookmarks.

## How the preparation is organised

- **Sections follow the six domains** in order, each ending with a 10-question quiz that checks the ideas.
- **Hands-on labs** run on your own two-node kubeadm cluster with Cilium, built in the first lab, and every lab is an exam-style task with a check.
- A **domain review**, exam technique and a **timed mini exam** close the preparation, and two full **practice exams** let you test yourself by domain weight.

## Try it

1. Open the official CKS page and the CKS curriculum on GitHub, and compare the domains with the table above.
2. Read the "Important Instructions: CKS" page in the candidate handbook.
3. Write down your exam target date, about six to eight weeks from now if you work through one section a week.
4. Nothing to clean up.

## Common mistakes

- Booking the exam without an active CKA: it is a hard prerequisite.
- Practising only on managed clusters, where you can't edit control plane manifests.
- Leaving tasks half done: a change that isn't applied or doesn't survive a restart gets no marks.
- Studying the old Pod Security Policy or AppArmor annotations from outdated guides: the exam uses current Kubernetes.

## Key terms

- **Performance-based exam**: an exam of practical tasks on real systems.
- **Domain**: one area of the curriculum, with its share of the marks.
- **Base node**: the machine you start on and return to between tasks.
- **Quick Reference box**: links to allowed documentation shown with each task.
