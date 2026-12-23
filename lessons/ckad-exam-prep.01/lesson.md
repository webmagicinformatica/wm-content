# The CKAD exam: five domains, 15 to 20 hands-on tasks, two hours

The Certified Kubernetes Application Developer exam has no multiple-choice questions. You get a remote desktop, a terminal and a browser tab for the documentation, and two hours to solve 15 to 20 real tasks on live Kubernetes clusters. Each task is graded by checking what you left behind: does the Deployment exist, with the right image, in the right namespace? Knowing exactly how the exam works changes how you study: you practise doing, at speed, rather than memorising.

## Who it is for

The CKAD is run by the Cloud Native Computing Foundation (CNCF) and The Linux Foundation. It proves that you can design, build, configure, deploy, observe and expose applications on Kubernetes from the command line. It suits developers, DevOps and platform engineers who ship applications to Kubernetes. There are no prerequisites.

## The five domains

The curriculum (version 1.37, published by the CNCF on GitHub) has five domains:

| Domain | Weight | What it covers |
|---|---|---|
| Application Design and Build | 20% | Container images, choosing workloads (Deployment, DaemonSet, CronJob...), multi-container Pod patterns, persistent and ephemeral volumes |
| Application Deployment | 20% | Blue/green and canary with Kubernetes primitives, rolling updates, Helm, Kustomize |
| Application Observability and Maintenance | 15% | API deprecations, probes, CLI monitoring, container logs, debugging |
| Application Environment, Configuration and Security | 25% | CRDs and operators, authentication, authorization and admission, requests, limits and quotas, ConfigMaps, Secrets, ServiceAccounts, SecurityContexts and capabilities |
| Services and Networking | 20% | NetworkPolicies, Services and troubleshooting access, Ingress rules |

The biggest domain, configuration and security, is a quarter of the exam. Tasks carry different weights too: the exam shows each task's weight, so a long task can be worth more than two short ones.

## Exam facts

- **Format:** online, remotely proctored, performance-based; 15 to 20 tasks; **2 hours**.
- **Passing score:** 66%.
- **Kubernetes version:** the exam runs **Kubernetes v1.37**, and it follows each new minor release within about 4 to 8 weeks.
- **Environment:** a remote Linux desktop with a terminal and Firefox. You start on a host called `base`; each task names the host to `ssh` to, and you `exit` back before the next task. `kubectl` is set up with the `k` alias and Bash completion. Copy and paste in the terminal is Ctrl+Shift+C and Ctrl+Shift+V.
- **Allowed resources:** the Kubernetes documentation (`kubernetes.io/docs`), the Kubernetes blog (`kubernetes.io/blog`) and the Helm documentation (`helm.sh/docs`), plus any link in a task's Quick Reference box. The documentation's own search is allowed; external search results are not.
- **Price and extras:** US$445 at the time of writing, which includes a retake and two sessions on the Killer.sh exam simulator (36 hours each, with graded results). The certification is valid for 2 years.

These facts change. Before you book, read the official CKAD page on the Linux Foundation training site and the candidate handbook.

## How the course maps to the exam

The sections follow the domains in order: images, workloads, multi-container Pods and volumes; deployments, release strategies, Helm and Kustomize; probes, logs, debugging and deprecations; configuration, resources, security and custom resources; then Services, NetworkPolicies and Ingress. Each section ends with a quiz, and almost every section has a lab on your own free kind cluster, written as exam-style tasks with a check. The course closes with two timed drills, a mini mock exam, and two full practice exams.

## How to study for a hands-on exam

- **Practise on a real cluster every day.** Reading about `kubectl` doesn't make you fast; typing it does.
- **Build speed habits early:** generate YAML with `--dry-run=client -o yaml`, use `kubectl explain` for field names, and set the namespace before every task.
- **Learn the documentation's layout,** so you can find an example in seconds when a generator can't help.
- **Plan by weight:** spend the most time on the configuration and security domain, and don't skip the smaller ones.
- **Use the simulator late:** the Killer.sh sessions are harder than the exam; take them in the last two weeks and review every task.

## Exam tips

- Check the task's weight and budget your time: weight times 120 minutes, roughly.
- Always switch to the host and context the task names, and work in the namespace it names.
- Verify every task before moving on; a correct object in the wrong namespace scores nothing.
- Flag a hard task and come back to it, rather than losing ten minutes.

## Key terms

- **Performance-based exam:** an exam graded on the work you do in a live environment.
- **Domain:** one of the five topic areas of the curriculum, each with a weight.
- **Killer.sh:** the exam simulator included with the exam purchase.
- **kind:** Kubernetes in Docker, a free local cluster for practice.
