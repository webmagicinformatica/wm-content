# Shipping logs: Grafana Alloy, the OpenTelemetry Collector and the end of Promtail

Your containers write logs to standard output, and you want them in Grafana Loki with useful labels. Most tutorials you find install Promtail. That tool has reached end of life, so following them builds on something that no longer gets fixes. Today there are two good routes: **Grafana Alloy** and the **OpenTelemetry Collector**. Think of them as two brands of delivery van; Promtail was an old van that is now off the road.

## What changed

- **Promtail** reached end of life on **2 March 2026**.
- **Grafana Agent** was retired before it.
- **Grafana Alloy** replaces both. It can convert old configurations for you:

```bash
alloy convert --source-format=promtail --output=config.alloy promtail.yaml
```

Read the converted file before you use it: the converter reports anything it could not translate.

## Grafana Alloy

**Alloy** is Grafana's OpenTelemetry Collector distribution with Prometheus pipelines built in. It is configured in its own syntax: **components**, each with a label, wired together by passing one component's exports to another's arguments.

```alloy
discovery.docker "containers" {
  host = "unix:///var/run/docker.sock"
}

discovery.relabel "containers" {
  targets = discovery.docker.containers.targets
  rule {
    source_labels = ["__meta_docker_container_name"]
    regex         = "/(.*)"
    target_label  = "service_name"
  }
}

loki.source.docker "containers" {
  host          = "unix:///var/run/docker.sock"
  targets       = discovery.docker.containers.targets
  relabel_rules = discovery.relabel.containers.rules
  forward_to    = [loki.process.clean.receiver]
}

loki.process "clean" {
  stage.drop {
    expression = ".*GET /healthz.*"
  }
  forward_to = [loki.write.local.receiver]
}

loki.write "local" {
  endpoint {
    url = "http://loki:3100/loki/api/v1/push"
  }
}
```

Reading it top to bottom:

1. `discovery.docker` finds running containers through the Docker socket.
2. `discovery.relabel` turns the container name into a `service_name` label (removing the leading slash Docker adds).
3. `loki.source.docker` reads each container's logs and applies those labels.
4. `loki.process` drops health-check lines before they are stored.
5. `loki.write` pushes the rest to Loki.

Alloy has a **debugging UI**, on port 12345 by default, that draws this graph of components and shows each one's health and current values. In a container, start Alloy with `--server.http.listen-addr=0.0.0.0:12345` so you can reach it.

## The OpenTelemetry route

If you standardize on OpenTelemetry:

- applications send **OTLP logs** to a Collector, using a logs bridge from their logging library; or
- the Collector's **`filelog` receiver** reads log files, for example container log files on the node.

The Collector then exports to **Loki's native OTLP endpoint** with the `otlp_http` exporter, batching in its sending queue:

```yaml
exporters:
  otlp_http/loki:
    endpoint: http://loki:3100/otlp
    sending_queue:
      batch:
        flush_timeout: 5s
```

Loki maps well-known resource attributes such as `service.name` to labels and stores the rest as structured metadata.

## Setting labels at the agent

The agent is the best place to decide labels, because it knows where each line came from:

- from **container names** or Docker labels;
- from **Kubernetes metadata**: namespace, pod, container and the owning workload.

It is also the place to **drop or rewrite noisy lines** (health checks, debug output) and to remove secrets before anything is stored. Keep labels few and low in cardinality; put ids in the line or in structured metadata.

## Docker and Kubernetes specifics

- **Docker**: the agent reads logs through the Docker socket (`/var/run/docker.sock`), which gives it a lot of power over the host. Mount it read-only where you can and run the agent only where you trust it.
- **Kubernetes**: container logs are files under `/var/log/pods` on each node. Run the agent as a **DaemonSet**, one per node, with that path mounted, and add pod metadata from the Kubernetes API.

## Choosing

| | Grafana Alloy | OpenTelemetry Collector |
|---|---|---|
| Configuration | Alloy syntax, components | YAML pipelines |
| Fits best | Grafana's stack: Loki, Mimir, Tempo, Pyroscope | Standardizing on OpenTelemetry everywhere |
| Logs to Loki | `loki.write` or OTLP | OTLP to Loki's `/otlp` endpoint |

Both can do both: Alloy has OpenTelemetry components, and the Collector can send to Loki. Pick the one your team will run for all signals.

## Worked example: Docker logs two ways

1. Four containers write JSON logs to stdout.
2. **Route A**: Alloy, with the configuration above, discovers them through the Docker socket, labels each stream with `service_name`, drops `GET /healthz` lines and pushes to Loki.
3. **Route B**: the same applications send OTLP logs to a Collector, which exports to `http://loki:3100/otlp`; `service.name` becomes `service_name`, and `trace_id` lands in structured metadata.
4. In Grafana, `{service_name="checkout"}` returns the same events either way.

## Try it

1. Save the Alloy configuration above as `config.alloy`.
2. Run `docker run --rm -v "$(pwd)/config.alloy:/etc/alloy/config.alloy" grafana/alloy:v1.23.0 fmt /etc/alloy/config.alloy` to check that it parses; a syntax error is reported with its line.
3. If you have an old Promtail file, run `alloy convert --source-format=promtail` on it the same way and read the result.
4. Clean up: delete the files you created.

## Common mistakes

- Following tutorials that install Promtail or Grafana Agent.
- Turning container ids or pod names into labels.
- Mounting the Docker socket writable into containers you don't control.
- Using the converted Alloy file without reading the converter's warnings.

## Key terms

- **Grafana Alloy**: Grafana's OpenTelemetry Collector distribution, configured with components.
- **Component**: one labelled block in an Alloy configuration.
- **`filelog` receiver**: the Collector component that reads log files.
- **Loki OTLP endpoint**: `/otlp` on Loki, for OTLP logs.
- **DaemonSet**: a Kubernetes workload that runs one pod per node.
