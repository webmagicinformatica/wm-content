# Service discovery: monitoring targets that come and go

At 09:00 your web tier runs on two instances, and your monitoring config lists both addresses. By 12:00 traffic has grown and the platform has added three more. One of the original two was replaced and came back with a new IP address. Your config still lists two addresses, one of them wrong. Three busy instances are not monitored at all, and nobody changed a line of config to cause it.

## Why static lists break

A static target list is a file someone edits by hand. It works when servers live for years. It breaks when:

- **autoscaling** adds and removes instances as load changes;
- **containers** are rescheduled onto other hosts and get new addresses;
- **Kubernetes pods** are replaced on every deploy, each with a new IP address and name;
- **instances are replaced** after a failure or an upgrade.

In these environments the list is out of date within hours. The result is the worst kind of monitoring gap: missing targets produce no errors, they are simply absent.

## What service discovery does

**Service discovery** means the monitoring system asks a **source of truth** for the current list of targets, instead of reading a list someone typed. Common sources are:

| Source | What it knows |
|---|---|
| A cloud provider's API | The running virtual machines, with their zones and tags |
| Kubernetes | Pods, services, endpoints and nodes, with their labels and namespaces |
| Consul | Services registered by the applications themselves |
| DNS | The addresses behind a name, for example through SRV or A records |
| A file | A JSON or YAML list written by another tool, such as a deploy script |

The monitoring system **refreshes** the list on its own, on a schedule or when it is told something changed. A new instance is monitored within moments of appearing, and a removed one drops out, without anyone editing the monitoring config.

## Metadata becomes labels

Discovered targets arrive with **metadata**: the zone, the instance type, the team tag, the pod name, the namespace. This is valuable, because it tells you what each target is. You can copy chosen metadata into the labels of the target's metrics, so you can filter and group by `team`, `zone` or `pod` later.

In Prometheus, discovered metadata appears as temporary labels that start with `__meta_`, such as `__meta_kubernetes_pod_name`. **Relabeling** rules copy the ones you want into normal labels. Labels that start with `__` are dropped once relabeling is finished, so anything you don't copy is not stored. Relabeling can also keep or drop whole targets, for example only pods that carry a certain annotation.

## How it pairs with pull

Service discovery and pull collection fit together in two steps:

1. **Discover**: ask the source of truth which targets exist right now.
2. **Scrape**: fetch metrics from each discovered target on schedule.

Because the server holds the list, it also knows which targets should exist. If a discovered target fails its scrape, that shows up as a failure (`up` = 0). If a target is removed from the source of truth, it is removed from monitoring, and its series stop.

## Worked example

This Prometheus scrape configuration discovers every pod in a Kubernetes cluster and keeps two pieces of metadata as labels:

```yaml
scrape_configs:
  - job_name: pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace
      - source_labels: [__meta_kubernetes_pod_name]
        target_label: pod
```

- `kubernetes_sd_configs` with `role: pod` asks the Kubernetes API for the current pods.
- The two relabel rules copy the namespace and pod name into the labels `namespace` and `pod`.
- When a deploy replaces a pod, the old one disappears from the list and the new one appears, with no config change.

If a target seems to be missing, open **Status > Service discovery** in the Prometheus web interface. It shows each discovered target with its labels before and after relabeling.

Without Kubernetes, `file_sd_configs` gives the same benefit: another tool writes a JSON file of targets, and Prometheus notices when the file changes.

```json
[
  {"targets": ["203.0.113.11:9100", "203.0.113.12:9100"], "labels": {"team": "web", "zone": "a"}}
]
```

## Try it

1. List where the current set of your servers, containers or pods is recorded: a cloud console, a cluster, a registry or a spreadsheet.
2. For each, note whether a monitoring system could read it automatically.
3. Pick two pieces of metadata you would want as labels, such as team and zone.
4. Write down what happens today when a new instance starts. Who adds it to monitoring?

## Exam tips

- Service discovery solves targets that change: autoscaling, containers and pods with new addresses.
- Prometheus supports many discovery mechanisms, including Kubernetes, cloud provider APIs, Consul, DNS and files.
- Discovered metadata arrives as `__meta_` labels; relabeling copies what you need, and labels starting with `__` are dropped afterwards.
- Discovery decides what to scrape; pull then scrapes each target, so a discovered target that fails shows `up` = 0.

## Key terms

- **Static configuration**: a target list edited by hand.
- **Service discovery**: getting the current targets from a source of truth automatically.
- **Source of truth**: the system that knows what is running, such as a cloud API or Kubernetes.
- **Metadata**: facts about a target, such as zone, team or pod name.
- **Relabeling**: rules that turn metadata into labels, or keep and drop targets.
