# Service discovery in Prometheus: static, file, DNS and Kubernetes

Your team adds three new servers on Monday and removes one on Wednesday. If every change means editing `prometheus.yml` and reloading, sooner or later someone forgets, and a server runs for weeks without monitoring. Prometheus avoids this with service discovery: instead of a fixed list, a job asks a source of truth for its current targets and keeps that list up to date on its own.

## How discovery fits into a job

A scrape job can have one or more discovery blocks. Each one produces a list of targets, every target with an `__address__` and a set of `__meta_*` labels describing where it came from. These targets then go through `relabel_configs`, which can keep, drop or relabel them, and only then are they scraped. Discovery and relabeling are designed to work together: discovery finds everything, relabeling picks what you want.

## static_configs

The simplest form is a fixed list:

```yaml
static_configs:
  - targets: ["db-1.example.com:9100", "db-2.example.com:9100"]
    labels:
      env: prod
```

It suits a handful of servers that rarely change. Every change needs a reload.

## file_sd_configs

File-based discovery reads targets from JSON or YAML files, in the same shape as a static config:

```json
[
  {
    "targets": ["web-1.example.com:9100", "web-2.example.com:9100"],
    "labels": { "env": "prod", "team": "web" }
  }
]
```

```yaml
file_sd_configs:
  - files:
      - /etc/prometheus/targets/*.json
```

The file names can end in `.json`, `.yml` or `.yaml`, and the last part of the path may contain a `*`. Prometheus watches the files and applies changes straight away, without a reload. As a fallback it also re-reads them every `refresh_interval`, which defaults to 5 minutes. Each target gets a `__meta_filepath` label with the file it came from.

File discovery is the universal adapter: any tool that can write a file, such as a configuration management system, a script or an inventory export, can feed Prometheus.

## dns_sd_configs and http_sd_configs

- `dns_sd_configs` looks up DNS names. The default record type is SRV, which carries both a host and a port; for A or AAAA records you also set `port`. Names are refreshed every 30 seconds by default.
- `http_sd_configs` calls an HTTP endpoint that returns the same JSON list as a file, with the `Content-Type` `application/json`. It is refreshed every 60 seconds by default. It suits an internal inventory service.

## Cloud providers and Consul

Prometheus has built-in discovery for many platforms. A few you will meet often:

- `ec2_sd_configs`: AWS EC2 instances, with tags, zone and instance type as meta labels.
- `azure_sd_configs`: Azure virtual machines.
- `gce_sd_configs`: Google Compute Engine instances.
- `consul_sd_configs`: services registered in a Consul catalog.

Each one reads that platform's API, so new instances are picked up without editing the configuration, and each needs read access to that API. Check the configuration documentation for the full list and its options.

## kubernetes_sd_configs

Kubernetes discovery talks to the Kubernetes API and stays in sync with the cluster. You choose a `role`:

| Role | One target per |
|---|---|
| `node` | cluster node (the kubelet) |
| `service` | service port; useful for probing |
| `pod` | pod container port |
| `endpoints` | endpoint of a service |
| `endpointslice` | endpoint in an EndpointSlice |
| `ingress` | ingress path; useful for probing |

Targets carry labels such as `__meta_kubernetes_namespace`, `__meta_kubernetes_pod_name` and `__meta_kubernetes_pod_label_<name>`. They disappear after relabeling unless you copy them into normal labels.

## Worked example

A job reads `/etc/prometheus/targets/*.json`, where `nodes.json` lists two servers with `env: lab` and `team: platform`. A colleague adds a third address to the `targets` list and saves the file. Within seconds the new target appears on **Status > Target health**, already carrying `env="lab"` and `team="platform"`, and no one reloaded anything. On **Status > Service discovery**, the target shows its discovered labels, including `__meta_filepath`, next to the target labels it keeps after relabeling.

If a change does not show up, check that the file is valid JSON and that its name matches the pattern in the job. The Prometheus log reports files it cannot read.

## Try it

1. On a test server, create a folder for target files and a JSON file with one target and one label.
2. Add a job with `file_sd_configs` that reads `*.json` from that folder, check it with `promtool check config` and reload.
3. Add a second target to the JSON file and save it. Watch **Status > Target health** without reloading.
4. Open **Status > Service discovery** and find `__meta_filepath` among the discovered labels.
5. Clean up: remove the job and the file, and reload.

## Exam tips

- File-based discovery picks up changes to its files without a reload; the refresh interval (default 5m) is only a fallback.
- `dns_sd_configs` defaults to SRV records; A and AAAA records need a `port`.
- Kubernetes roles: `node`, `service`, `pod`, `endpoints`, `endpointslice`, `ingress`.
- Discovered targets pass through `relabel_configs` before scraping; `__meta_*` labels are dropped afterwards.
- `http_sd_configs` expects the same JSON format as file-based discovery.

## Key terms

- **Service discovery**: asking a source of truth for the current list of targets.
- **file_sd**: discovery from JSON or YAML files that Prometheus watches.
- **Role**: the kind of Kubernetes object a `kubernetes_sd_configs` block turns into targets.
- **Meta labels**: `__meta_*` labels that describe where a target came from.
