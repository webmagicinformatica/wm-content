# Dashboards that help: variables, layout and good practice

It is two in the morning and an alert has woken you. You open the team dashboard and find forty panels, six shades of green, three different time ranges and one copy of the same graph for every server. By the time you find the panel that matters, ten minutes have gone. A good dashboard answers "is it broken, and where?" in seconds. This page covers the habits that make that happen: template variables, a clear layout, consistency, dashboards as code and annotations.

## Template variables from PromQL

Instead of one dashboard per job or per server, build one dashboard with **variables**: drop-down pickers at the top whose values are filled in by a query to Prometheus.

In Grafana, add a variable of type **Query**, choose the Prometheus data source, and use the **Label values** query type. In the classic text syntax, the two most common variables look like this:

```text
job       label_values(up, job)
instance  label_values(node_uname_info{job="$job"}, instance)
```

- `label_values(up, job)` lists every value of the `job` label on the `up` metric. Because every scrape target has an `up` series, this lists every job.
- The `instance` variable filters by `$job`, so it **depends on** the first one. Pick a job, and the instance list refreshes to show only that job's instances. This is called a chained variable.

Use the variables in panel queries:

```promql
up{job="$job", instance=~"$instance"}
```

### Multi-value variables need `=~`

Turn on **Multi-value** (and often **Include All value**) so people can pick several instances. Grafana then joins the chosen values into a regular expression such as `host-a:9100|host-b:9100`. That only works with the regex matcher `=~`. With `=`, a multi-value selection matches nothing, because no label value literally equals `host-a:9100|host-b:9100`. Prometheus regex matchers are fully anchored, so the pattern still matches whole values only.

## Layout: most important at the top

Read a dashboard like a newspaper: headline first, detail below.

- **Top row: the signals that tell you whether users are hurting.** For a service, use **RED**: Rate (requests per second), Errors (failed requests per second or error ratio) and Duration (latency, such as the 95th percentile). For a resource such as a host or a disk, use **USE**: Utilization, Saturation and Errors.
- **Below: detail rows.** Per-endpoint breakdowns, CPU and memory, garbage collection, queue depth. Put them in **rows** that collapse, so they stay out of the way until you need them. A collapsed row also does not run its queries until you open it, which keeps the dashboard fast.
- **Fewer panels.** If a panel never changed a decision, remove it. A screen of fifteen panels you understand beats sixty you scroll past.

## Consistency

- **Units on every panel**: seconds for latency, requests per second for rates, percent for ratios. Never leave a viewer guessing whether 0.3 means seconds or a ratio.
- **Colours with one meaning**: for example, red only for errors or a breached threshold, used the same way on every dashboard.
- **One time range**: let panels follow the dashboard's time picker instead of setting their own, unless there is a clear reason.
- **Names that match**: the same legend format (`{{instance}}`, `{{path}}`) across panels so lines can be compared.

## Dashboards as code

Every Grafana dashboard is stored as a **JSON model**. You can see it in the dashboard settings or download it with **Export > Export as code**. Treat that JSON like any other code:

- **Version it in Git**, so changes are reviewed and can be rolled back.
- **Provision it from files**, so a new Grafana starts with the same dashboards. A provisioning file tells Grafana which folder of JSON files to load:

```yaml
apiVersion: 1
providers:
  - name: default
    folder: Services
    type: file
    options:
      path: /var/lib/grafana/dashboards
```

Grafana reads files like this from its provisioning `dashboards` folder at start-up and loads every dashboard JSON it finds in `path`. Tools that generate dashboards from code exist too; check the Grafana documentation for the current options.

## Annotations

An **annotation** is a marker on the time axis with a short text, such as "deploy v2.3" or "incident started". Grafana can add them by hand (click a graph while editing) or from a query. A Prometheus annotation query such as:

```promql
changes(process_start_time_seconds{job="api"}[5m]) > 0
```

marks every time the `api` process restarted, which is often a deploy. When latency jumps right after a marker, you have your first clue.

## Dashboards are for diagnosis, alerts are for attention

Nobody watches a screen all night. Do not rely on a red panel to tell someone something is wrong: that is an alert's job. Alerts get a person's attention when a user-facing symptom crosses a line. The dashboard is where that person goes next, to diagnose. A good alert links straight to the dashboard that explains it.

## Worked example: rebuilding a cluttered dashboard

Before: one dashboard per server, 40 panels each, no units, a mix of time ranges.

After:

1. Variables at the top: `job` from `label_values(up, job)`, and `instance` from `label_values(node_uname_info{job="$job"}, instance)` with Multi-value and Include All turned on.
2. First row, always open: request rate, error ratio and 95th percentile latency (RED), each with a unit and a threshold.
3. Second row, collapsed: CPU busy percent, memory and disk per `instance=~"$instance"`.
4. A deploy annotation across all panels.
5. The JSON exported and committed to Git.

## Try it

1. In a Grafana instance you control, open a test dashboard and add a `job` variable with `label_values(up, job)`.
2. Add a panel with `up{job="$job"}` and switch jobs in the picker.
3. Add a collapsed row and move a detail panel into it.
4. Export the dashboard JSON and read the `templating` section, where the variables live.
5. Clean up: delete the test dashboard if you don't want to keep it.

## Exam tips

- `label_values(metric, label)` fills a variable from Prometheus; a chained variable filters by another variable such as `$job`.
- Multi-value and All selections need `=~"$var"`, not `=`.
- RED (rate, errors, duration) suits services; USE (utilization, saturation, errors) suits resources.
- Dashboards help diagnose; alerts get attention. Don't depend on someone watching a dashboard.

## Key terms

- **Template variable**: a dashboard drop-down whose value is inserted into queries.
- **Chained variable**: a variable whose query uses another variable.
- **RED and USE**: two checklists for the top-level signals of services and resources.
- **JSON model**: the JSON document that defines a Grafana dashboard.
- **Provisioning**: loading dashboards and data sources from files at start-up.
- **Annotation**: a marker for an event on a dashboard's time axis.
