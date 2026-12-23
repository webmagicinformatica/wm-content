# Relabeling: relabel_configs and metric_relabel_configs

Service discovery has just found 400 pods in a cluster. You only want the 30 that expose metrics, you want each one labelled with its namespace, and one library inside them exposes a histogram nobody uses that costs thousands of series. You don't need a separate tool for any of this. Prometheus does it with relabeling: a list of small rules that rewrite labels at a fixed point in the pipeline.

## Where relabeling happens

| Setting | When it runs | What it changes |
|---|---|---|
| `relabel_configs` | before the scrape | targets and their labels; can drop a whole target |
| `metric_relabel_configs` | after the scrape, before storage | individual samples; can drop series |
| `alert_relabel_configs` | before alerts go to Alertmanager | alert labels |
| `write_relabel_configs` | before samples go to remote write | what is sent to remote storage |

Target relabeling is cheap: it runs once per target each time discovery updates. Metric relabeling runs on every sample of every scrape, so keep its rules short. Metric relabeling never touches the synthetic series such as `up`.

## The fields of a rule

Rules run in order, top to bottom, and each rule sees the labels the previous one left. Each rule is a YAML object with these fields:

- `source_labels`: the labels whose values are joined together as the input.
- `separator`: what joins them; default `;`.
- `regex`: a regular expression matched against the joined value; default `(.*)`. It is **anchored at both ends**, so `api` matches only `api`, not `api-v2`. Write `.*api.*` to match anywhere.
- `target_label`: the label to write, for actions that write one.
- `replacement`: the value to write, which can use regex groups; default `$1`.
- `action`: what to do; default `replace`.

## The actions

| Action | Effect |
|---|---|
| `replace` | if the regex matches, write `replacement` into `target_label` |
| `keep` | drop the target or series unless the regex matches |
| `drop` | drop the target or series if the regex matches |
| `labelmap` | copy every label whose **name** matches the regex to a new name built from `replacement` |
| `labeldrop` / `labelkeep` | remove labels whose names match / don't match |
| `hashmod` | set `target_label` to a hash of the source values modulo `modulus`, used to split targets between servers |
| `lowercase` / `uppercase` | write the joined source values in lower or upper case to `target_label` |
| `keepequal` / `dropequal` | keep or drop when the joined source values equal the value of `target_label` |

## The special labels

During target relabeling, each target carries labels that control the scrape:

- `__address__`: the `host:port` to scrape. After relabeling, `instance` is set from it if nothing else set `instance`.
- `__scheme__` and `__metrics_path__`: the scheme and path of the request.
- `__param_<name>`: a URL parameter, for example `__param_target` becomes `?target=...`. The blackbox exporter pattern uses this: it copies `__address__` into `__param_target`, then points `__address__` at the exporter itself.
- `__meta_*`: metadata from service discovery, such as `__meta_kubernetes_namespace`.

Every label that starts with `__` is removed once target relabeling finishes. If you want to keep a value, copy it into a normal label first. For your own temporary labels, use the prefix `__tmp`, which Prometheus never uses itself.

## Worked example

```yaml
scrape_configs:
  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      # 1. keep only pods annotated prometheus.io/scrape: "true"
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        regex: "true"
        action: keep
      # 2. copy the namespace into a normal label
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace
      # 3. turn every pod label into a Prometheus label
      - action: labelmap
        regex: __meta_kubernetes_pod_label_(.+)
    metric_relabel_configs:
      # 4. drop a noisy metric family by name
      - source_labels: [__name__]
        regex: "go_gc_duration_seconds.*"
        action: drop
```

Rule 1 removes every pod without the annotation, so it is never scraped. The annotation is a common convention, not something Prometheus builds in. Rule 2 has no `action`, so it is a `replace` with the default regex `(.*)` and replacement `$1`: it copies the namespace as it is. Rule 3 copies each pod label, such as `app`, to a label of the same name. Rule 4 runs after each scrape and drops the matching series before they are stored, using the metric name, which is the `__name__` label.

## Checking the result

Open **Status > Service discovery** in the Prometheus web UI. For every target it shows the **discovered labels** (before relabeling, including `__meta_*`) and the **target labels** (after). Targets that relabeling dropped are listed as dropped. Recent Prometheus 3 versions can also show the relabeling steps for a target from the **Target health** page. For metric relabeling, compare `scrape_samples_scraped` with `scrape_samples_post_metric_relabeling`.

## Try it

1. Pick a job on a test server and add a `relabel_configs` rule that copies an existing label into a new one, for example `source_labels: [job]` and `target_label: service`.
2. Add a `metric_relabel_configs` rule that drops one metric you don't need by `__name__`.
3. Run `promtool check config`, then reload.
4. On **Status > Service discovery**, compare discovered and target labels.
5. Query `scrape_samples_scraped - scrape_samples_post_metric_relabeling` to see how many samples were dropped.
6. Clean up: remove both rules and reload.

## Exam tips

- `relabel_configs` act on targets before the scrape; `metric_relabel_configs` act on samples after it.
- The default action is `replace`, the default regex `(.*)`, the default replacement `$1` and the default separator `;`.
- Regexes in relabeling are fully anchored.
- `keep` drops whatever does not match; `drop` drops whatever does; `labelmap` works on label **names**.
- Labels starting with `__` disappear after target relabeling; `instance` defaults to `__address__`.

## Key terms

- **Relabeling**: rules that rewrite, filter or create labels at a fixed point.
- **Discovered labels**: a target's labels before relabeling, including metadata.
- **Target labels**: the labels a target keeps after relabeling.
- **Meta labels**: `__meta_*` labels added by service discovery.
