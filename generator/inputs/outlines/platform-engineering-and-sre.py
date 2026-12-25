"""The planned outline of Platform Engineering and SRE (wm-lms BLUEPRINT, CB50-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml
and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/platform-engineering-and-sre.py

The pe-sre.* lessons are shared library lessons (registry: generator/inputs/pe-sre-shared.md) and are written
course-neutral. SLO measurement, alerting, GitOps and cost sections reuse the written core-obs.*, obs-prometheus.*,
gitops-argo.*, core-cicd.*, core-iac.*, cloudnative.* and two LLMOps lessons.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "platform-engineering-and-sre"

WHERE = ("a GitHub Codespace (4-core recommended) on your own copy of the lab repository `platform-lab`, with Docker, "
         "kind, kubectl, Helm and k6; Backstage labs also use Node.js and Yarn")


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, analogy=""):
    """A new shared library lesson (pe-sre.*), written course-neutral so other courses can reuse it."""
    return L(title, minutes, after, covers, show, kind="new", ref=ref, analogy=analogy)


def R(ref, title):
    """A library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video (whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson (LLMOps), listed by its key: one lesson, many courses (P10-12)
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="10%", env="codespaces"):
    if isinstance(done_when, list):
        done_when = " ".join(done_when)
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = "Stop the Codespace when you take a break; `scripts/reset.sh` deletes the kind cluster and everything the labs made."

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: SRE and platform engineering",
    "lessons": [
        L("Start here: reliability, platforms and how this path works", 5,
          "Explain what SRE and platform engineering each solve, describe the path through the topics and set up how you will study with the labs.",
          ["two problems every growing engineering organisation hits: services that break in ways users notice, and developers drowning in tickets, YAML and tools before they can ship",
           "SRE answers the first with measurable reliability targets, error budgets, sustainable on-call and learning from incidents; platform engineering answers the second with a self-service internal developer platform built as a product",
           "they meet in the middle: the platform makes the reliable way the easy way (golden paths with SLOs, alerts and runbooks built in)",
           "the path: principles, SLIs and SLOs, measuring and alerting, toil and resilient design, incident response, learning from incidents, platform as a product, Backstage, self-service infrastructure and guardrails, measuring developer experience and cost, AI in reliability and platforms, a capstone",
           "the labs: one GitHub Codespace repository `platform-lab` with a kind Kubernetes cluster, a demo service (podinfo), Prometheus, Sloth, k6, Chaos Mesh, Kyverno, Argo CD and Backstage; no cloud account or card needed",
           "how to study: watch, read the notes, do the lab, take the quiz; write your SLOs and postmortems for real services you know"],
          "two tracks on screen (a pager going off at night, and a developer buried in tickets), joined by a road labelled golden path; then the course path as stops on a map.",
          analogy="SRE is the hospital's emergency and quality team; platform engineering is the team that designs the hospital so the right thing is the easy thing for every doctor."),
        N("pe-sre.01", "What SRE is: reliability as a feature, embracing risk and capping toil", 6,
          "Explain where site reliability engineering came from, its core principles and how an SRE team works with product teams.",
          ["Google's definition: what happens when you ask a software engineer to design an operations function; the SRE books (2016 'Site Reliability Engineering', 2018 'The Site Reliability Workbook') are free online",
           "reliability is the most important feature, but 100% is the wrong target: users can't tell 99.99% from 100% behind their own Wi-Fi and phone, and every extra nine costs speed and money",
           "embracing risk: agree an acceptable level of unreliability (the SLO) and spend the rest on shipping; error budgets turn the dev-vs-ops argument into a number",
           "toil: manual, repetitive, automatable, tactical work with no lasting value that grows with the service; Google caps operational work at 50% of an SRE's time so the rest goes to engineering",
           "core practices: SLOs, monitoring and alerting on symptoms, sustainable on-call, blameless postmortems, release engineering, capacity planning, simplicity",
           "team shapes: embedded SREs, a central SRE team, a consulting model, or 'you build it, you run it' teams using SRE practices; SRE can hand back the pager when a service exceeds its error budget or toil limits",
           "SRE and DevOps: DevOps is the culture and goals; SRE is one concrete way to implement them ('class SRE implements DevOps')"],
          "a dial from 'ship fast' to 'never break' with an SLO marker that both sides agree on; a pie of an SRE's week with toil capped at half.",
          analogy="A good referee doesn't stop the game for every bump: the rules say how much contact is acceptable, so everyone can play hard within them."),
        N("pe-sre.02", "What platform engineering is: internal developer platforms, cognitive load and self-service", 6,
          "Explain what platform engineering is, why organisations build internal developer platforms and what a platform team does and doesn't do.",
          ["the problem: 'you build it, you run it' plus cloud native tooling gave every team Kubernetes, CI, IaC, secrets, observability and security scanning to master; cognitive load slows delivery and causes mistakes",
           "platform engineering: a dedicated team builds and runs an internal developer platform (IDP) that bundles those capabilities into self-service products developers consume",
           "what a platform is (CNCF definition): an integrated collection of capabilities, documented and presented for consumption by its users, through interfaces such as a portal, a CLI, APIs, templates and Git",
           "what it isn't: a ticket queue renamed, a portal alone, or a mandate everyone is forced onto; the best platforms are optional and win on value",
           "outcomes it targets: faster onboarding and time to first deployment, consistent security and compliance by default, fewer incidents from misconfiguration, less duplicated work across teams",
           "why now: the 2025 DORA report found about nine in ten organisations use at least one internal platform, and that platform quality strongly shapes how much value teams get from AI coding tools",
           "how it relates to DevOps and SRE: the platform team uses DevOps practices to build it and SRE practices to run it reliably; the platform's users are developers"],
          "a developer surrounded by twenty tool logos and tickets, then the same developer at one portal with buttons 'new service', 'new database', 'deploy', backed by those same tools behind a wall.",
          analogy="A platform is a well-run hotel kitchen: chefs don't build stoves or order gas; they cook with what's there, and a kitchen team keeps it all working."),
        R("cloudnative.15", "Cloud native roles: DevOps, SRE, platform engineering and internal developer platforms"),
    ],
    "labs": [
        LAB("Lab: Set up your platform lab: a kind cluster and a service to run", 3, 35,
            ["Create your own repository `platform-lab` from the files the guide gives (dev container with Docker-in-Docker, kind, kubectl, Helm and k6; `scripts/setup.sh`, `scripts/cluster.sh` and `scripts/reset.sh`), and open it in a 4-core GitHub Codespace.",
             "Create a kind cluster with `scripts/cluster.sh` and check the nodes with `kubectl get nodes`.",
             "Deploy the podinfo demo service (two replicas, a Service and probes) from `apps/podinfo/` and port-forward to it.",
             "Call its endpoints with curl: `/`, `/healthz`, `/readyz`, `/status/500` and `/delay/2`, and read `/metrics` to find the request duration histogram.",
             "Write down the service's user-facing promise in one sentence; later labs turn it into SLOs."],
            ["`kubectl get pods -n demo` shows two podinfo pods Running and Ready.",
             "`curl localhost:9898/` returns podinfo's JSON and `/metrics` shows `http_request_duration_seconds_bucket` lines."],
            KEEP),
    ],
    "quiz": {"focus": [
        "What SRE is and where it came from",
        "Why 100% reliability is the wrong target",
        "What toil is and the 50% cap on operational work",
        "How SRE relates to DevOps",
        "What problem platform engineering solves",
        "What an internal developer platform is and isn't",
        "Cognitive load and why it matters",
        "How SRE, DevOps and platform teams work together",
        "SRE team shapes and handing back the pager",
        "What the 2025 DORA report found about platforms",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Reliability targets: SLIs, SLOs and error budgets",
    "lessons": [
        R("core-obs.06", "SLIs, SLOs and error budgets"),
        N("pe-sre.03", "Choosing SLIs from user journeys: availability, latency, quality and freshness", 6,
          "Pick SLIs for a service from what its users do, and write each one as a ratio of good events to valid events.",
          ["start from critical user journeys (log in, search, check out, run a pipeline), not from the metrics you happen to have",
           "the SLI menu: request-driven services (availability, latency, quality), pipelines (freshness, correctness, coverage), storage (durability, throughput)",
           "write every SLI as good events / valid events, as a percentage; decide what counts as valid (exclude health checks, bots, client errors like 400 and 404 when they are the user's fault)",
           "measure where the user is: load balancer logs and metrics are close to the user; application metrics miss requests that never arrive; synthetic probes and real-user monitoring fill gaps",
           "latency SLIs use a threshold, not an average: 'proportion of requests faster than 300 ms'; you can have two latency SLIs (a typical and a long-tail threshold)",
           "keep it small: two or three SLIs per user journey that you would act on; dependency metrics belong on dashboards, not in SLOs"],
          "a shopping journey mapped to three SLIs; a ratio bar of good over valid requests; where each measurement point sits between user and database.",
          analogy="Judge a restaurant by what diners experience (food arrived hot and on time), not by how busy the kitchen fans are."),
        N("pe-sre.04", "Setting SLO targets: windows, the cost of nines, SLAs and the SLO document", 7,
          "Set an SLO target and window from real data and user needs, separate it from an SLA, and write it up in an SLO document.",
          ["start from what the service actually achieves and what users tolerate; set the target slightly below today's performance, not an aspiration",
           "the cost of nines: 99.9% over 30 days allows about 43 minutes of full outage; 99.99% about 4.3 minutes, which no human response can meet",
           "rolling windows (the last 28 or 30 days) versus calendar windows (this month or quarter): rolling for operations, calendar for reporting",
           "you can't be more reliable than your critical dependencies multiplied together; design around them (caching, fallbacks) or accept a lower target",
           "SLA versus SLO: the SLA is a contract with consequences (refunds, credits), set looser than the internal SLO so you see trouble before it costs money; many internal services have SLOs and no SLA",
           "the SLO document: service and owner, user journeys, SLIs with exact queries, targets and windows, the error budget policy, rationale, and a review date; agreed by product, engineering and SRE",
           "review SLOs every quarter: tighten if users complain while you meet it, loosen if you burn effort on a target nobody notices"],
          "a table of nines with allowed downtime per 30 days; two dependencies at 99.9% multiplying down; an SLO document page with its sections highlighted.",
          analogy="An SLO is the speed limit you set for your own fleet; the SLA is the fine written in the contract, set further out so you slow down before paying it."),
        N("pe-sre.05", "Error budget policies: what happens when the budget runs out", 6,
          "Write an error budget policy that says what the team does as the budget burns, and use it to balance releases against reliability.",
          ["the error budget is 100% minus the SLO: at 99.9% over 30 days with a million requests, 1,000 can fail",
           "the policy is agreed in advance, in writing, by product and engineering, so nobody negotiates during an outage",
           "typical tiers: budget healthy, ship as normal; burning fast, slow down risky changes and review alerts; exhausted, freeze feature releases except fixes and security patches until the window recovers, and put reliability work first",
           "exceptions: a dependency's outage, a one-off event, or an urgent business launch approved by a named person; record every exception",
           "error budgets also allow risk on purpose: if you have budget left, run that migration, chaos experiment or faster rollout",
           "what to avoid: policies nobody enforces, budgets used as a punishment, and SLOs so loose the budget never moves"],
          "a fuel gauge of remaining budget with three zones and the actions for each; a timeline where a freeze starts and lifts.",
          analogy="An error budget is a monthly data allowance: stream freely while you have plenty, slow down as it runs low, and once it's gone only essentials until the month resets."),
    ],
    "labs": [
        LAB("Lab: Write an SLO document and an error budget calculator", 4, 30,
            ["In `platform-lab`, copy the SLO document template from the guide into `slo/podinfo-slo.md`.",
             "Write two SLIs for podinfo (availability and latency) as good over valid events, deciding which requests are valid.",
             "Set targets and a 28-day rolling window, with a short rationale.",
             "Write `slo/budget.py`, a small Python script that turns a target, window and request count into an error budget in requests and minutes, and the burn rate for a given error ratio.",
             "Run it for 99%, 99.9% and 99.99% and for an error ratio of 1% and 0.5%, and write the error budget policy for podinfo with three tiers."],
            ["`python3 slo/budget.py --target 99.9 --days 28 --requests 1000000` prints a budget of 1000 requests and about 40.3 minutes.",
             "`slo/podinfo-slo.md` has SLIs, targets, window, owner, rationale and an error budget policy."],
            "Nothing to clean up: this lab writes files only. Commit them; later labs use them.", ui="30%"),
    ],
    "quiz": {"focus": [
        "How to write an SLI as good events over valid events",
        "Choosing SLIs from critical user journeys",
        "Which requests count as valid",
        "Why latency SLIs use thresholds, not averages",
        "Allowed downtime for common SLO targets",
        "Rolling versus calendar windows",
        "How dependencies limit achievable reliability",
        "SLA versus SLO",
        "What an error budget policy says",
        "Computing an error budget in requests",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Measuring and alerting on SLOs",
    "lessons": [
        R("core-obs.05", "Alerting without noise: symptoms, thresholds and on-call"),
        R("obs-prometheus.35", "Measuring SLOs with PromQL: availability and latency SLIs"),
        R("obs-prometheus.36", "Burn-rate alerts: alerting on SLOs"),
        N("pe-sre.06", "SLOs as code: OpenSLO, Sloth and Pyrra", 7,
          "Define SLOs as version-controlled code and generate their recording rules, burn-rate alerts and dashboards with Sloth or Pyrra.",
          ["why as code: SLOs reviewed in pull requests, the same for every service, and rules generated instead of hand-written PromQL that drifts",
           "OpenSLO: a vendor-neutral YAML specification for SLOs, SLIs, alert policies and data sources, supported in part by several tools",
           "Sloth: a small spec (service, SLO name, objective, error query and total query, alerting names and labels) becomes Prometheus recording rules for several windows plus multi-window, multi-burn-rate page and ticket alerts; runs as a CLI, in CI or as a Kubernetes operator with a PrometheusServiceLevel resource; reads a subset of OpenSLO",
           "Pyrra: an SLO resource on Kubernetes (ServiceLevelObjective) or a file; generates the rules and alerts and ships a web UI showing each SLO's budget and burn",
           "commercial and cloud options: Grafana's SLO feature, Datadog, Nobl9 and the clouds' own SLO monitoring (Google Cloud Monitoring, Amazon CloudWatch Application Signals, Azure Monitor) do the same job with their own data",
           "the generated alert pattern: page on a 14.4x burn over 1 hour (checked against 5 minutes) and 6x over 6 hours (30 minutes); ticket on slower burns over days",
           "pitfalls: low-traffic services where one failure burns hours of budget (add minimum request guards or synthetic traffic), SLIs that count the wrong requests, and alerts nobody routes"],
          "a ten-line Sloth spec on the left turning into a block of recording rules and two alerts on the right; the Pyrra UI with a budget line falling.",
          analogy="SLOs as code are a recipe card instead of a chef's memory: anyone can cook the same dish, and changes to the recipe are reviewed."),
        N("pe-sre.07", "SLO dashboards, reviews and reporting to stakeholders", 5,
          "Build SLO views people use, run a regular SLO review and report reliability in terms the business understands.",
          ["one dashboard per service: SLI now, SLO target, error budget remaining, burn rate over 1 hour and 6 hours, and recent deploys and incidents as annotations",
           "the weekly or fortnightly SLO review: services burning budget, incidents and their budget cost, alerts that fired without an incident (noise) and incidents no alert caught (gaps)",
           "reports for leaders: per journey, met or missed, budget spent and what it bought; trends over quarters, not daily wobbles",
           "SLOs as a planning input: budgets consistently spent mean reliability work in the next plan; budgets never touched may mean the target is too loose or you could ship faster",
           "keep the language user-centred: 'checkout worked for 99.95% of customers this month' instead of CPU graphs"],
          "a service dashboard with the four tiles called out; a monthly report card of journeys with green and amber rows.",
          analogy="A bank statement, not a heartbeat monitor: what came in, what went out and what's left, reviewed regularly."),
    ],
    "labs": [
        LAB("Lab: Measure podinfo's SLIs with Prometheus", 3, 35,
            ["Install kube-prometheus-stack with Helm (the guide's small values file) into a `monitoring` namespace on the kind cluster.",
             "Add a ServiceMonitor so Prometheus scrapes podinfo, and check the target is up in the Prometheus UI through a port-forward.",
             "Generate steady traffic with the k6 script from the guide.",
             "Write the availability SLI (non-5xx over all requests) and the latency SLI (requests under 250 ms over all requests) in PromQL, using podinfo's request histogram.",
             "Send some `/status/500` and `/delay/1` requests and watch both SLIs fall."],
            ["The podinfo target shows as up in Prometheus.",
             "Both SLI queries return a value near 1 under normal traffic and fall when errors and slow requests are sent."],
            KEEP),
        LAB("Lab: SLOs as code with Sloth and a burn-rate alert that fires", 5, 35,
            ["Write a Sloth spec `slo/podinfo.sloth.yaml` with a 99.5% availability SLO on podinfo's requests.",
             "Generate the rules with the Sloth container (`sloth generate`) and read the recording rules and the page and ticket alerts it made.",
             "Load the generated rules into Prometheus as a PrometheusRule and check the recording rules return data.",
             "Run the guide's k6 script with an error mix that burns the budget fast and watch the page alert go from inactive to pending to firing.",
             "Stop the errors and watch the alert resolve; note how long each step took and why."],
            ["`kubectl get prometheusrule -n monitoring` lists the podinfo SLO rules and the Prometheus UI shows `slo:sli_error:ratio_rate5m` for podinfo.",
             "The `PodinfoHighErrorRate` page alert reaches the firing state during the error burst."],
            KEEP),
    ],
    "quiz": {"focus": [
        "Why alert on symptoms rather than causes",
        "Writing an availability SLI in PromQL",
        "Writing a latency SLI from a histogram",
        "What a burn rate is",
        "The multi-window, multi-burn-rate alert pattern",
        "Why SLOs are defined as code",
        "What Sloth generates from a spec",
        "What Pyrra adds",
        "Handling low-traffic services",
        "What an SLO review looks at",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Toil, capacity and designing for failure",
    "lessons": [
        N("pe-sre.08", "Toil: measuring it and automating it away", 6,
          "Spot toil in an operations team's work, measure it and decide what to automate first.",
          ["the definition again: manual, repetitive, automatable, tactical, without enduring value, and growing linearly with the service",
           "what isn't toil: overhead (meetings, planning), project work, and on-call response that needs judgment; necessary is not the same as valuable",
           "measure it: tag tickets and interrupts for two to four weeks, survey the team, count pages and manual deploys; report toil as a share of time",
           "prioritise by frequency x time x risk of error; automate the most common, then the most dangerous",
           "the automation ladder: a documented procedure, a script, a self-service tool with guardrails, then fully automatic and self-healing (an operator or controller)",
           "the best fix is often removing the need: fix the bug that causes the restart, let teams do it themselves through the platform",
           "beware automation that hides problems or is too clever to debug; automation needs owners, tests and logs like any software"],
          "a stack of tickets sorted into toil and not-toil; a ladder from runbook to self-healing controller with an example on each rung.",
          analogy="Toil is washing dishes by hand every night; automation is the dishwasher; removing the need is using fewer dishes."),
        N("pe-sre.09", "Capacity planning and load testing", 7,
          "Forecast the capacity a service needs, test its limits with load tests and set autoscaling with headroom.",
          ["organic growth (more users) versus inorganic growth (a launch, a sale, a marketing push): forecast both, and get launch dates from the business early",
           "know each service's limit: requests per second per instance before latency breaks the SLO; find it with a load test, not a guess",
           "load test types: smoke, average load, stress (beyond expected), spike, and soak (hours, to find leaks); tools such as k6, Locust, JMeter and Gatling",
           "run tests against a production-like environment with realistic data and traffic mixes; check SLIs, not just whether it stayed up",
           "headroom: plan to run at 60 to 70% of the limit so a zone failure or spike still fits (N+1 or N+2 redundancy)",
           "autoscaling on Kubernetes: the Horizontal Pod Autoscaler on CPU or custom metrics, KEDA for event-driven scaling, cluster autoscaling or Karpenter for nodes; scaling takes time, so keep a floor",
           "quotas and limits are capacity too: cloud quotas, database connections and rate limits on dependencies"],
          "a growth curve with a launch spike and a capacity line kept above it; a k6 run graph where p95 latency bends upward at the service's limit.",
          analogy="Planning seats for a wedding: count the guests you expect, ask about the surprise plus-ones, and keep a few spare chairs."),
        N("pe-sre.10", "Designing for failure: timeouts, retries, circuit breakers, load shedding and graceful degradation", 7,
          "Apply the core resilience patterns so a failing dependency or a traffic spike degrades a service instead of taking it down.",
          ["every network call needs a timeout shorter than its caller's; no timeout means threads and connections pile up until everything stalls",
           "retries only for safe, idempotent operations, with exponential backoff and jitter and a retry budget; retries at every layer multiply load and cause retry storms",
           "circuit breakers stop calling a dependency that keeps failing and try again later; bulkheads keep one dependency's failure from using up all workers",
           "load shedding and rate limiting: reject excess work early and cheaply (HTTP 429 or 503) so the requests you accept still meet the SLO; prioritise critical traffic",
           "graceful degradation: serve cached or partial results, hide a broken recommendation panel, queue writes for later",
           "health checks that tell the truth: readiness reflects whether this instance can serve, not whether every dependency is up (or one outage removes every pod)",
           "where it lives: in libraries, in a service mesh (Istio, Linkerd) or a gateway; and how to prove it works: chaos experiments"],
          "a request chain where one slow dependency backs up the whole chain, then the same chain with timeouts, a circuit breaker and a fallback panel.",
          analogy="A house's fuse box: when one appliance shorts, its fuse trips so the rest of the house keeps its lights on."),
        R("core-cicd.05", "Deployment strategies: rolling, blue/green, canary and feature flags"),
    ],
    "labs": [
        LAB("Lab: Find podinfo's limit with k6 and scale it with an autoscaler", 3, 35,
            ["Install metrics-server on the kind cluster (the guide's command with the kind-specific flag).",
             "Give podinfo CPU requests and limits and run a k6 ramping test that raises load step by step while recording p95 latency and errors.",
             "Find the load at which p95 latency crosses 250 ms for one replica, and write it down as the per-pod limit.",
             "Add a HorizontalPodAutoscaler (target 60% CPU, 2 to 6 replicas), run the test again and watch replicas grow with `kubectl get hpa -w`.",
             "Compare the two runs and write a one-paragraph capacity plan with headroom."],
            ["The second k6 run keeps p95 under 250 ms at a load that broke a single replica.",
             "`kubectl get hpa -n demo` shows the autoscaler scaled podinfo above 2 replicas during the test."],
            KEEP),
    ],
    "quiz": {"focus": [
        "What counts as toil and what doesn't",
        "How to measure and prioritise toil",
        "The automation ladder",
        "Load test types and what each finds",
        "Headroom and N+1 capacity",
        "How autoscaling helps and where it lags",
        "Timeouts and why every call needs one",
        "Retries with backoff and jitter, and retry storms",
        "Circuit breakers, bulkheads and load shedding",
        "Readiness checks that don't take every pod out",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Incident response",
    "lessons": [
        N("pe-sre.11", "On-call that people can sustain: rotations, handoffs, alert hygiene and support", 6,
          "Design an on-call rotation that responds well and doesn't burn people out.",
          ["who is on call: the team that owns the service (you build it, you run it), with SRE or platform support; a primary and a secondary",
           "rotation size and shape: enough people that each is on call about one week in six to eight; follow-the-sun across time zones where possible",
           "load limits: Google's guide of at most about two incidents per 12-hour shift; more means fix the alerts or the service, not the people",
           "every page must be urgent, actionable and real; review every page weekly and delete or fix noisy alerts",
           "handoffs: a short written summary of open issues, recent changes and known risks at each shift change",
           "support the humans: compensation or time off for on-call, escalation paths so nobody is alone, training and shadow shifts before the first solo shift",
           "tools: a paging and scheduling tool (PagerDuty, Opsgenie's successors, Grafana IRM, incident.io or Rootly) wired to Alertmanager and chat"],
          "a rotation calendar with primary and secondary; a weekly page review table sorting pages into fix, tune and delete.",
          analogy="On-call is like hospital night shifts: rotas, handovers and a senior to call keep both patients and doctors safe."),
        N("pe-sre.12", "The incident lifecycle: detect, triage, declare and set severity", 6,
          "Recognise when something is an incident, declare it early and give it a severity that sets how people respond.",
          ["what an incident is: unplanned work to restore or protect service for users; detected by alerts, customers, support or engineers",
           "the lifecycle: detect, triage, declare, mitigate, resolve, then learn (the postmortem)",
           "declare early and cheaply: a chat command or button opens a channel, pages the right people and starts a timeline; downgrading is easy, a late declaration is costly",
           "severity levels by user impact, not by cause: for example SEV1 major outage or data loss, SEV2 significant degradation, SEV3 minor or workaround exists; each level sets who joins, how often you update and whether leaders are told",
           "triage questions: who is affected, how many, since when, is it getting worse, what changed recently",
           "security incidents follow the same shape but bring in the security team early and protect evidence",
           "write it down as you go: a timestamped timeline of what was seen, decided and done"],
          "a lifecycle ring from detect to learn; a severity table with impact, response and update cadence per level.",
          analogy="Calling the fire brigade early: a false alarm costs a few minutes, a late call can cost the building."),
        N("pe-sre.13", "Incident roles and communication: commander, operations, communications and scribe", 7,
          "Run an incident with clear roles and keep stakeholders and customers informed.",
          ["the incident command model, borrowed from emergency services: separate roles so nobody both debugs and coordinates",
           "incident commander: owns the incident, sets priorities, assigns work, decides; doesn't type commands; hands over explicitly if the incident runs long",
           "operations lead and responders: investigate and change production, and say what they are doing before doing it",
           "communications lead: updates stakeholders and customers on a fixed cadence; the scribe keeps the timeline (often the tooling does much of it)",
           "one incident channel, one bridge or call, and a pinned summary of current status, impact, next update time and who holds each role",
           "status pages and customer messages: what is affected, what you are doing, when the next update comes; no blame, no guesses about causes",
           "small teams combine roles, but the commander role is never skipped; practise it in game days"],
          "an org chart for one incident with the four roles and arrows to stakeholders; a pinned status message template.",
          analogy="A film set: the director decides, the crew does their jobs, and the publicist talks to the press, so nobody steps on anyone's lines."),
        N("pe-sre.14", "Mitigate first: rollback, feature flags, traffic shifting and runbooks that work at 3 a.m.", 7,
          "Stop the user impact quickly with safe mitigations, and write runbooks that make the next response faster.",
          ["mitigate before you understand: restore service first, find the root cause later",
           "the usual levers: roll back the last change, turn off a feature flag, shift traffic away from a bad zone or region, add capacity, restart, or fail over",
           "most incidents follow a change, so 'what changed?' (deploys, config, flags, infrastructure, dependencies) is the first question; GitOps makes rollback a revert",
           "roll forward only when a rollback is impossible or riskier (for example after a database migration)",
           "runbooks: one per alert, linked from the alert itself; symptoms, checks to run, safe mitigations, how to escalate; tested and kept next to the code",
           "playbooks for common scenarios (a dependency down, a bad deploy, a full disk, a certificate expiry) and automation for the steps that are always the same",
           "when to declare resolved: user impact gone and stable, monitoring watching, follow-up work captured"],
          "a lever board labelled rollback, flag off, shift traffic, add capacity; a runbook page linked from an alert with its sections.",
          analogy="When a pipe bursts you turn off the water first and find out why later."),
    ],
    "labs": [
        LAB("Lab: Incident game day: detect, declare, mitigate and keep a timeline", 4, 40,
            ["Start the guide's incident timeline file `incidents/2026-game-day.md` and pick roles (alone, you play all of them; with a friend, one is the commander).",
             "Run `scripts/break.sh 1`, which rolls out a podinfo change that makes a share of requests fail, and let the burn-rate alert from the earlier lab fire.",
             "Declare the incident in the timeline with a severity, impact and next update time, and post a status update from the template.",
             "Use `kubectl rollout history` and the recent changes to find what changed, then mitigate with `kubectl rollout undo` and confirm the SLI recovers.",
             "Write the runbook for the alert in `runbooks/podinfo-high-error-rate.md` from what you learned, and close the incident with the resolution time."],
            ["The podinfo availability SLI is back above the SLO target after the rollback.",
             "The timeline file has detection, declaration, mitigation and resolution times, and the runbook exists."],
            KEEP),
    ],
    "quiz": {"focus": [
        "What makes a page worth sending",
        "Sustainable on-call rotation size and load",
        "What an incident is and the lifecycle",
        "Why declare early",
        "Setting severity by user impact",
        "The incident commander's job",
        "Other incident roles",
        "What a good status update says",
        "Mitigating before root cause",
        "What a runbook contains",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Learning from incidents and chaos engineering",
    "lessons": [
        N("pe-sre.15", "Blameless postmortems: timeline, contributing factors and action items", 7,
          "Write a blameless postmortem that explains how an incident happened and leads to changes that make the next one less likely or less harmful.",
          ["when to write one: every SEV1 and SEV2, data loss, an on-call intervention, a long detection time, or anyone asking for one",
           "blameless means assuming people acted reasonably with what they knew at the time; ask 'how did the system make this the obvious action?' not 'who did it?'",
           "the parts: summary, impact (users, duration, budget spent), timeline, detection, response, contributing factors, what went well, what was lucky, action items, lessons",
           "contributing factors, not a single root cause: complex systems fail from several conditions together; 'human error' is where an investigation starts, not where it ends",
           "action items: specific, owned, dated and tracked like any work; prefer ones that prevent a whole class of failure (guardrails, automation, better alerts) over 'be more careful'",
           "the review meeting: walk the timeline together, invite the people involved to tell their story, keep it safe to speak",
           "learn across incidents: tag incidents, review themes quarterly, share postmortems widely; useful measures are detection and recovery times and repeat incidents, not the raw count"],
          "a postmortem document with its sections; a contributing-factors diagram where three conditions meet to cause the outage.",
          analogy="Air accident investigations: the goal is to stop the next crash, which needs pilots to speak freely, so the report finds causes, not culprits."),
        N("pe-sre.16", "Chaos engineering and game days: steady state, hypotheses and blast radius", 7,
          "Run a safe chaos experiment that tests a resilience assumption, and plan a game day for people and systems.",
          ["chaos engineering: experiments that inject real failures to find weaknesses before users do; it started with Netflix's Chaos Monkey",
           "the method: define steady state with SLIs, form a hypothesis ('if a pod dies, availability stays above 99.5%'), inject a failure, compare, learn",
           "start small: one pod in staging, a short duration, an abort switch and someone watching; grow the blast radius only as confidence grows; production experiments need an error budget and agreement",
           "failures to try: kill pods or nodes, add network latency or packet loss, fail a dependency, fill a disk, stress CPU, expire a certificate, lose a zone",
           "tools: Chaos Mesh and LitmusChaos (CNCF projects for Kubernetes), AWS Fault Injection Service, Azure Chaos Studio, Gremlin, and Toxiproxy for network faults in tests",
           "game days practise the people side too: alerts, runbooks, roles and communication, with a planned scenario and a debrief",
           "results go into backlogs like postmortem action items; a failed hypothesis is a success for the experiment"],
          "a steady-state SLI line with a fault injected and a dashed hypothesis band; a blast-radius target growing from one pod to one zone.",
          analogy="A fire drill: you set off the alarm on purpose, on a day you choose, to find out whether people and exits work before a real fire."),
    ],
    "labs": [
        LAB("Lab: Write a blameless postmortem for the game day", 1, 30,
            ["Copy the postmortem template from the guide into `postmortems/2026-game-day.md`.",
             "Fill in the summary, impact with error budget spent (use `slo/budget.py`) and the timeline from your incident file.",
             "Write the contributing factors (at least three) without naming a person as the cause, and what went well and what was lucky.",
             "Write at least four action items with an owner role, a due date and a type (prevent, detect, mitigate, process).",
             "Read it back with the guide's blameless checklist and rewrite any sentence that blames a person."],
            ["The postmortem has every section of the template filled in.",
             "Every action item has an owner, a date and a type, and no contributing factor is 'human error'."],
            "Nothing to clean up: this lab writes files only. Commit the postmortem.", ui="30%"),
        LAB("Lab: A chaos experiment with Chaos Mesh", 2, 35,
            ["Install Chaos Mesh on the kind cluster with Helm (the guide's settings for the containerd runtime that kind uses).",
             "Write the experiment card: steady state (the podinfo SLIs from Prometheus), hypothesis, blast radius, duration and abort condition.",
             "Apply a PodChaos experiment that kills one podinfo pod every 30 seconds while k6 sends traffic, and watch the SLIs.",
             "Apply a NetworkChaos experiment that adds 300 ms latency to one pod, and watch the latency SLI and the burn-rate rules.",
             "Record whether each hypothesis held, and write one improvement (for example more replicas or a PodDisruptionBudget)."],
            ["`kubectl get podchaos,networkchaos -n demo` shows both experiments, and Prometheus shows the SLIs during each.",
             "The experiment card records the result of both hypotheses and one improvement."],
            KEEP),
    ],
    "quiz": {"focus": [
        "When to write a postmortem",
        "What blameless means in practice",
        "Contributing factors versus a single root cause",
        "Good action items",
        "Measures that help learning across incidents",
        "The chaos engineering method",
        "Steady state and hypotheses",
        "Controlling blast radius",
        "Chaos engineering tools",
        "What a game day practises",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Platform as a product",
    "lessons": [
        N("pe-sre.17", "Platform as a product: users, discovery, roadmap and the platform product manager", 7,
          "Run a platform team like a product team: know its users, find their real problems, plan a roadmap and measure value.",
          ["developers are customers who can choose: if the platform is harder than doing it themselves, they will go around it",
           "discovery: interview developers, shadow a new hire's first deployment, map the developer journey from idea to production, and count waits and handoffs",
           "the platform product manager: owns the problem list, roadmap and adoption; says no to one-off requests that don't serve many teams",
           "start with the biggest shared pain (often environments, deployment or onboarding), ship a thin slice, and iterate with early-adopter teams",
           "treat it like a product: documentation, onboarding, release notes, support channels, deprecation policies and an SLO for the platform itself",
           "optional by default, mandatory only where risk demands it (security baselines, compliance)",
           "where you are: the CNCF Platform Engineering Maturity Model describes levels from provisional to optimising across investment, adoption, interfaces, operations and measurement; use it to choose the next step, not as a score"],
          "a developer journey map with red waiting steps; a roadmap with three slices; the five aspects of the CNCF maturity model.",
          analogy="A platform team is a small software company whose customers sit in the same building and can still choose a competitor."),
        N("pe-sre.18", "Anatomy of an internal developer platform: the planes and the tools in each", 7,
          "Describe the building blocks of an internal developer platform and which tools commonly fill each one.",
          ["a common reference model splits an IDP into planes: developer control plane, integration and delivery, resource, monitoring and logging, and security",
           "developer control plane: the interfaces developers touch (a portal such as Backstage, a CLI, version control with app and infrastructure code, workload specifications such as Score)",
           "integration and delivery: CI pipelines, artifact and image registries, a platform orchestrator, and continuous delivery with GitOps (Argo CD, Flux)",
           "resource plane: compute (Kubernetes, serverless), databases, queues, networks, created through IaC (Terraform, OpenTofu, Crossplane, Pulumi)",
           "monitoring and logging: metrics, logs and traces with OpenTelemetry, Prometheus and Grafana, plus SLOs out of the box",
           "security: secrets (Vault, External Secrets Operator), policy (Kyverno, OPA), identity and supply-chain checks (signing, SBOMs)",
           "the platform is the glue and the defaults, not the tools: buy or adopt open source for each block, build the integration and the paths"],
          "a five-plane diagram with tool names in each plane and a developer at the top using the portal.",
          analogy="An IDP is a car: the driver uses a wheel and pedals (the portal), while the engine, brakes and wiring underneath are separate parts built by specialists."),
        N("pe-sre.19", "Golden paths and paved roads: opinionated defaults with an exit", 6,
          "Design a golden path that makes the recommended way the easiest way, and keep an exit for teams with good reasons to leave it.",
          ["a golden path (Spotify's term) or paved road (Netflix's): a supported, opinionated, documented way to build and run a type of software",
           "what one contains: a template for a new service with the repository, CI, Dockerfile, deployment manifests, SLOs, dashboards, alerts, runbook stub and catalog entry already wired",
           "defaults that carry policy: security scanning, signing, resource limits and ownership labels arrive automatically, so compliance is the default, not a review step",
           "day 2 matters more than day 1: the path also covers upgrades, dependency updates and deprecations, or templates rot after creation",
           "keep an exit: teams can step off the path, but then they own what the path would have given them; the path must win on value",
           "start with the most common workload (often a stateless HTTP service), measure time to first production deploy, then add paths for workers, data pipelines or AI services"],
          "a park with a paved path and a muddy shortcut; a new-service template expanding into the files and wiring it creates.",
          analogy="A golden path is a well-lit, signposted road; you may still walk through the field, but you bring your own torch."),
        N("pe-sre.20", "Platform teams and Team Topologies: the thinnest viable platform and interaction modes", 6,
          "Shape a platform team and how it works with other teams, using the Team Topologies model.",
          ["Team Topologies' four team types: stream-aligned (deliver user value), platform, enabling (coach and spread skills) and complicated-subsystem teams",
           "the platform team's purpose is to reduce stream-aligned teams' cognitive load so they can deliver on their own",
           "three interaction modes: collaboration (work closely for a while to discover), X-as-a-service (consume with little interaction), facilitating (teach and help); platform capabilities should move toward X-as-a-service",
           "the thinnest viable platform: start with a wiki page of conventions and a few templates if that's enough; add components only when they remove real toil",
           "staffing: product thinking, software engineering, infrastructure and SRE skills, and developer experience; size grows with the number of teams served, not with the tool count",
           "anti-patterns: a platform built in isolation for a year, a team that becomes a ticket queue, mandated adoption without value, and a platform that recreates the whole cloud console"],
          "the four team types as coloured blocks with interaction arrows; a platform growing from a wiki page into a portal.",
          analogy="A good platform team is like a city's water utility: you don't phone them to fill a glass, you turn the tap."),
    ],
    "labs": [
        LAB("Lab: Platform discovery: a developer journey map and a golden path charter", 3, 30,
            ["Interview yourself or a colleague with the guide's question list about creating and shipping a new service.",
             "Draw the developer journey from idea to production in `platform/journey.md` with each step, its wait time and its handoffs.",
             "Pick the biggest pain and write a one-page golden path charter in `platform/golden-path-charter.md`: users, problem, the path's contents, success measures and what is out of scope.",
             "Map the path's contents onto the five IDP planes and the tools the later labs use.",
             "Write three platform roadmap slices, each shippable on its own."],
            ["`platform/journey.md` lists every step with wait times and handoffs.",
             "The charter names its users, a measurable success target (for example time to first production deploy) and what it leaves out."],
            "Nothing to clean up: this lab writes files only. Commit them; the Backstage labs build the path.", ui="30%"),
    ],
    "quiz": {"focus": [
        "Why a platform is treated as a product",
        "Platform discovery techniques",
        "The platform product manager's role",
        "The CNCF platform maturity model",
        "The planes of an internal developer platform",
        "Which tools fill each plane",
        "What a golden path contains",
        "Day 2 and keeping an exit",
        "Team Topologies team types and interaction modes",
        "The thinnest viable platform and anti-patterns",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Developer portals with Backstage",
    "lessons": [
        N("pe-sre.21", "Backstage architecture: the app, the backend, plugins and the new frontend system", 7,
          "Explain what Backstage is, how its frontend, backend and plugins fit together, and how you create and run an app.",
          ["Backstage: an open-source framework for building developer portals, created at Spotify, a CNCF incubating project; you build your own app from it rather than install a finished product",
           "core features: the software catalog, software templates (the scaffolder), TechDocs and search; everything else is a plugin",
           "architecture: a React frontend app and a Node.js backend made of plugins and services, with a database (SQLite for development, PostgreSQL for production)",
           "the backend system: plugins and modules wired with dependency injection; the new frontend system, built from extensions, is the default for new apps since 2026 (older apps still run the legacy system while they migrate)",
           "creating an app: `npx @backstage/create-app@latest`, then `yarn start` runs the frontend on port 3000 and the backend on 7007; configuration in `app-config.yaml` and per-environment overrides",
           "staying current: Backstage releases monthly; upgrade with `yarn backstage-cli versions:bump` regularly, because skipping months makes upgrades painful",
           "managed options exist (Spotify Portal for Backstage, Roadie) for teams that don't want to run it, and commercial portals (Port, Cortex and others) are alternatives"],
          "a diagram of browser, frontend app, backend plugins and PostgreSQL; a terminal creating an app and the portal home page appearing.",
          analogy="Backstage is a kit of building blocks for a shop front: you get shelves, tills and signs, and you choose the layout and add your own counters."),
        N("pe-sre.22", "The Backstage software catalog: entities, kinds, relations and catalog-info.yaml", 7,
          "Model services, APIs, resources, systems and owners in the Backstage catalog with catalog-info.yaml files.",
          ["the catalog answers 'what do we run, who owns it and how does it connect?'; it's the backbone the other features use",
           "entities are YAML descriptors like Kubernetes objects: apiVersion backstage.io/v1alpha1, kind, metadata (name, description, annotations, tags, links) and spec",
           "kinds: Component (a service, website or library), API, Resource (a database or bucket), System (a group of components and APIs), Domain, Group, User, Location and Template",
           "relations: ownedBy, partOf, providesApi, consumesApi, dependsOn; they build the system graph and ownership",
           "catalog-info.yaml lives in each repository next to the code; the catalog discovers it from registered locations or providers (GitHub discovery, organisation data from GitHub, Microsoft Entra ID or LDAP)",
           "annotations connect plugins: for example `github.com/project-slug`, `backstage.io/techdocs-ref` and `backstage.io/kubernetes-id`",
           "keep it accurate: generate descriptors from templates, validate them in CI, and make ownership required; a stale catalog loses trust fast"],
          "a catalog-info.yaml beside the entity page it produces; a system graph of components, APIs and a database with owner relations.",
          analogy="The catalog is a building's directory board: every office, who works there and which corridor connects them."),
        N("pe-sre.23", "Backstage software templates: parameters, steps, actions and golden paths", 7,
          "Write a Backstage software template that creates a new service from a golden path skeleton and registers it in the catalog.",
          ["templates are entities of kind Template (apiVersion scaffolder.backstage.io/v1beta3) loaded into the catalog",
           "parameters: a JSON Schema form (with ui:field helpers such as OwnerPicker and RepoUrlPicker) that the portal renders for the user",
           "steps run actions in order: fetch:template copies a skeleton and fills `${{ values.name }}` placeholders with Nunjucks; publish:github (or GitLab, Bitbucket, Azure DevOps) creates the repository; catalog:register adds the new component",
           "output: links to the new repository and its catalog page",
           "the skeleton holds the golden path: source code, Dockerfile, CI workflow, Kubernetes manifests, catalog-info.yaml, an SLO spec and docs",
           "custom actions extend the scaffolder for your own systems (create a cloud account, open a ticket, request a database); the template editor and dry run let you test without creating anything",
           "templates cover day 1; plan day 2 with updates to the skeleton plus tools that open pull requests to existing services"],
          "a template.yaml with its parameters and three steps; the generated form in the portal; the created repository and catalog entry.",
          analogy="A template is a cookie cutter plus a recipe card: every cookie has the same shape, and you only choose the flavour."),
        N("pe-sre.24", "TechDocs, plugins and running Backstage in production", 7,
          "Add docs-like-code and key plugins to a portal, and plan authentication, permissions, hosting and upgrades for production.",
          ["TechDocs: Markdown in each repository, built with MkDocs and served in the portal next to the component; build in CI and publish to object storage for production",
           "plugins that make the portal useful: Kubernetes (workloads by component), CI status (GitHub Actions, GitLab), Argo CD, Grafana and PagerDuty links, cost and security insights; check each plugin's maintenance status",
           "search across the catalog and docs; scorecards and tech insights (in some plugins and products) to nudge standards",
           "authentication with your identity provider (GitHub, Microsoft Entra ID, Okta, Google) and sign-in resolvers that map users to catalog Users",
           "the permissions framework for who can see or run what, especially templates and actions that create resources",
           "AI and the catalog: Backstage's actions registry and MCP server let AI assistants query the catalog and run approved actions; expose read actions freely, gate write actions with permissions",
           "production: PostgreSQL, a container image deployed to Kubernetes, config from environment variables and secrets, monitoring, and monthly upgrades with a small owning team"],
          "a component page with tabs for docs, Kubernetes and CI; a production deployment diagram with the identity provider, Backstage pods, PostgreSQL and object storage.",
          analogy="A portal is like a company intranet: it's only as good as what's on it and how current it is."),
    ],
    "labs": [
        LAB("Lab: Run Backstage and model your services in the catalog", 2, 45,
            ["In the Codespace, create a Backstage app with `npx @backstage/create-app@latest` (Node.js 24 and Yarn from the guide), start it with `yarn start` and open the forwarded port 3000.",
             "Write `catalog/` descriptors for your lab: a Group, a System `platform-lab`, the podinfo Component, its API and a Resource for Prometheus.",
             "Register them in `app-config.yaml` under `catalog.locations` and restart; open the entity pages and the system graph.",
             "Add a `docs/` folder and `mkdocs.yml` to the podinfo component and the `backstage.io/techdocs-ref` annotation, then open its Docs tab.",
             "Break a descriptor on purpose (a missing owner), find the error in the backend log, and fix it."],
            ["The catalog lists the podinfo component owned by your group and part of the `platform-lab` system.",
             "The podinfo entity page shows its API relation and its TechDocs page."],
            "Stop `yarn start` with Ctrl+C. The Backstage app folder stays in your Codespace for the next lab; delete it at the end of the course.", ui="40%"),
        LAB("Lab: A golden path template in Backstage", 3, 40,
            ["Create the skeleton folder `templates/http-service/skeleton/` with a small app, Dockerfile, Kubernetes manifests, a Sloth SLO spec and a catalog-info.yaml using `${{ values.name }}` placeholders.",
             "Write `templates/http-service/template.yaml` with parameters for name, owner and description and steps fetch:template, then catalog:write and debug:log (no repository is created, so no token is needed).",
             "Register the template and run it from the portal's Create page; read the task log.",
             "Open the template editor, change a parameter and use the dry run to see the files it would produce.",
             "Add an SLO objective parameter with a default and see it land in the generated SLO spec."],
            ["The template appears on the Create page and a run finishes successfully with the debug log showing the generated values.",
             "The dry run shows a generated catalog-info.yaml and SLO spec with the values you entered."],
            "Stop `yarn start` with Ctrl+C. Delete the Backstage app folder when you finish the course.", ui="40%"),
    ],
    "quiz": {"focus": [
        "What Backstage is and isn't",
        "Backstage frontend, backend and plugins",
        "Creating and configuring a Backstage app",
        "Catalog entity kinds",
        "Entity relations and ownership",
        "Where catalog-info.yaml lives and how it is discovered",
        "Software template parameters and steps",
        "Common scaffolder actions",
        "TechDocs and docs like code",
        "Permissions, authentication and AI actions in production",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Self-service infrastructure and guardrails",
    "lessons": [
        R("gitops-argo.01", "GitOps principles: declarative, versioned, pulled and continuously reconciled"),
        R("gitops-argo.15", "ApplicationSets: list, cluster, Git and matrix generators"),
        N("pe-sre.25", "Self-service infrastructure: Terraform modules, Crossplane compositions and platform orchestrators", 7,
          "Choose how developers request infrastructure through the platform: reusable IaC modules, Kubernetes-style APIs with Crossplane, or a platform orchestrator.",
          ["the goal: a developer asks for 'a PostgreSQL database for my service' and gets a compliant one in minutes, without a ticket",
           "IaC modules: versioned Terraform or OpenTofu modules with safe defaults, consumed from templates and run by a pipeline or HCP Terraform, Spacelift or similar; familiar, but outside the cluster",
           "Crossplane: a CNCF graduated project that turns Kubernetes into a control plane for cloud resources; providers manage cloud APIs, and compositions define your own simple API (for example a Database claim) backed by many resources; continuously reconciled like GitOps",
           "platform orchestrators and workload specs: tools (such as Humanitec, Kratix or kro) take a workload's declared needs (for example a Score file) and produce the infrastructure and configuration per environment",
           "the abstraction trade-off: hide what developers don't need, expose what they must control (size, region, backups), and version the API like any API",
           "where it plugs in: portal template, Git pull request, GitOps sync; with policy checks and cost estimates before anything is created"],
          "the same database request flowing three ways (module in a pipeline, a Crossplane claim, an orchestrator reading a workload spec), ending in the same cloud database.",
          analogy="Ordering from a menu instead of entering the kitchen: the chef decides how to cook it safely, you choose the dish and a few options."),
        N("pe-sre.26", "Policy as code and guardrails: Kyverno, OPA Gatekeeper and ValidatingAdmissionPolicy", 7,
          "Enforce platform standards automatically with policy as code at admission time and in CI, without blocking teams needlessly.",
          ["guardrails, not gates: automatic checks that stop unsafe changes and explain why, instead of manual review queues",
           "where policies run: in CI on manifests and Terraform plans (shift left), at Kubernetes admission (the last line), and continuously as audits on what already runs",
           "Kyverno: policies written as Kubernetes YAML to validate, mutate (add defaults), generate (create resources such as a NetworkPolicy per namespace) and verify image signatures; the kyverno CLI tests policies in CI",
           "OPA Gatekeeper: constraint templates with Rego policies, plus constraints that apply them; OPA and Conftest also check non-Kubernetes files",
           "ValidatingAdmissionPolicy: built into Kubernetes (stable since 1.30) with CEL expressions, for simple checks without installing a controller; MutatingAdmissionPolicy is following",
           "common platform policies: require owner and team labels, require resource requests and limits, disallow the latest tag and privileged pods, allow images only from approved registries, require signed images",
           "roll out in audit mode first, publish the reports, then enforce; give every rejection a clear message and a link to the fix"],
          "a manifest flowing through CI checks and the admission webhook, rejected with a friendly message; the same rule written in Kyverno, Rego and CEL side by side.",
          analogy="Guardrails on a mountain road: they don't stop you driving, they stop you going over the edge."),
        N("pe-sre.27", "Multi-tenancy on Kubernetes: namespaces, quotas, network isolation and virtual clusters", 6,
          "Share Kubernetes clusters safely between teams with namespaces, RBAC, quotas, network policies and, where needed, virtual clusters.",
          ["soft multi-tenancy (teams in one organisation) versus hard (untrusted tenants); most internal platforms are soft",
           "namespace per team or per team-environment, created by the platform with RBAC, ResourceQuota, LimitRange and a default-deny NetworkPolicy already applied",
           "Hierarchical namespaces and tools like Capsule group namespaces per tenant; Kyverno generate rules can create the defaults",
           "virtual clusters (vCluster): each tenant gets its own API server running inside a namespace of the host cluster, so they can install CRDs and have cluster-admin without touching the host",
           "cluster per team or environment: the strongest isolation and the highest cost; fleets managed with GitOps and cluster API",
           "noisy neighbours, shared node pools, cost attribution by namespace labels, and choosing the model by trust, compliance and cost"],
          "one cluster divided into team namespaces with quota meters and network walls; a vCluster inside a namespace with its own API server.",
          analogy="An apartment building: shared foundations and plumbing, but every flat has its own lock, meter and walls; a virtual cluster is a flat with its own front desk."),
        R("core-iac.06", "IaC in a pipeline: plan, review, apply and policy"),
    ],
    "labs": [
        LAB("Lab: Guardrails with Kyverno: audit, enforce and explain", 5, 35,
            ["Install Kyverno with Helm on the kind cluster.",
             "Apply the guide's ClusterPolicies in Audit mode: require a `team` label, require CPU and memory requests, and disallow the `latest` image tag.",
             "Read the PolicyReports to see which existing workloads would fail, and fix podinfo's manifests.",
             "Switch the policies to Enforce, try to apply a bad Deployment and read the rejection message.",
             "Add a generate policy that creates a default-deny NetworkPolicy and a ResourceQuota in every new namespace labelled `platform/tenant`, and test it with a new namespace."],
            ["A Deployment without a `team` label is rejected with the policy's message.",
             "A new namespace labelled `platform/tenant=team-a` gets the NetworkPolicy and ResourceQuota automatically."],
            KEEP),
        LAB("Lab: Self-service team environments with Argo CD ApplicationSets", 6, 40,
            ["Install Argo CD on the kind cluster and log in to its UI through a port-forward.",
             "In `platform-lab`, create `tenants/team-a/` and `tenants/team-b/` folders, each with a namespace, quota and app manifests.",
             "Write an ApplicationSet with a Git directory generator that creates one Argo CD Application per folder under `tenants/`.",
             "Push and watch Argo CD create both environments; then add `tenants/team-c/` with a pull request-style commit and watch the third appear.",
             "Change team-b's quota in Git and watch Argo CD sync it, then delete a resource by hand and watch self-heal restore it."],
            ["`kubectl get applications -n argocd` lists one Application per tenant folder, all Synced and Healthy.",
             "Adding a folder in Git creates a new tenant environment without running kubectl."],
            KEEP),
    ],
    "quiz": {"focus": [
        "What self-service infrastructure gives developers",
        "Terraform modules versus Crossplane compositions",
        "What a platform orchestrator and workload spec do",
        "Choosing the right level of abstraction",
        "Guardrails versus gates",
        "Where policies run: CI, admission and audit",
        "Kyverno, Gatekeeper and ValidatingAdmissionPolicy compared",
        "Rolling out policies in audit mode first",
        "Soft versus hard multi-tenancy and namespace defaults",
        "Virtual clusters versus cluster per team",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Measuring delivery, developer experience and cost",
    "lessons": [
        N("pe-sre.28", "DORA metrics: throughput and instability, and how to measure them", 7,
          "Measure software delivery performance with the DORA metrics and use them to improve, not to rank teams.",
          ["DORA (DevOps Research and Assessment), now part of Google Cloud, has studied software delivery for more than ten years",
           "throughput: change lead time (commit to production), deployment frequency, and failed deployment recovery time; instability: change fail rate and rework rate (unplanned deployments to fix user-facing problems, added in 2024)",
           "the finding that holds year after year: speed and stability go together; the best teams deploy often and break less",
           "how to measure: from version control, CI/CD and incident data, per service; open-source tools such as Four Keys-style pipelines or DevLake, and features in many delivery platforms",
           "use them for a team's own improvement over time; don't compare teams or set them as targets (Goodhart's law), and pair them with outcomes and wellbeing",
           "the 2025 DORA report on AI-assisted development: AI adoption is near universal and now linked to higher throughput, but it amplifies the system it lands in, so instability can grow without strong platforms, small batches and good testing"],
          "two gauges for throughput and instability with the five metrics; a pipeline timeline showing where lead time is measured.",
          analogy="A team's DORA metrics are like a runner's split times: useful for their own training, misleading as a league table between different races."),
        N("pe-sre.29", "Measuring a platform: adoption, satisfaction, developer experience and the SPACE framework", 6,
          "Show whether a platform is working with adoption, outcome and developer experience measures.",
          ["measure outcomes, not output: number of templates built means little; time to first deploy and teams onboarded mean a lot",
           "adoption: share of services on golden paths, active users of the portal, self-service requests versus tickets",
           "speed and quality outcomes: onboarding time, time to first production deploy, lead time and change fail rate for platform users versus others",
           "developer experience: regular short surveys (satisfaction, ease, perceived productivity, net promoter style), plus the DevEx dimensions of feedback loops, cognitive load and flow state",
           "the SPACE framework: satisfaction and well-being, performance, activity, communication and collaboration, efficiency and flow; use several dimensions together, never one number",
           "close the loop: publish results, show what you changed because of them, and retire features nobody uses"],
          "a platform scorecard with adoption, outcome and satisfaction tiles; the five SPACE letters each with an example measure.",
          analogy="Judge a new road by how many people choose it and how quickly they get home, not by how many kilometres of asphalt were laid."),
        R("cloudnative.11", "Cost management for Kubernetes: rightsizing, autoscaling and OpenCost"),
        N("pe-sre.30", "FinOps for platform teams: cost visibility, showback and unit costs", 6,
          "Give teams cost visibility through the platform and use unit costs to steer decisions.",
          ["FinOps: cloud financial management as a shared practice of engineering, finance and product; its phases are inform, optimise and operate",
           "cost allocation needs labels or tags set by default on everything the platform creates: team, service, environment, cost centre",
           "showback (report each team's costs) versus chargeback (bill them internally); start with showback in the portal next to each service",
           "unit economics: cost per request, per customer or per pipeline run, so a growing bill can be judged against growing usage",
           "platform levers: rightsizing defaults, autoscaling and scale-to-zero for idle environments, spot or preemptible capacity for tolerant work, TTLs on preview environments, storage and log retention",
           "FOCUS, the FinOps Open Cost and Usage Specification, gives billing data from different clouds and tools the same columns",
           "budgets and anomaly alerts per team, and cost as a field in architecture and design reviews"],
          "a service page showing monthly cost, cost per thousand requests and a trend; the inform, optimise and operate loop.",
          analogy="Showing every flat its own electricity meter: nobody is told off, but everyone starts switching off lights."),
    ],
    "labs": [
        LAB("Lab: Compute DORA metrics from deployment and incident data", 2, 30,
            ["Download the guide's sample `data/deployments.csv` and `data/incidents.csv` (or generate them with the guide's script) into `platform-lab`.",
             "Write `metrics/dora.py` that computes deployment frequency, median change lead time, change fail rate and median failed deployment recovery time for each service.",
             "Run it for two services and compare each against its own previous quarter.",
             "Add rework rate from deployments marked as unplanned fixes.",
             "Write three sentences on what you would improve first and why, without ranking the teams."],
            ["`python3 metrics/dora.py data/deployments.csv data/incidents.csv` prints the metrics for each service and quarter.",
             "The output includes a rework rate and the numbers match the guide's check values."],
            "Nothing to clean up: this lab writes files only. Commit them.", ui="20%"),
    ],
    "quiz": {"focus": [
        "The DORA throughput metrics",
        "The DORA instability metrics and rework rate",
        "Why speed and stability go together",
        "Using DORA metrics without ranking teams",
        "What the 2025 DORA report says about AI",
        "Platform adoption and outcome measures",
        "Developer experience dimensions",
        "The SPACE framework",
        "Showback versus chargeback and unit costs",
        "Platform levers for cost",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "AI in reliability and platforms",
    "lessons": [
        N("pe-sre.31", "AI for SRE: investigation agents, guardrails and keeping humans in charge", 6,
          "Use AI assistants and agents in operations safely: where they help, what they may do on their own and how to keep humans accountable.",
          ["where AI helps today: summarising alerts and incident channels, drafting status updates and postmortems, querying logs, metrics and traces in plain language, and investigating likely causes across telemetry and recent changes",
           "AI SRE agents (commercial and open source) investigate on their own and propose a cause and a fix; results vary, so judge them on your own incidents",
           "the risks: confident wrong answers, acting on stale or partial data, prompt injection through logs or tickets, and leaking sensitive data to a model",
           "permission design: read-only by default; any change (rollback, scale, restart) goes through the same approvals, audit logs and blast-radius limits as a human; narrow tools, not a shell with admin rights",
           "MCP servers (for observability tools, Kubernetes, the catalog) give assistants structured access; treat each as a privileged integration",
           "keep the skill: people still lead incidents and own decisions; review the agent's reasoning in postmortems and measure whether it actually shortens detection and recovery"],
          "an incident channel where an assistant posts a summary and a suggested rollback, with an approve button and an audit log entry.",
          analogy="An AI agent in operations is a fast new junior: great at gathering facts at 3 a.m., but a senior signs off before anything changes."),
        N("pe-sre.32", "Platforms for AI workloads: model gateways, GPU capacity and AI on the golden path", 6,
          "Extend a platform so teams can build and run AI features safely: model access, GPU capacity, evaluation and cost control on the golden path.",
          ["AI features are now ordinary workloads, so they need the same golden path: a template for an AI service with a model gateway client, evals in CI, tracing and an SLO",
           "model gateways (AI gateways) give one front door to hosted and self-hosted models with keys, quotas, routing, fallbacks, logging and cost attribution per team",
           "GPU capacity: scarce and expensive; shared GPU node pools, queueing, quotas per team, autoscaling on inference demand, and Kubernetes dynamic resource allocation for sharing devices",
           "self-hosted inference on Kubernetes (KServe, vLLM, llm-d) as a platform capability, with the same observability and policies",
           "guardrails: approved models list, data classification rules, prompt and response logging with privacy controls, and evaluation before release",
           "cost: tokens and GPU hours shown per team and per feature through the same FinOps showback"],
          "the IDP planes diagram with an AI lane added: gateway, GPU pool, evals and tracing; a template for an AI service.",
          analogy="Adding AI to a platform is like adding a new kind of power outlet to a building: it needs proper wiring, meters and breakers, not extension cords."),
        R("llmops-running-ai-in-production.22", "SLOs for LLM services: latency, availability and quality"),
        R("llmops-running-ai-in-production.24", "Incident response for AI features: outages, bad answers and runaway cost"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Where AI helps in incident response today",
        "Risks of AI agents in operations",
        "Permissions for AI agents",
        "MCP servers as privileged integrations",
        "Measuring whether an AI assistant helps",
        "What a model gateway does for a platform",
        "Managing GPU capacity on a platform",
        "AI on the golden path",
        "SLOs for LLM services",
        "Incident types specific to AI features",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Capstone: a reliability and platform review",
    "lessons": [
        L("Capstone: a reliability and platform review, and what to learn next", 6,
          "Run a combined reliability and platform review of a service and plan your next steps in SRE and platform engineering.",
          ["the review brings everything together: SLOs and error budget policy, burn-rate alerts and runbooks, on-call health, recent incidents and postmortem actions, capacity and resilience, golden path adoption, guardrails, DORA metrics, developer satisfaction and cost",
           "a review is a conversation with the owning team, not an audit: start with what users experience and what slows the team down",
           "turn findings into a short, prioritised plan: one reliability improvement, one toil removal, one platform improvement",
           "the capstone lab: review your own `platform-lab` service end to end and write the report",
           "where to go next: deeper observability (Prometheus, Grafana and OpenTelemetry), GitOps with Argo CD, Kubernetes certifications, the Certified Backstage Associate (CBA), and cloud DevOps certifications",
           "keep practising: write SLOs for something you run, volunteer for postmortem reviews, and contribute to open-source platform tools"],
          "a one-page review report with sections ticked; a map of next topics branching from this one.",
          analogy="Like an annual health check: a few measurements, an honest conversation and a short list of changes for the year."),
    ],
    "labs": [
        LAB("Lab: Capstone: review your service and publish the platform-lab report", 1, 45,
            ["Run `scripts/review.sh`, which gathers the lab's current state: SLO compliance from Prometheus, firing alerts, Kyverno policy reports, Argo CD application health and catalog entities.",
             "Fill in the review template from the guide in `REVIEW.md`: SLOs and budget, alerts and runbooks, incidents and actions, capacity and resilience, guardrails, golden path, DORA metrics and cost notes.",
             "Score each area as healthy, watch or act, with evidence.",
             "Write the prioritised plan: one reliability improvement, one toil removal and one platform improvement, each with an owner role and a measure of success.",
             "Run `scripts/reset.sh` to delete the cluster, and commit the report and your lab files so the repository becomes a portfolio piece."],
            ["`REVIEW.md` scores every area with evidence from the lab and ends with a three-item plan.",
             "`kind get clusters` no longer lists the lab cluster after the reset."],
            "Run `scripts/reset.sh` to delete the kind cluster, then stop or delete the Codespace. Keep the repository: it is your portfolio."),
    ],
    "quiz": {"focus": [
        "What a combined reliability and platform review covers",
        "Starting a review from user experience",
        "Choosing evidence for each review area",
        "Turning findings into a prioritised plan",
        "Matching SLOs, alerts and runbooks",
        "Checking postmortem actions are done",
        "Golden path adoption as a review signal",
        "Using DORA metrics in a review",
        "Cost and capacity in a review",
        "Next steps in SRE and platform engineering",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "Platform Engineering and SRE",
    "subtitle": "SLOs and error budgets, incident response, internal developer platforms with Backstage, golden paths and platform as a product, with hands-on labs",
    "level": "intermediate",
    "project": ("A platform lab the learner builds in their own GitHub Codespace: a kind cluster running a demo service with "
                "SLOs measured in Prometheus and generated by Sloth, burn-rate alerts, a load test and autoscaling, an incident "
                "game day with a runbook and blameless postmortem, a Chaos Mesh experiment, a Backstage portal with a catalog "
                "and a golden path template, Kyverno guardrails, self-service team environments with Argo CD ApplicationSets, "
                "DORA metrics, and a final reliability and platform review."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Services break in ways users notice, and developers lose days to tickets, YAML and tools before they can "
            "ship. <strong>Platform Engineering and SRE</strong> teaches the two disciplines that fix this, as they are "
            "practised today: site reliability engineering (SLIs, SLOs and error budgets, burn-rate alerting, sustainable "
            "on-call, incident response, blameless postmortems and chaos engineering) and platform engineering (platform "
            "as a product, internal developer platforms, golden paths, Backstage, self-service infrastructure, policy "
            "guardrails, DORA metrics, developer experience and FinOps), plus how AI is changing both.</p><p>Each section "
            "has short video lessons, a 10-question quiz with explained answers and guided labs. In the labs you build a "
            "small platform in your own GitHub Codespace on a kind Kubernetes cluster, with Prometheus, Sloth, k6, Chaos "
            "Mesh, Backstage, Kyverno and Argo CD (no cloud account or card needed).</p>"
        ),
        "highlights": [
            "SLIs, SLOs and error budgets you can defend, with policies that teams follow",
            "SLOs as code with Sloth and multi-window burn-rate alerts in Prometheus",
            "Incident response with clear roles, fast mitigation, runbooks and blameless postmortems",
            "Chaos engineering and game days with Chaos Mesh",
            "Platform as a product: golden paths, Team Topologies and a Backstage developer portal",
            "Self-service infrastructure, Kyverno guardrails, DORA metrics, FinOps and AI in operations",
        ],
        "who_this_is_for": [
            "DevOps, cloud and Kubernetes engineers moving into SRE or platform roles",
            "Developers and tech leads who run services in production and want fewer, shorter incidents",
            "Engineering managers who want to build or improve a platform team",
        ],
        "prerequisites": [
            "Comfortable with the Linux command line, Git and basic Kubernetes (Pods, Deployments, Services)",
            "Some experience running or deploying a web service",
            "A free GitHub account for the labs (a GitHub Codespace; a 4-core machine uses the free monthly allowance faster, so stop it between labs)",
        ],
        "learning_outcomes": [
            "Choose SLIs from user journeys and set SLOs, error budgets and error budget policies",
            "Measure SLOs with PromQL and generate burn-rate alerts with SLOs as code",
            "Reduce toil, plan capacity with load tests and design services that degrade gracefully",
            "Run incidents with clear roles, mitigate fast and write blameless postmortems",
            "Run safe chaos experiments and game days",
            "Design an internal developer platform as a product with golden paths",
            "Build a Backstage portal with a software catalog, templates and TechDocs",
            "Offer self-service infrastructure with GitOps and enforce guardrails with policy as code",
            "Measure delivery, developer experience and cost, and use AI in operations safely",
        ],
        "seo_title": "Platform Engineering and SRE Course: SLOs, Incident Response and Backstage",
        "seo_description": "Learn SRE and platform engineering: SLIs, SLOs, error budgets, burn-rate alerts, incident response, postmortems, chaos engineering, Backstage, golden paths, Kyverno and DORA metrics, with labs.",
        "tools": ["Kubernetes", "kind", "Prometheus", "Grafana", "Sloth", "k6", "Chaos Mesh", "Backstage", "Kyverno", "Argo CD", "Helm", "GitHub Codespaces"],
    },
    "sections": S,
    "notes": [
        "Intermediate course for engineers who know basic Kubernetes and Linux. Explain each term the first time it appears. Name products as examples, never as endorsements. Don't invent version numbers, dates, prices or limits beyond the facts below.",
        "Facts checked on 25 Dec 2026: Backstage is a CNCF incubating project (accepted 2020, incubating since March 2022) and releases monthly; the new frontend system reached its 1.0 release candidate and became the default for new apps in v1.49 (2026), with the legacy system still supported while apps migrate; the getting-started guide recommends Node.js 24 or 26, Yarn 4 via corepack, `npx @backstage/create-app@latest` and `yarn start` (frontend 3000, backend 7007); Backstage has an actions registry and an MCP actions backend (experimental) that exposes registered actions to AI assistants, with permission gating. The 2025 DORA report (State of AI-assisted Software Development, nearly 5,000 respondents): about 90% AI adoption, AI now linked to higher throughput, AI amplifies strengths and weaknesses, about 90% of organisations use at least one internal platform and platform quality shapes AI's value. DORA metrics: change lead time, deployment frequency, failed deployment recovery time (throughput), change fail rate and rework rate (instability, rework rate added in 2024). Google SRE workbook burn-rate alerts: page 14.4x over 1h with 5m, 6x over 6h with 30m; ticket 3x over 1d with 2h and 1x over 3d with 6h (for a 30-day window). ValidatingAdmissionPolicy is GA since Kubernetes 1.30. Crossplane is a CNCF graduated project. The CNCF Platform Engineering Maturity Model (2023) has five aspects (investment, adoption, interfaces, operations, measurement) and four levels (provisional, operational, scalable, optimizing).",
        "Labs: the learner's own repository `platform-lab`, opened in a GitHub Codespace (Ubuntu dev container with Docker-in-Docker; 4-core recommended for Backstage). `scripts/setup.sh` installs kind, kubectl, Helm and k6; `scripts/cluster.sh` makes a kind cluster; `scripts/reset.sh` deletes it. The demo service is podinfo (ghcr.io/stefanprodan/podinfo) with /status/{code} and /delay/{seconds} endpoints and an http_request_duration_seconds histogram. Prometheus via kube-prometheus-stack, SLOs via the Sloth container, Chaos Mesh, Kyverno and Argo CD via Helm or their install manifests, Backstage via create-app. No cloud account.",
        "Shared pe-sre.* lessons are library lessons (registry generator/inputs/pe-sre-shared.md): write them course-neutral (no course name, no 'in this course', no 'in the lab'; 'next' only by topic). Reused lessons keep their videos. Two lessons are course-only: the start-here lesson and the capstone.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
