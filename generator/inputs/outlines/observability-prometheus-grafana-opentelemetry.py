"""The planned outline of Observability: Prometheus, Grafana and OpenTelemetry (wm-lms BLUEPRINT v93, CB49-02).

Planned in a Claude session on 25 Dec 2026 from the current Prometheus, Grafana, OpenTelemetry, Loki and Tempo
documentation (versions in the notes below). Not an exam course. The content is written in Claude sessions (owner,
22 Dec: no API key): the generator's dry run writes the prompts, and the session answers them in the generator's own
formats (tools/ingest_answers.py). Run once to write courses/<slug>.yaml and the lesson and lab meta files
(re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/observability-prometheus-grafana-opentelemetry.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "observability-prometheus-grafana-opentelemetry"

WHERE = "a GitHub Codespace (free monthly hours) or your own computer with Docker, in the lab folder obs-lab/"
WHERE_K8S = "a GitHub Codespace (4-core machine recommended) or your own computer with Docker, kind, kubectl and Helm"


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers,
            "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, *, analogy=""):
    """A new shared lesson (obs.*): written course-neutral for every course that needs it."""
    return L(title, minutes, after, covers, show, kind="new", ref=ref, analogy=analogy)


def R(ref, title):
    """A shared library lesson reused as written (title, length, brief and its one video are the library's)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="20%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = "Keep the obs-lab folder for the next lab. When you stop for the day run `docker compose down` and stop the Codespace so it doesn't use your free hours."

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: observability and your lab",
    "lessons": [
        R("core-obs.01", "Monitoring vs observability: metrics, logs and traces"),
        N("obs.01", "The open observability stack: Prometheus, Grafana, OpenTelemetry, Loki and Tempo", 6,
          "Name what each open source observability tool does, how they fit together, and which older tools have been replaced.",
          ["the jobs in any observability stack: instrument, collect and process, store, query and visualize, alert",
           "Prometheus for metrics (CNCF graduated), OpenTelemetry as the vendor-neutral standard for producing and moving telemetry (CNCF, the second most active project after Kubernetes)",
           "Grafana as the place to look, with Loki for logs, Tempo for traces, Mimir for long-term metrics and Pyroscope for profiles (the 'LGTM' stack); Jaeger as the CNCF tracing backend, now built on the OpenTelemetry Collector (v2)",
           "the collectors: the OpenTelemetry Collector and Grafana Alloy (an OpenTelemetry Collector distribution with Prometheus pipelines)",
           "what changed recently: Promtail reached end of life on 2 March 2026 and Grafana Agent before it (both replaced by Alloy); Jaeger v1 retired in favour of v2; Prometheus 3 accepts OTLP; OpenTelemetry profiles in public alpha; eBPF instrumentation (OBI) reached 1.0",
           "open source vs managed: the same tools run as Grafana Cloud, Amazon Managed Service for Prometheus, Google Cloud Managed Service for Prometheus or Azure Monitor managed Prometheus, and OTLP lets you switch backends without re-instrumenting"],
          "a pipeline diagram: an app with OpenTelemetry on the left, the Collector in the middle, Prometheus, Loki and Tempo as stores, Grafana on the right; then a 'replaced by' card for Promtail, Grafana Agent and Jaeger v1.",
          analogy="Like a postal system: OpenTelemetry is the standard envelope, the Collector is the sorting office, and Prometheus, Loki and Tempo are the warehouses Grafana reads from."),
        L("Your observability lab: Docker Compose in a Codespace or on your laptop", 6,
          "Start the lab stack (Prometheus, node exporter, Grafana and a small two-service shop app) and open each web UI.",
          ["two free ways to run the labs: a GitHub Codespace from the blank template (it has Docker; stop it when done to save free hours) or Docker Desktop or Docker Engine on your own computer",
           "the lab folder `obs-lab/` with `compose.yaml`, built up lab by lab: prometheus/, grafana/, otel/, loki/, tempo/ and app/",
           "pinned images: prom/prometheus v3.17.0, prom/node-exporter v1.13.1, grafana/grafana 13.4.1 and later otel/opentelemetry-collector-contrib 0.167.0, grafana/loki 3.7.11, grafana/tempo 3.1.2, grafana/alloy v1.23.0",
           "the shop app: a small Python Flask service called shop that calls a second service called inventory; a load generator keeps traffic flowing; it slows down and fails a little on purpose so there is something to find",
           "ports: Prometheus 9090, Grafana 3000, shop 8080, and how a Codespace forwards them (the Ports tab)",
           "`docker compose up -d --build`, `docker compose ps`, `docker compose logs shop` and `docker compose down`; the two Kubernetes labs use kind (Kubernetes in Docker)"],
          "the Compose services on one network with their ports, then the Prometheus Target health page with every target UP and Grafana's home page.",
          analogy="The Compose file is a recipe card: the same card gives you the same kitchen on any computer."),
    ],
    "labs": [
        LAB("Lab: Start Prometheus, Grafana and the shop app with Docker Compose", 3, 25,
            ["Create a Codespace from the blank template (or open a terminal with Docker) and make the folder obs-lab with app/ and prometheus/ subfolders.",
             "Write app/app.py, app/requirements.txt and app/Dockerfile for the two-service shop app.",
             "Write prometheus/prometheus.yml with jobs for Prometheus, node exporter and the two app services.",
             "Write compose.yaml with prometheus, node-exporter, grafana, shop, inventory and loadgen, then run docker compose up -d --build.",
             "Open Prometheus (9090) and check Status > Target health shows four targets UP; run the query up.",
             "Call the shop's /checkout and /metrics on port 8080 and read docker compose logs shop; open Grafana on 3000 and log in."],
            "Every target is UP, `up` returns four series with value 1, /checkout answers and the shop's logs show JSON lines.",
            KEEP),
    ],
    "quiz": {"focus": [
        "The difference between monitoring and observability",
        "Which signal answers 'where did the time go across services'",
        "What OpenTelemetry standardizes and what it does not store",
        "What Loki, Tempo and Mimir each store",
        "What replaced Promtail and Grafana Agent",
        "Jaeger v2 and its relationship to the OpenTelemetry Collector",
        "OTLP as the protocol that lets you change backends",
        "Which service the shop app calls on /checkout",
        "The default ports of Prometheus and Grafana",
        "What the `up` metric means for a target",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Signals: metrics, logs and traces",
    "lessons": [
        R("core-obs.02", "Metrics: counters, gauges, histograms and the RED and USE methods"),
        R("core-obs.03", "Logs that help: structure, levels and retention"),
        R("core-obs.04", "Distributed tracing and OpenTelemetry in one picture"),
        R("core-obs.07", "Push vs pull: how metrics reach the monitoring system"),
    ],
    "labs": [
        LAB("Lab: Read the shop's metrics and logs like an on-call engineer", 4, 20,
            ["With the stack running, open the shop's /metrics page and find the counter, the histogram buckets, _sum and _count.",
             "Name the RED values the shop exposes and the USE values node exporter exposes.",
             "Read docker compose logs for shop and inventory, filter the JSON lines with grep and jq, and find an error line.",
             "Make the shop fail more with ERROR_RATE=0.3, recreate it, and watch the 500 counter climb on /metrics.",
             "Write down which signal answers 'how many', 'which request' and 'where did the time go' for the shop."],
            "You can point to the RED metrics on /metrics, you found an error log line with jq, and the 500 counter grew after raising ERROR_RATE.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Counter vs gauge for a value",
        "What the RED method measures",
        "What the USE method measures",
        "Why a histogram exposes _bucket, _sum and _count",
        "Why structured logs are easier to search",
        "Which log level an error belongs at",
        "What a span and a trace are",
        "How a trace id ties services together",
        "Pull vs push and which Prometheus uses",
        "When a push model is the better fit",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Prometheus: architecture, data model and scraping",
    "lessons": [
        R("obs-prometheus.01", "Prometheus architecture: server, TSDB, exporters, Pushgateway and Alertmanager"),
        R("obs-prometheus.02", "The Prometheus data model: metric names, labels, samples and series"),
        R("obs-prometheus.04", "Metric types in Prometheus: counter, gauge, histogram and summary"),
        R("obs-prometheus.06", "prometheus.yml: global settings, scrape configs and rule files"),
        R("obs-prometheus.07", "Scraping in detail: jobs, instances, up and scrape metadata"),
        R("obs-prometheus.05", "Label cardinality: why too many labels hurt"),
    ],
    "labs": [
        LAB("Lab: Configure scraping, labels and relabeling for the shop", 5, 30,
            ["Split the shop job into shop and inventory targets with a static label env=lab and check them on Target health.",
             "Use relabel_configs to copy the service name from the address into a service label.",
             "Read scrape metadata with scrape_duration_seconds, scrape_samples_scraped and up.",
             "Check the config with promtool check config and reload Prometheus with POST /-/reload.",
             "Open Status > TSDB status and find the metric names with the most series."],
            "Targets carry env and service labels, promtool reports SUCCESS, and you can name the three metrics with the most series.",
            KEEP),
    ],
    "quiz": {"focus": [
        "The parts of the Prometheus architecture",
        "What makes a time series unique",
        "Counter, gauge, histogram and summary",
        "scrape_interval and evaluation_interval",
        "What job and instance labels are",
        "The automatic metrics each scrape writes",
        "relabel_configs and when it runs",
        "How to reload Prometheus without a restart",
        "What label cardinality is",
        "Why a user id must not be a label",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "PromQL essentials",
    "lessons": [
        R("obs-prometheus.12", "PromQL basics: instant vectors, range vectors, scalars and strings"),
        R("obs-prometheus.13", "Selectors and label matchers: =, !=, =~ and !~"),
        R("obs-prometheus.15", "rate, irate and increase for counters"),
        R("obs-prometheus.17", "Aggregating over dimensions: sum, avg, count and topk with by and without"),
        R("obs-prometheus.22", "Histograms and histogram_quantile: percentiles from buckets"),
        R("obs-prometheus.25", "Recording rules: precompute queries and name them well"),
    ],
    "labs": [
        LAB("Lab: PromQL drill on the shop's traffic", 5, 30,
            ["Select the shop's request counter with exact and regex matchers.",
             "Turn it into requests per second with rate over 1m and 5m windows.",
             "Sum by service and code, then compute the error ratio per service.",
             "Compute the 95th percentile latency per service with histogram_quantile over rate of the buckets.",
             "Find the top 3 series by request rate with topk."],
            "You have working queries for request rate, error ratio and p95 latency per service, and can explain each.",
            KEEP),
        LAB("Lab: Recording rules for the shop's RED metrics", 6, 25,
            ["Write prometheus/rules/shop-recording.yml with service:shop_requests:rate5m, service:shop_errors:ratio_rate5m and service:shop_latency_seconds:p95_5m.",
             "Add rule_files to prometheus.yml and check both files with promtool.",
             "Reload Prometheus and read the rules on Status > Rules.",
             "Query the recorded series and compare them with the raw expressions.",
             "Test one rule with promtool test rules and a small test file."],
            "The three rules show OK on the Rules page, their series return data, and promtool test rules passes.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Instant vector vs range vector",
        "Regex matchers =~ and !~",
        "Why rate needs a counter and a range",
        "rate vs irate vs increase",
        "sum by vs sum without",
        "Computing an error ratio",
        "histogram_quantile inputs",
        "Why you aggregate buckets by le",
        "The level:metric:operations naming rule",
        "What promtool test rules checks",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Instrumentation and exporters",
    "lessons": [
        R("obs-prometheus.26", "Client libraries: instrument your own code"),
        R("obs-prometheus.28", "Naming metrics and labels: units, suffixes and base units"),
        R("obs-prometheus.29", "Exporters: node exporter and the exporter ecosystem"),
        R("obs-prometheus.30", "The blackbox exporter: probing endpoints from the outside"),
    ],
    "labs": [
        LAB("Lab: Add business metrics to the shop with the Prometheus client", 2, 30,
            ["Add a counter shop_orders_total with an item label and a gauge shop_inflight_requests to app.py.",
             "Rebuild the app and read the new series on /metrics.",
             "Check the names against the naming rules (base units, _total, no unit in labels).",
             "Query orders per item per minute and the in-flight gauge in Prometheus."],
            "shop_orders_total and shop_inflight_requests appear on /metrics and in Prometheus with sensible values.",
            KEEP),
        LAB("Lab: Probe the shop from the outside with the blackbox exporter", 4, 25,
            ["Add prom/blackbox-exporter v0.30.0 to compose.yaml with an http_2xx module.",
             "Add a blackbox scrape job that relabels the target into the module's ?target= parameter.",
             "Query probe_success and probe_duration_seconds for the shop.",
             "Stop the shop container and watch probe_success drop to 0 while up for the blackbox job stays 1."],
            "probe_success is 1 while the shop runs and 0 after you stop it, and you can explain why up stays 1.",
            KEEP),
    ],
    "quiz": {"focus": [
        "What a client library does",
        "Where to put a counter vs a histogram in a handler",
        "The _total suffix and base units",
        "Why units go in the name, not a label",
        "What node exporter measures",
        "Exporters for software you can't change",
        "How the blackbox exporter gets its target",
        "probe_success vs up",
        "Why a probe measures from the user's side",
        "Choosing between instrumenting and exporting",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Alerting with Prometheus and Alertmanager",
    "lessons": [
        R("core-obs.05", "Alerting without noise: symptoms, thresholds and on-call"),
        R("obs-prometheus.32", "Alerting rules: expr, for, keep_firing_for, labels and annotations"),
        R("obs-prometheus.33", "Alertmanager: routing tree, receivers and grouping"),
    ],
    "labs": [
        LAB("Lab: Alert on the shop's error ratio and route it with Alertmanager", 3, 35,
            ["Write prometheus/rules/shop-alerts.yml with ShopHighErrorRatio (for 1m, severity page) and ShopTargetDown.",
             "Add prom/alertmanager v0.35.1 and a small webhook receiver container to compose.yaml.",
             "Write alertmanager/alertmanager.yml with a route that groups by alertname and service and sends to the webhook.",
             "Point Prometheus at Alertmanager, check with promtool and amtool, and reload.",
             "Raise ERROR_RATE on the shop, watch the alert go Pending then Firing, and read the notification in the webhook's logs.",
             "Create a silence with amtool and see the next notification stop."],
            "The alert reaches Firing, the webhook logs a notification with the grouped labels, and a silence stops further notifications.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Alerting on symptoms vs causes",
        "What the for clause does",
        "Pending vs Firing",
        "keep_firing_for",
        "Labels vs annotations on an alert",
        "Where routing happens",
        "group_by and group_wait",
        "repeat_interval",
        "Silences vs inhibition",
        "What amtool check-config checks",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Grafana: dashboards, dashboards as code and alerting",
    "lessons": [
        R("obs-grafana.01", "Grafana with Prometheus: data source, panels and queries"),
        R("obs-grafana.02", "Dashboards that help: variables, layout and good practice"),
        N("obs.02", "Grafana dashboards as code: provisioning, Git Sync and the dashboard schema", 7,
          "Keep Grafana data sources and dashboards in files or Git so every environment gets the same ones, and know which method to pick.",
          ["why dashboards as code: review, history, the same dashboards in every environment, no 'who changed this panel'",
           "file provisioning: YAML under /etc/grafana/provisioning/datasources and /dashboards; a dashboard provider points at a folder of JSON files; `uid` keeps links stable; `allowUiUpdates` and what happens to UI edits",
           "the dashboard JSON model: panels, targets, templating and the schema version; Grafana 13 turns on dynamic dashboards and the v2 schema (layouts, tabs, conditional rendering) and converts older dashboards when they open",
           "Git Sync (generally available in Grafana 13): connect a folder to a GitHub, GitLab or Bitbucket repository, save from the UI as a commit or pull request",
           "other ways: the Grafana HTTP API, the Terraform provider, the Grafana Foundation SDK (dashboards in Go, TypeScript or Python) and the grafanactl CLI",
           "export from the UI (Export > Export as JSON), the 'Export for sharing externally' option for data source inputs, and choosing: provisioning for a small self-run Grafana, Git Sync for teams editing in the UI, Terraform for platforms"],
          "a Git repository with datasources.yaml and a dashboards folder flowing into Grafana at start-up, then the Grafana 13 save dialog offering 'Save as pull request'.",
          analogy="Provisioning is like a building's floor plan: rebuild the building anywhere and every room is where the plan says."),
        N("obs.03", "Grafana Alerting: alert rules, contact points and notification policies", 7,
          "Create a Grafana-managed alert rule, send it to a contact point through a notification policy, and decide when to use Grafana Alerting or Prometheus with Alertmanager.",
          ["Grafana Alerting is built on Alertmanager concepts: alert rules, contact points (email, Slack, webhook and many more), notification policies (a routing tree with matchers and grouping), silences and mute timings",
           "a Grafana-managed rule: a query, expressions (reduce, math, threshold), the evaluation group and its interval, the pending period, and the no-data and error states",
           "labels and annotations, summary and description templates, and links back to the panel",
           "data source-managed rules: Grafana can show and edit Prometheus and Loki rules that the data source itself evaluates",
           "which to choose: Prometheus rules and Alertmanager when rules live with the metrics and in Git; Grafana-managed rules when one rule mixes data sources or teams manage alerts in the UI; avoid two systems paging for the same thing",
           "alert rules as code: file provisioning of rules, contact points and policies, the export button, Terraform"],
          "an alert rule moving from Normal to Pending to Alerting, then the notification policy tree routing it to a webhook contact point.",
          analogy="The alert rule is the smoke detector; the notification policy is the building's call list that decides who gets the phone call."),
    ],
    "labs": [
        LAB("Lab: Provision the Prometheus data source and a RED dashboard as code", 3, 35,
            ["Write grafana/provisioning/datasources/datasources.yaml for Prometheus with a fixed uid.",
             "Write a dashboard provider and a dashboards/shop-red.json dashboard with rate, error ratio and p95 panels and a service variable.",
             "Mount the folders in the grafana service and recreate it.",
             "Open the provisioned dashboard, change the service variable, and try to save a UI edit.",
             "Export the dashboard as JSON and compare it with your file."],
            "Grafana starts with the Prometheus data source and the Shop RED dashboard already there, and the service variable filters every panel.",
            KEEP, ui="40%"),
        LAB("Lab: A Grafana-managed alert with a webhook contact point", 4, 30,
            ["Create a webhook contact point that posts to the webhook receiver container.",
             "Create an alert rule on the shop's error ratio with a threshold expression and a 1m pending period.",
             "Route it with a notification policy matching team=shop.",
             "Raise the shop's ERROR_RATE and watch the rule go Pending then Firing; read the webhook's logs.",
             "Export the rule as YAML from the UI to see what provisioning would look like."],
            "The Grafana rule reaches Firing and the webhook receiver logs Grafana's notification.",
            KEEP, ui="60%"),
    ],
    "quiz": {"focus": [
        "What a Grafana data source stores",
        "Why $__rate_interval is used with rate",
        "Dashboard variables",
        "File provisioning folders",
        "Why a dashboard needs a stable uid",
        "What Git Sync does",
        "The parts of a Grafana-managed alert rule",
        "Contact points vs notification policies",
        "Data source-managed vs Grafana-managed rules",
        "Avoiding two systems paging for one problem",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "OpenTelemetry: instrumenting applications",
    "lessons": [
        N("obs.04", "OpenTelemetry explained: API, SDK, OTLP and the status of each signal", 7,
          "Explain what OpenTelemetry provides, how its API, SDK and exporters fit together, and which signals are stable.",
          ["OpenTelemetry (OTel): a CNCF project that standardizes how telemetry is produced and moved, vendor-neutral; it does not store or show data",
           "the parts: the specification, the API (what libraries call), the SDK (what the application configures: providers, processors, exporters, samplers), instrumentation libraries, the Collector and OTLP",
           "OTLP over gRPC (port 4317) and HTTP/protobuf (port 4318), and the standard environment variables OTEL_SERVICE_NAME, OTEL_EXPORTER_OTLP_ENDPOINT, OTEL_EXPORTER_OTLP_PROTOCOL, OTEL_RESOURCE_ATTRIBUTES",
           "signal status: traces, metrics and logs stable in the specification and the main languages; baggage stable; profiles in public alpha since March 2026",
           "the logs bridge: OpenTelemetry does not replace your logging library, it bridges it (for example Python logging) and adds trace context",
           "declarative configuration (one YAML file for the SDK) as the newer way to configure, and language support levels: check each language's status page"],
          "layers: application code calling the API, the SDK with a span processor and exporter, OTLP arrows to a Collector; then a status board: traces, metrics, logs Stable, profiles Alpha.",
          analogy="The API is the electrical socket in the wall, the SDK is the wiring behind it, and OTLP is the standard plug shape every appliance uses."),
        N("obs.05", "Resources, semantic conventions and context propagation", 7,
          "Describe a service with resource attributes, name telemetry with semantic conventions, and explain how trace context crosses service boundaries.",
          ["a resource describes what produced the telemetry: service.name (the one attribute you must set), service.version, deployment.environment.name, host and k8s attributes, and resource detectors",
           "semantic conventions: agreed names such as http.request.method, http.response.status_code, url.path, server.address, db.system.name, so every tool reads the same fields; the HTTP conventions are stable and old names such as http.method were replaced",
           "spans: name, kind (server, client, internal, producer, consumer), start and end, attributes, events, links and status (unset, ok, error)",
           "context propagation: the W3C traceparent header carries trace id, parent span id and flags from service to service; tracestate for vendor data; propagators configured with OTEL_PROPAGATORS",
           "baggage: key-value pairs that travel with the request (for example a tenant id) and are not added to spans unless you copy them; never put secrets in baggage",
           "what breaks traces: a hop that does not forward the header, a queue without context injection, mixed propagators"],
          "a request crossing three services with a traceparent header shown at each hop, then the resulting trace waterfall with matching trace ids.",
          analogy="traceparent is the parcel's tracking number: every depot scans it, so you can see the whole journey."),
        N("obs.06", "Instrumenting a service with the OpenTelemetry SDK: spans, attributes and metrics", 7,
          "Add manual spans, attributes, events and metrics to a Python service with the OpenTelemetry SDK and send them over OTLP.",
          ["setting up a TracerProvider with a Resource, a BatchSpanProcessor and an OTLP exporter (or ConsoleSpanExporter for local tests)",
           "getting a tracer and starting spans with `start_as_current_span`; nested spans become children automatically through context",
           "adding attributes, events (`add_event`), recording exceptions and setting status to error",
           "metrics with a MeterProvider and a PeriodicExportingMetricReader: counters, up-down counters, histograms and observable gauges; attributes as dimensions, and the same cardinality rules as Prometheus labels",
           "the OpenTelemetry metric model: temporality (cumulative vs delta) and why Prometheus wants cumulative; exponential histograms",
           "combining manual and automatic instrumentation: library spans from instrumentation packages, your own spans for business steps; naming spans by operation, not by id"],
          "Python code adding a span around a 'reserve stock' step with an attribute and an event, then the span appearing as a child in the trace view.",
          analogy="Automatic instrumentation draws the map's roads; manual spans add the landmarks that matter to your business."),
        N("obs.07", "Zero-code instrumentation: language agents and eBPF with OBI", 6,
          "Instrument a service without changing its code, using a language agent or eBPF, and know the limits of each.",
          ["zero-code instrumentation: telemetry from libraries and frameworks with no code change, configured by environment variables",
           "language agents: the Java agent (`-javaagent`), Python's `opentelemetry-instrument` with `opentelemetry-bootstrap`, Node.js `--require @opentelemetry/auto-instrumentations-node/register`, .NET automatic instrumentation; Go has no runtime agent",
           "OpenTelemetry eBPF Instrumentation (OBI): watches network calls in the kernel and creates HTTP, gRPC and database spans and RED metrics for any language; v1.0 released in 2026, started from the Grafana Beyla donation; needs elevated privileges and Linux",
           "what zero-code gives you and what it doesn't: request spans and metrics yes, business attributes no; add manual spans where it matters",
           "choosing: agent when you own the runtime, OBI for many services in many languages or binaries you can't change, SDK code for business detail",
           "on Kubernetes, the OpenTelemetry Operator injects agents with an annotation (covered later)"],
          "the same Flask service started three ways: plain, with opentelemetry-instrument, and next to an OBI container, each producing a server span.",
          analogy="An agent is a sound engineer inside the band; eBPF is a microphone in the room that hears every instrument without touching it."),
    ],
    "labs": [
        LAB("Lab: Zero-code OpenTelemetry for the shop with opentelemetry-instrument", 4, 30,
            ["Add opentelemetry-distro and opentelemetry-exporter-otlp to the app and run opentelemetry-bootstrap in the Dockerfile.",
             "Start the app with opentelemetry-instrument and OTEL_TRACES_EXPORTER=console for both services.",
             "Call /checkout and read the console spans: find the trace id shared by shop and inventory.",
             "Find the traceparent header in an inventory span's parent id and the HTTP semantic convention attributes.",
             "Switch the exporter to OTLP and point it at a Collector with the debug exporter."],
            "Spans from shop and inventory share one trace id, and the Collector's debug output prints the spans received over OTLP.",
            KEEP),
        LAB("Lab: Add manual spans, attributes and metrics with the SDK", 4, 30,
            ["Add a reserve_stock span with an item attribute and an event to the inventory handler.",
             "Record an exception and set the span status to error when the reservation fails.",
             "Add an OpenTelemetry counter shop.items.sold with an item attribute.",
             "Rebuild, generate traffic and find the new span, attribute, event and metric in the Collector's debug output."],
            "The Collector's debug output shows the reserve_stock span as a child of the server span with its attribute, event and status, and the shop.items.sold metric.",
            KEEP),
    ],
    "quiz": {"focus": [
        "What OpenTelemetry does not do",
        "API vs SDK",
        "OTLP ports for gRPC and HTTP",
        "Which signals are stable and which are alpha",
        "The one resource attribute you must set",
        "What semantic conventions are for",
        "What traceparent carries",
        "Baggage and what not to put in it",
        "Span status and recording an exception",
        "What zero-code instrumentation can't add",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "The OpenTelemetry Collector",
    "lessons": [
        N("obs.08", "The OpenTelemetry Collector: receivers, processors, exporters and pipelines", 7,
          "Read and write a Collector configuration with receivers, processors, exporters, connectors and pipelines.",
          ["why a Collector: one place to receive, process and send telemetry; apps send OTLP to it and you change backends without touching apps",
           "components: receivers (otlp, prometheus, filelog, hostmetrics), processors, exporters (otlp_grpc, otlp_http, prometheus, prometheusremotewrite, debug; otlp and otlphttp are the deprecated older names), connectors (spanmetrics, count) and extensions (health_check, pprof, zpages)",
           "the service section: pipelines per signal (traces, metrics, logs) listing receivers, processors and exporters in order; a component does nothing until a pipeline uses it",
           "distributions: core (otelcol) and contrib (otelcol-contrib), Kubernetes and OTLP-only distributions, and building your own with the OpenTelemetry Collector Builder (ocb)",
           "checking a config: `otelcol-contrib validate --config`, the debug exporter with verbosity detailed, and the Collector's own metrics on port 8888",
           "versions: the Collector releases about every two weeks; pin an image and read the changelog before upgrading"],
          "a Collector box with an OTLP receiver feeding three pipelines, each with processors and different exporters, then the YAML that draws it.",
          analogy="The Collector is a sorting office: parcels come in at the receiving dock, get weighed and relabeled, and leave by the right van."),
        N("obs.09", "Collector processors in practice: memory_limiter, filter, transform with OTTL, and batching", 7,
          "Choose and order processors to protect the Collector, cut noise and fix data with OTTL.",
          ["the recommended order: memory_limiter first, then processors that drop or change data, sampling last among processors, and batching in each exporter's sending queue after the processors; why memory_limiter protects the process",
           "batching in the exporter: fewer, bigger exports with sending_queue batch settings, plus the exporter helper's retry and timeout settings; the batch processor is deprecated (queue_batch for special cases)",
           "resource and attributes processors: add, update or delete attributes (for example set deployment.environment.name, delete a header with a token)",
           "filter: drop telemetry with OTTL conditions, such as health-check spans or debug logs",
           "transform with the OpenTelemetry Transformation Language (OTTL): statements such as set(), delete_key(), replace_pattern() on span, metric, log and resource contexts; redacting personal data before it leaves",
           "k8sattributes and resourcedetection processors to add where the data came from"],
          "a pipeline with memory_limiter, filter and transform and an exporter that batches in its sending queue, and a span passing through: a health-check span dropped, an email attribute redacted.",
          analogy="Processors are the security check and packing table: first make sure the hall isn't overfull, then remove what shouldn't travel, then pack boxes tightly."),
        N("obs.10", "Collector deployment and sampling: agent and gateway, head and tail sampling", 7,
          "Pick agent, gateway or both for a Collector deployment, and choose head or tail sampling for traces.",
          ["agent pattern: a Collector next to each app or on each node (sidecar or DaemonSet) for local enrichment and host data",
           "gateway pattern: a central, horizontally scaled Collector pool for processing, sampling and credentials to backends; the common combination of both",
           "head sampling: decided when the trace starts (TraceIdRatioBased, ParentBased) in the SDK or with the probabilistic sampler; cheap, but can drop the interesting traces",
           "tail sampling: decided after the trace is complete with the tail_sampling processor (policies for errors, latency, attributes, rates); needs all spans of a trace on one Collector, so a load-balancing exporter by trace id in front",
           "what sampling changes: span-derived metrics must be computed before sampling (spanmetrics connector) or they undercount",
           "running it well: scaling, health checks, the Collector's own telemetry, and managing fleets with OpAMP"],
          "two diagrams side by side: node agents feeding a gateway pool, then a trace waterfall where tail sampling keeps the one with an error and drops the rest.",
          analogy="Head sampling is deciding at the door which guests to film; tail sampling is filming everyone and keeping only the clips where something happened."),
        N("obs.11", "OpenTelemetry and Prometheus together: OTLP ingestion, metric names and resource attributes", 7,
          "Send OpenTelemetry metrics to Prometheus and understand how names, units and resource attributes are translated.",
          ["three ways in: Prometheus scrapes the Collector's prometheus exporter; the Collector pushes with prometheusremotewrite; or Prometheus 3 receives OTLP itself (`--web.enable-otlp-receiver`, endpoint /api/v1/otlp/v1/metrics)",
           "the other direction: the Collector's prometheus receiver scrapes existing /metrics endpoints so Prometheus-instrumented apps join an OpenTelemetry pipeline",
           "names: dots become underscores and unit and _total suffixes are added unless you keep UTF-8 names (Prometheus 3 supports UTF-8 metric and label names; `otlp.translation_strategy` options)",
           "resource attributes: service.name and service.instance.id become job and instance; the rest goes to the target_info metric; `otlp.promote_resource_attributes` copies chosen ones onto every series",
           "temporality: Prometheus wants cumulative; delta metrics need conversion (the deltatocumulative processor)",
           "exponential histograms map to Prometheus native histograms"],
          "an OpenTelemetry counter `shop.orders` with service.name flowing through OTLP into Prometheus, arriving as `shop_orders_total{job=\"shop\"}` next to target_info.",
          analogy="Like moving between countries with different plugs: the adapter (translation) keeps the appliance working, but you need to know which pins map to which."),
    ],
    "labs": [
        LAB("Lab: Build a Collector pipeline with processors and two exporters", 3, 35,
            ["Write otel/collector.yaml with an OTLP receiver, memory_limiter, filter and transform processors, a debug exporter that batches in its sending queue, and a prometheus exporter.",
             "Validate the new configuration and restart the Collector.",
             "Add a Prometheus scrape job for the Collector's prometheus exporter and its own metrics.",
             "Drop the health-check route with the filter processor and set deployment.environment.name with transform.",
             "Query the OpenTelemetry metrics in Prometheus and read the Collector's own metrics on port 8888."],
            "Traces print in the debug exporter without health-check spans, carry deployment.environment.name, and the app's OpenTelemetry metrics are queryable in Prometheus.",
            KEEP),
        LAB("Lab: OTLP straight into Prometheus, and tail sampling for traces", 4, 35,
            ["Turn on Prometheus's OTLP receiver and switch the Collector's metrics pipeline to the otlp_http exporter.",
             "Promote deployment.environment.name to a label (service.name already becomes job), and compare series with target_info.",
             "Add a tail_sampling processor that keeps traces with errors or over 500 ms and 10% of the rest.",
             "Generate traffic and count the traces the debug exporter prints before and after sampling."],
            "Metrics arrive in Prometheus over OTLP with promoted labels, and the debug exporter shows only error, slow or sampled traces.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Receivers, processors, exporters and connectors",
        "Why a component unused in a pipeline does nothing",
        "Core vs contrib distributions",
        "The recommended processor order",
        "What OTTL is used for",
        "Agent vs gateway",
        "Head vs tail sampling",
        "Why tail sampling needs all spans on one Collector",
        "How Prometheus 3 receives OTLP",
        "What target_info holds",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Traces with Grafana Tempo and Jaeger",
    "lessons": [
        N("obs.12", "Trace backends: Grafana Tempo and Jaeger", 6,
          "Compare Grafana Tempo and Jaeger and explain how a trace backend stores and finds traces.",
          ["what a trace backend does: receive spans, assemble traces, store them cheaply, find them by id or by search",
           "Grafana Tempo: object storage only (S3, GCS, Azure Blob, or local disk for labs), Parquet blocks, TraceQL; Tempo 3 splits writes and reads with a Kafka-compatible queue in microservices mode, while monolithic mode stays simple for small setups",
           "the metrics-generator: span metrics and service graphs written to Prometheus; TraceQL metrics now work without it",
           "Jaeger v2: a CNCF graduated project rebuilt on the OpenTelemetry Collector, with storage backends such as Elasticsearch, OpenSearch, Cassandra and ClickHouse, its own UI, OTLP in; Jaeger v1 is retired",
           "how much to keep: retention, sampling, and cost per GB",
           "choosing: Tempo with Grafana and object storage; Jaeger for its UI or an existing search cluster; both speak OTLP"],
          "spans arriving over OTLP at Tempo, written as blocks to object storage, then Grafana Explore searching them; a second lane shows Jaeger with its UI.",
          analogy="Tempo is a warehouse that keeps every parcel in cheap shelving and finds it by tracking number; the search index is the catalogue."),
        N("obs.13", "TraceQL: searching traces and TraceQL metrics", 7,
          "Write TraceQL queries to find traces by service, attribute, duration and status, and turn spans into metrics.",
          ["TraceQL selects spans: `{ resource.service.name = \"shop\" }`, intrinsics such as duration, status, name, kind, and attribute scopes `span.`, `resource.`",
           "comparisons and regex, combining conditions with && and ||, and structural operators (`>>` descendant, `>` child, `~` sibling) to relate spans in one trace",
           "aggregates over a trace's spans: count(), avg(duration) and `select()` to show attributes",
           "TraceQL metrics: `{ } | rate()`, `| quantile_over_time(duration, .95) by (resource.service.name)`, building RED charts from traces",
           "finding a trace in Grafana: Explore with the Search builder or TraceQL, the trace view, span details, and links to logs and metrics",
           "good habits: start narrow by service and time range; attributes should follow semantic conventions so queries work everywhere"],
          "the Grafana Explore TraceQL editor with `{ resource.service.name = \"shop\" && status = error }` returning traces, then a waterfall of one.",
          analogy="TraceQL is a search engine for journeys: ask for every trip that went through this depot and took longer than an hour."),
    ],
    "labs": [
        LAB("Lab: Send traces to Grafana Tempo and query them with TraceQL", 2, 35,
            ["Add grafana/tempo 3.1.2 in monolithic mode with local storage and an OTLP receiver.",
             "Add a traces pipeline in the Collector that exports to Tempo, and provision a Tempo data source in Grafana.",
             "Find the shop's traces in Grafana Explore and open a waterfall across shop and inventory.",
             "Write TraceQL for error traces, for spans over 500 ms and for the reserve_stock child of a checkout.",
             "Draw a TraceQL metrics query of p95 duration by service."],
            "Grafana shows shop traces from Tempo, and your TraceQL queries return error and slow traces and a p95 chart.",
            KEEP, ui="50%"),
    ],
    "quiz": {"focus": [
        "What a trace backend stores",
        "Where Tempo keeps its data",
        "Tempo's metrics-generator",
        "What changed in Jaeger v2",
        "A TraceQL selector for a service",
        "Intrinsics vs attributes in TraceQL",
        "The structural operator for a descendant span",
        "What TraceQL metrics return",
        "Finding a trace by id",
        "Why semantic conventions make queries portable",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Logs with Grafana Loki",
    "lessons": [
        N("obs.14", "Grafana Loki: streams, labels, chunks and structured metadata", 6,
          "Explain how Loki stores logs and choose labels and structured metadata that keep it fast and cheap.",
          ["Loki indexes labels, not log text: a stream is one unique label set; log lines are compressed into chunks in object storage",
           "good labels: few, low cardinality, known up front (service_name, namespace, environment, level); bad labels: user id, trace id, request path",
           "structured metadata: per-line key-values that are stored but not indexed (trace_id, pod name), and how OTLP logs map resource attributes to labels and the rest to structured metadata",
           "the write and read paths at a high level: distributor, ingester, object storage, querier; monolithic mode for small setups",
           "limits you will meet: out-of-order and too-many-streams errors, retention settings, and the schema config (tsdb index, v13 schema)",
           "Loki vs a full-text search engine: cheaper to run, faster to write, but searches scan chunks; filter by labels first"],
          "log lines from three services grouped into streams by labels, packed into chunks in object storage, with a small index of labels on top.",
          analogy="Loki is a library that only catalogues each shelf's label; to find a sentence you go to the right shelf and read through the books there."),
        N("obs.15", "LogQL: filters, parsers and metric queries over logs", 7,
          "Write LogQL to find log lines, parse fields and turn logs into metrics for dashboards and alerts.",
          ["a log query starts with a stream selector `{service_name=\"shop\"}` and adds a pipeline",
           "line filters `|=`, `!=`, `|~`, `!~` (fastest, run first), then parsers `| json`, `| logfmt`, `| pattern`, `| regexp`",
           "label filters after parsing (`| status >= 500`, `| duration_ms > 500`) and `line_format` and `label_format`",
           "metric queries: `count_over_time`, `rate`, `bytes_over_time`, `sum by (route)`, and `unwrap` for numbers in logs with `quantile_over_time`",
           "LogQL alert and recording rules evaluated by Loki's ruler",
           "Grafana Explore and Logs Drilldown (browse logs without writing queries)"],
          "a LogQL query built step by step: selector, line filter for error, json parser, a status filter, then a sum by route rate chart.",
          analogy="A LogQL query is a funnel: pick the shelf, skim for a word, then read the matching pages closely."),
        N("obs.16", "Shipping logs: Grafana Alloy, the OpenTelemetry Collector and the end of Promtail", 6,
          "Send container and application logs to Loki with Grafana Alloy or the OpenTelemetry Collector, and migrate from Promtail.",
          ["Promtail reached end of life on 2 March 2026 and Grafana Agent before it: Grafana Alloy is the replacement, and `alloy convert --source-format=promtail` translates old configs",
           "Alloy: an OpenTelemetry Collector distribution with Prometheus pipelines, configured in its own syntax of components wired together (`loki.source.docker`, `discovery.docker`, `loki.process`, `loki.write`), with a debugging UI on port 12345",
           "the OpenTelemetry route: apps send OTLP logs (or the filelog receiver reads files) to a Collector, which exports to Loki's native OTLP endpoint",
           "setting labels at the agent: from container names or Kubernetes metadata, and dropping or rewriting noisy lines before they are stored",
           "Docker and Kubernetes specifics: reading the Docker socket or /var/log/pods, and running the agent as a DaemonSet",
           "choosing: Alloy when you live in Grafana's stack, the Collector when you standardize on OpenTelemetry; both can do both"],
          "containers writing to stdout, Alloy discovering them through the Docker socket and pushing to Loki, then the same logs arriving by OTLP through a Collector.",
          analogy="Alloy and the Collector are two brands of delivery van; Promtail was an old van that is now off the road."),
    ],
    "labs": [
        LAB("Lab: Ship the shop's logs to Loki with Grafana Alloy and query them with LogQL", 3, 40,
            ["Add grafana/loki 3.7.11 (monolithic, local storage) and grafana/alloy v1.23.0 to compose.yaml.",
             "Write alloy/config.alloy with discovery.docker, discovery.relabel for a service_name label, loki.source.docker and loki.write.",
             "Provision a Loki data source in Grafana and open the Alloy UI on port 12345 to see the components.",
             "Query the shop's logs with LogQL: errors only, json parsing, status >= 500, and slow requests.",
             "Draw a metric query of error lines per minute by service."],
            "Grafana shows the shop's and inventory's logs from Loki with a service_name label, and your LogQL error-rate query returns a chart.",
            KEEP, ui="50%"),
    ],
    "quiz": {"focus": [
        "What Loki indexes",
        "What makes a stream",
        "A bad Loki label and why",
        "What structured metadata is for",
        "Line filter vs label filter",
        "The json parser",
        "Turning logs into a rate",
        "What replaced Promtail",
        "How Alloy finds Docker containers",
        "Sending OTLP logs to Loki",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Correlating signals and continuous profiling",
    "lessons": [
        N("obs.17", "Correlating signals: exemplars, trace IDs in logs and trace-to-logs links", 7,
          "Connect metrics, logs and traces so you can jump from a spike to an example trace and from a trace to its logs.",
          ["the goal: start at a metric spike, jump to an example trace, then to that request's logs, without copying ids",
           "exemplars: a trace id attached to a histogram or counter sample; enabled with exemplar storage in Prometheus and OpenMetrics on the scrape (or OTLP); shown as dots on Grafana panels linking to Tempo",
           "trace ids in logs: OpenTelemetry's logging bridge adds trace_id and span_id; in Loki they belong in structured metadata, not labels; derived fields turn them into links",
           "Grafana data source links: Tempo trace to logs and trace to metrics, Loki derived fields, Prometheus exemplar destinations; service graphs from span metrics",
           "consistent resource attributes (service.name, deployment.environment.name) across signals so the links find the right data",
           "the investigation loop this enables, and what to check when links come up empty (time range, label names, sampling)"],
          "a latency panel with exemplar dots, one clicked to open a trace in Tempo, then 'Logs for this span' opening the matching Loki lines.",
          analogy="Exemplars and trace ids are the cross-references in a well-made encyclopedia: every entry tells you where to read more."),
        N("obs.18", "Continuous profiling: Grafana Pyroscope and OpenTelemetry profiles", 6,
          "Explain continuous profiling, read a flame graph, and know where OpenTelemetry profiles stand today.",
          ["profiles show where code spends CPU, memory or time, down to the function; continuous profiling samples all the time at low overhead",
           "reading a flame graph: width is time spent, stacks grow upward, look for wide plateaus",
           "Grafana Pyroscope: SDKs for push, Alloy pull (pprof endpoints) and eBPF profiling; querying and comparing time ranges (diff view)",
           "span profiles: linking a slow span to the profile of the code that ran during it",
           "OpenTelemetry profiles: the fourth signal, in public alpha since March 2026 with Collector support and an eBPF profiler; not yet for critical production use",
           "when profiling pays off: CPU or memory cost, a slow endpoint whose traces show only 'time in my service'"],
          "a flame graph of the shop service with one wide function highlighted, then the same view as a diff against yesterday.",
          analogy="A trace tells you which room in the house is cold; a profile shows which window is open."),
    ],
    "labs": [
        LAB("Lab: From a latency spike to the trace and its logs in Grafana", 1, 40,
            ["Turn on exemplar storage in Prometheus so the OTLP request-duration histogram keeps its exemplars.",
             "Send OpenTelemetry logs with trace context from the app through the Collector to Loki's OTLP endpoint, and point Alloy at the other containers.",
             "Configure the Prometheus data source's exemplar link to Tempo, Tempo's trace-to-logs link to Loki, and a Loki derived field for trace_id.",
             "Raise SLOW_RATE, find a spike on a p95 chart in Explore, click an exemplar, open the trace and jump to its logs.",
             "Write down the three links and what each needs (matching attribute names, time range)."],
            "From one exemplar on a latency panel you reach the trace in Tempo and the matching log lines in Loki with clicks only.",
            KEEP, ui="60%"),
        LAB("Lab: Profile the shop continuously with Grafana Pyroscope", 2, 25,
            ["Add grafana/pyroscope 2.5.1 and provision it as a Grafana data source.",
             "Add the Pyroscope Python SDK to the shop and tag profiles with the service name.",
             "Add a CPU-heavy branch to /checkout behind a flag, rebuild and generate load.",
             "Open the flame graph in Grafana, find the hot function, and compare with a time range before the change."],
            "The flame graph shows the CPU-heavy function as a wide bar, and the comparison shows it is new.",
            KEEP, ui="50%"),
    ],
    "quiz": {"focus": [
        "What an exemplar is",
        "What Prometheus needs to store exemplars",
        "Where trace ids belong in Loki",
        "What a derived field does",
        "Trace to logs in Grafana",
        "Why matching resource attributes matter",
        "What a profile shows",
        "Reading width in a flame graph",
        "The status of OpenTelemetry profiles",
        "When to reach for a profile instead of a trace",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Observability on Kubernetes",
    "lessons": [
        R("cloudnative.10", "Telemetry on Kubernetes: Prometheus, OpenTelemetry, Fluent Bit and where signals go"),
        R("obs-prometheus.37", "Prometheus on Kubernetes: the Operator, ServiceMonitor and kube-state-metrics"),
        N("obs.19", "kube-prometheus-stack: monitoring a Kubernetes cluster with Helm", 7,
          "Install and tune kube-prometheus-stack, and add your own ServiceMonitors, rules and dashboards.",
          ["what the chart installs: the Prometheus Operator, Prometheus, Alertmanager, Grafana, node exporter, kube-state-metrics, default recording and alerting rules and dashboards",
           "installing with Helm from the prometheus-community repository, a values file, and upgrading (CRDs are upgraded separately)",
           "selecting your monitors: serviceMonitorSelectorNilUsesHelmValues and the release label, ServiceMonitor and PodMonitor in any namespace",
           "adding PrometheusRule objects and dashboards as ConfigMaps with the grafana_dashboard label",
           "tuning: retention and storage, resources, disabling rules for components a managed cluster hides (etcd, scheduler, controller manager)",
           "alternatives: the Grafana k8s-monitoring chart (Alloy-based), and managed Prometheus on each cloud"],
          "helm install creating the Operator and its custom resources, then a ServiceMonitor selecting a Service by label and its target appearing in Prometheus.",
          analogy="The chart is a fully furnished flat: move in today, then rearrange the furniture you don't like."),
        N("obs.20", "The OpenTelemetry Operator: Collectors and auto-instrumentation on Kubernetes", 7,
          "Run Collectors and inject zero-code instrumentation on Kubernetes with the OpenTelemetry Operator.",
          ["the Operator manages two custom resources: OpenTelemetryCollector (modes deployment, daemonset, statefulset, sidecar) and Instrumentation",
           "installing it: the Helm chart or manifest, and cert-manager for its webhook",
           "an Instrumentation resource sets the exporter endpoint, propagators, sampler and per-language images",
           "annotations on a pod template inject agents: `instrumentation.opentelemetry.io/inject-python: \"true\"` (also java, nodejs, dotnet, go with eBPF), and pods must restart to pick it up",
           "the target allocator: shares Prometheus scrape targets among Collector replicas and reads ServiceMonitors",
           "the k8sattributes processor adds pod, namespace and deployment names; the OpenTelemetry Helm charts and the opentelemetry-kube-stack chart as alternatives"],
          "an Instrumentation object and an annotated Deployment, the Operator's webhook adding an init container, and traces leaving the pod for a Collector.",
          analogy="The Operator is a building manager who fits a smoke detector in every new flat as soon as it is let."),
    ],
    "labs": [
        LAB("Lab: Monitor a kind cluster with kube-prometheus-stack", 3, 45,
            ["Create a kind cluster and install kube-prometheus-stack with Helm and a small values file.",
             "Open Prometheus and Grafana with kubectl port-forward and browse the built-in Kubernetes dashboards.",
             "Deploy the shop app to the cluster with a Service and a ServiceMonitor with the release label.",
             "Check the shop target in Prometheus and add a PrometheusRule for its error ratio.",
             "Read the rule on the Rule health page and query it."],
            "The shop target is UP in the cluster's Prometheus through your ServiceMonitor, and your PrometheusRule is loaded.",
            "Keep the cluster for the Operator lab. Otherwise stop the port forwards, delete the cluster with `kind delete cluster --name obs` and start the Compose stack again.",
            where=WHERE_K8S, ui="30%"),
        LAB("Lab: Auto-instrument the shop on Kubernetes with the OpenTelemetry Operator", 4, 45,
            ["Install cert-manager and the OpenTelemetry Operator in the kind cluster.",
             "Create an OpenTelemetryCollector in deployment mode with the debug exporter.",
             "Create an Instrumentation resource pointing Python at the Collector.",
             "Annotate the shop Deployment with inject-python, restart it and check the init container.",
             "Generate traffic and read the spans in the Collector's logs."],
            "The shop pods have the injected init container and the Collector's logs show their spans with Kubernetes resource attributes.",
            "Stop the port forwards, delete the cluster with `kind delete cluster --name obs`, start the Compose stack again, and stop the Codespace when you finish.",
            where=WHERE_K8S, ui="30%"),
    ],
    "quiz": {"focus": [
        "What kube-state-metrics provides",
        "ServiceMonitor vs PodMonitor",
        "Why the release label matters",
        "Adding rules with PrometheusRule",
        "Adding a dashboard with a ConfigMap",
        "Why some control-plane rules fail on managed clusters",
        "The two OpenTelemetry Operator resources",
        "The inject-python annotation",
        "Why pods must restart after annotating",
        "What the target allocator does",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Observability at scale: storage, cost and cardinality",
    "lessons": [
        R("obs-prometheus.11", "Prometheus limitations: long-term storage, HA, federation and remote write"),
        N("obs.21", "Long-term metrics: remote write, Thanos and Grafana Mimir", 7,
          "Keep metrics for months and query many Prometheus servers as one, with remote write, Thanos or Grafana Mimir.",
          ["why: one Prometheus keeps local data for weeks, is one server, and doesn't see other clusters",
           "remote write: Prometheus streams samples to a remote store (queue settings, WAL-based retries); Remote-Write 2.0 adds metadata, exemplars and native histograms more efficiently; agent mode for scrape-and-forward only",
           "Thanos: sidecars upload blocks to object storage, Store gateway, Querier for a global view and deduplication of HA pairs, Compactor for downsampling; or Thanos Receive for remote write",
           "Grafana Mimir: a horizontally scalable, multi-tenant remote write target on object storage, with PromQL compatibility, query sharding and the same ideas as Loki and Tempo",
           "high availability: two identical Prometheus servers and deduplication by a replica label",
           "managed choices: Amazon Managed Service for Prometheus, Google Cloud Managed Service for Prometheus, Azure Monitor managed Prometheus, Grafana Cloud"],
          "three Prometheus servers remote-writing to Mimir on object storage, and Grafana querying one endpoint; a second lane with Thanos sidecars and a Querier.",
          analogy="Local Prometheus is a notebook on your desk; Mimir and Thanos are the archive in the basement where every notebook is filed and indexed."),
        N("obs.22", "Cost and cardinality: keeping telemetry useful and affordable", 6,
          "Find what drives telemetry cost and cut it without losing the signals you need.",
          ["what you pay for: active series for metrics, GB ingested and retained for logs and traces, and query load",
           "finding expensive metrics: Prometheus TSDB status, `topk(10, count by (__name__)({__name__=~\".+\"}))`, and per-label counts",
           "cutting metrics: drop metrics or labels with metric_relabel_configs or the Collector, aggregate with recording rules, shorter retention for raw data",
           "cutting logs and traces: drop debug lines at the agent, sample traces (head or tail), shorter retention, keep errors",
           "adaptive approaches: tools that find unused series and logs (for example Grafana Cloud's Adaptive Metrics and Logs) and usage reports",
           "habits: a label budget, review new metrics like code, and alert on series growth"],
          "a bar chart of active series by metric with one huge bar for a metric carrying a path label, then the same chart after dropping it.",
          analogy="Telemetry is like a phone plan: the useful calls are cheap, the bill comes from the apps you forgot were running in the background."),
    ],
    "labs": [
        LAB("Lab: Find and drop expensive series, then remote write to Grafana Mimir", 3, 40,
            ["Add a high-cardinality label to the shop on purpose and watch the series count grow on TSDB status.",
             "Find the worst metrics with a count by __name__ query.",
             "Drop the metric with metric_relabel_configs, check the dropped samples, then remove the label in the app.",
             "Add grafana/mimir in monolithic mode and a remote_write block to Prometheus.",
             "Add Mimir as a Prometheus-type data source in Grafana and query the shop's metrics from it."],
            "The high-cardinality metric is gone from new samples, and the shop's metrics are queryable from Mimir through Grafana.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Why one Prometheus is not enough for long-term storage",
        "What remote write sends",
        "Agent mode",
        "Thanos sidecar and Querier",
        "What Mimir adds",
        "Deduplicating an HA pair",
        "What drives metrics cost",
        "Finding the metrics with the most series",
        "Dropping a label at scrape time",
        "Cutting trace and log volume",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "SLOs, burn-rate alerts and investigations",
    "lessons": [
        R("core-obs.06", "SLIs, SLOs and error budgets"),
        R("obs-prometheus.35", "Measuring SLOs with PromQL: availability and latency SLIs"),
        R("obs-prometheus.36", "Burn-rate alerts: alerting on SLOs"),
        N("obs.23", "Debugging with observability: from an alert to the root cause", 7,
          "Work through an incident from the alert to the cause using metrics, traces, logs and profiles in a repeatable order.",
          ["start from the alert: what the SLO burn says (how bad, how fast), and the dashboard linked in the alert annotations",
           "narrow with metrics: which service, route, version or instance; RED by dimension; compare with a deploy marker or the previous day",
           "pick an example: exemplars or a TraceQL query for slow or failed requests, then read the waterfall for where time or errors start",
           "explain with logs and profiles: the span's logs for the error message, a profile for CPU-bound slowness",
           "confirm and fix: a hypothesis checked against data, a rollback or change, and watching the SLI recover",
           "afterwards: what telemetry was missing, a new alert or dashboard panel; blameless write-ups belong to incident practice"],
          "an incident timeline: a burn-rate alert, a RED panel split by service, an exemplar to a trace, the failing span's log line, and the SLI recovering after a rollback.",
          analogy="Like a doctor: the symptom first, then tests that narrow it down, then the scan that shows the cause."),
    ],
    "labs": [
        LAB("Lab: SLOs and multi-window burn-rate alerts for the shop", 3, 35,
            ["Make the shop healthy first, then write recording rules for the checkout error ratio over 5m, 30m, 1h and 6h windows.",
             "Write a fast-burn (14.4x over 1h and 5m) and a slow-burn (6x over 6h and 30m) alert for a 99% SLO.",
             "Check with promtool and unit-test both alerts with promtool test rules.",
             "Cause a full checkout outage and watch the fast-burn alert fire, then fix it and watch it resolve.",
             "Add an SLO panel with the remaining error budget to the Grafana dashboard."],
            "The burn-rate rules load, promtool test rules passes, and the fast-burn alert fires when the error ratio rises.",
            KEEP),
        LAB("Lab: Investigate a planted fault from alert to root cause", 4, 30,
            ["Start the planted fault: the inventory service gets slow for one item only.",
             "Follow the alert to the dashboard and narrow it to the service and route with metrics.",
             "Find example traces with TraceQL and read where the time goes.",
             "Open the logs for the slow span and find the item attribute that explains it.",
             "Write a three-line incident summary: symptom, cause, evidence."],
            "Your summary names the inventory service, the slow item and the trace and log evidence.",
            KEEP, ui="60%"),
    ],
    "quiz": {"focus": [
        "SLI vs SLO vs SLA",
        "What an error budget is",
        "An availability SLI in PromQL",
        "A latency SLI from histogram buckets",
        "What a burn rate of 14.4 means",
        "Why multi-window alerts use a short and a long window",
        "The first place to look when a burn-rate alert fires",
        "Using exemplars or TraceQL to pick an example request",
        "When a profile explains what a trace can't",
        "What to improve after an investigation",
    ]},
})

# ------------------------------------------------------------------------------------------------ 16
S.append({
    "title": "Capstone and next steps",
    "lessons": [
        L("Capstone: observe a two-service app end to end", 6,
          "Plan and build complete observability for a small application: instrumentation, pipelines, storage, dashboards, alerts and SLOs.",
          ["the brief: take the shop and inventory services from zero to fully observed, as you would for a real team",
           "the checklist: OpenTelemetry instrumentation with resource attributes, one Collector pipeline per signal, Prometheus, Loki and Tempo, Grafana provisioned from files",
           "dashboards: a RED overview per service, an SLO panel, links from panels to traces and logs",
           "alerts: burn-rate alerts on the SLO, a target-down alert, routed to one place without duplicates",
           "a short runbook in the alert annotations and a README with how to run it",
           "how to check yourself: break something on purpose and time how long it takes to find it"],
          "the finished architecture diagram, then the capstone checklist ticking off item by item.",
          analogy="A pilot's pre-flight checklist: every item is simple, missing one is what causes trouble."),
        L("Where to go next: certifications, careers and keeping current", 5,
          "Plan your next steps in observability: certifications, the roles that use these skills, and how to keep up with fast-moving tools.",
          ["certifications that fit: the CNCF Prometheus Certified Associate (PCA) and OpenTelemetry Certified Associate (OTCA); check the Linux Foundation pages for current details",
           "roles: SRE, platform engineer, DevOps engineer and observability engineer, and what interviewers ask (PromQL, alert design, tracing, cost)",
           "keeping current: release notes of Prometheus, Grafana, the Collector and Tempo; the OpenTelemetry blog and status pages; KubeCon and GrafanaCON talks",
           "practice ideas: instrument a side project, contribute to semantic conventions or an exporter, write a blog post about an investigation",
           "related skills to add: Kubernetes, SRE practice (incidents, error-budget policy), and cloud managed observability services",
           "taking your obs-lab repository with you as a portfolio piece"],
          "a path from this course to PCA and OTCA badges, then three job titles with the skills each asks for."),
    ],
    "labs": [
        LAB("Lab: Capstone: the fully observed shop", 1, 60,
            ["Write check.sh, a script that checks every signal, every data source and the provisioned dashboard.",
             "Remove everything with docker compose down -v, bring the stack back with one command, and run check.sh again.",
             "Write a runbook for the burn-rate alerts, link it from a runbook annotation, and update the rule test.",
             "Break something on purpose (stop inventory, bring back the planted fault or raise the error rate) and time how long it takes to find the cause.",
             "Write a README and push obs-lab to your own GitHub repository as a portfolio piece."],
            "After docker compose down -v, one docker compose up -d --build brings everything back and check.sh passes; the alerts carry a runbook; you found a planted fault from the telemetry.",
            "Run `docker compose down -v` when you have finished, and stop or delete the Codespace."),
    ],
    "quiz": {"focus": [
        "What belongs in an observability checklist for a new service",
        "One Collector pipeline per signal",
        "Why dashboards and alerts are provisioned from files",
        "Avoiding duplicate alerts",
        "What a runbook link in an alert gives on-call",
        "How to test that observability works",
        "What the PCA certification covers",
        "What the OTCA certification covers",
        "Sources for keeping current",
        "A portfolio idea for observability skills",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "Observability: Prometheus, Grafana and OpenTelemetry",
    "domain": "devops-tools",
    "kind": "zero-to-pro",
    "level": "intermediate",
    "description": (
        "Metrics, logs and traces with the open source stack: Prometheus and PromQL, Grafana dashboards and alerting, "
        "OpenTelemetry instrumentation and the Collector, Loki and Tempo, SLOs and burn-rate alerts, with free "
        "hands-on labs."
    ),
    "page": {
        "subtitle": "Prometheus, PromQL, Grafana, OpenTelemetry, the Collector, Loki, Tempo and SLOs, hands-on from zero to a fully observed app",
        "long_description": (
            "<p>Learn observability the way teams run it today, with the open source stack: Prometheus for metrics, "
            "Grafana for dashboards and alerting, OpenTelemetry to instrument applications and move telemetry, the "
            "OpenTelemetry Collector to process it, Grafana Loki for logs and Grafana Tempo for traces.</p>"
            "<p>You start with the signals and Prometheus, write PromQL, instrument code, alert with Alertmanager and "
            "build Grafana dashboards as code. Then you add OpenTelemetry with zero-code and manual instrumentation, "
            "build Collector pipelines with sampling, store traces in Tempo and logs in Loki, link a latency spike to "
            "its trace and logs, and profile code with Pyroscope. The last part covers Kubernetes with "
            "kube-prometheus-stack and the OpenTelemetry Operator, long-term storage, cost and cardinality, SLOs with "
            "burn-rate alerts and a real investigation.</p>"
            "<p>Every section has a 10-question quiz with explained answers and hands-on labs that run free with "
            "Docker Compose in a GitHub Codespace or on your own computer, building one stack around a small "
            "two-service shop app, and ending in a capstone you can keep as a portfolio piece.</p>"
        ),
        "highlights": [
            "Current versions: Prometheus 3, Grafana 13, OpenTelemetry Collector, Loki 3 and Tempo 3",
            "Metrics, logs, traces and profiles, and how to link them in Grafana",
            "OpenTelemetry from zero-code agents and eBPF to manual spans and Collector pipelines",
            "PromQL, LogQL and TraceQL with drills on a real app",
            "Free hands-on labs with Docker Compose, plus Kubernetes labs in kind",
            "SLOs, burn-rate alerts and a guided investigation from alert to root cause",
        ],
        "who_this_is_for": [
            "DevOps, SRE and platform engineers who run services in production",
            "Developers who want to instrument their services with OpenTelemetry",
            "Anyone moving from basic monitoring to full observability with open source tools",
        ],
        "prerequisites": [
            "Comfort with a Linux terminal and editing YAML files",
            "Basic idea of containers (Docker); the labs give every command",
            "A free GitHub account for a Codespace, or Docker on your own computer",
        ],
        "learning_outcomes": [
            "Explain metrics, logs, traces and profiles and pick the right signal for a question",
            "Run Prometheus, write PromQL and recording rules, and alert with Alertmanager",
            "Build Grafana dashboards and alerts, and keep them as code",
            "Instrument applications with OpenTelemetry, with and without code changes",
            "Build OpenTelemetry Collector pipelines with processors and tail sampling",
            "Store and query traces in Tempo with TraceQL and logs in Loki with LogQL",
            "Monitor Kubernetes with kube-prometheus-stack and the OpenTelemetry Operator",
            "Define SLOs, write burn-rate alerts and investigate an incident across signals",
        ],
        "seo_title": "Observability Course: Prometheus, Grafana and OpenTelemetry",
        "seo_description": "Learn observability with Prometheus, PromQL, Grafana, OpenTelemetry, the Collector, Loki and Tempo, SLOs and burn-rate alerts, with free hands-on labs.",
        "tools": ["Prometheus", "Grafana", "OpenTelemetry", "Grafana Loki", "Grafana Tempo", "Alertmanager",
                  "Grafana Alloy", "Docker Compose", "Kubernetes"],
    },
    "sections": S,
    "notes": [
        "Not an exam course. Teach the current releases (25 Dec 2026): Prometheus 3.17, Alertmanager 0.35, Grafana 13.4, OpenTelemetry Collector 0.167 (contrib image otel/opentelemetry-collector-contrib:0.167.0), OpenTelemetry Python SDK 1.46 (instrumentation 0.67b2), OBI 1.0, Operator 0.165, Loki 3.7, Alloy 1.23, Tempo 3.1, Pyroscope 2.5, Jaeger 2.23, kube-prometheus-stack 96, kind 0.33. Never invent flags, functions, components or defaults: use only what the official documentation states. Profiles are alpha; Promtail is end of life; Jaeger v1 is retired.",
        "Labs run free with Docker Compose in a GitHub Codespace (blank template) or on the learner's computer, in one folder obs-lab/ built up lab by lab: compose.yaml, app/ (Python 3.13 Flask shop and inventory services from one app.py, prometheus-client 0.27.0, later OpenTelemetry), prometheus/, alertmanager/, grafana/provisioning/, otel/, tempo/, loki/, alloy/. Every lab gives the full content of each file it changes and was run in a sandbox on the pinned images. The two Kubernetes labs use kind.",
        "New shared lessons obs.01-.23 are written course-neutral (no course name, no 'in this course'). Reused as written: core-obs.01-.07, 22 obs-prometheus lessons, obs-grafana.01-.02 and cloudnative.10.",
    ],
    "source": "planned in a Claude session from the current official documentation; content written in Claude sessions (owner, 22 Dec)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
