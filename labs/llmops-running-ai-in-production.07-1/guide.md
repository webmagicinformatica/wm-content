# Lab: Set an SLO, load test, and run a failure drill with a runbook

**Goal:** decide what "good enough" means for the helpdesk and practise an outage before a real one. You write a latency SLO and a usable-answer SLO, load alert rules into Prometheus, stop the model server during steady load, watch the errors and alerts, measure how long recovery takes, and write a runbook with the first checks and the mitigation levers.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama, Jaeger and Prometheus running in Docker. About 20 minutes, including a drill of about 4 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the metrics lab. Start the containers you need:

```bash
docker start ollama jaeger prometheus
```

Open `docs/benchmarks.md`: your p50 and p95 numbers are the starting point for the SLO.

## 1. Write the SLOs

1. Create `docs/slo.md`. An SLO (service level objective) is a target for an SLI (service level indicator: a measured ratio of good events to all events); the error budget is how much may go wrong. Adjust the latency threshold to your own benchmarks; 8 seconds suits a 4-core CPU with the 1.5B model:

```bash
cat > docs/slo.md <<'EOF'
# Service level objectives: Nimbus Notes helpdesk

Measured over a rolling 28 days. Numbers come from docs/benchmarks.md (p50 about 4 s, p95 about 5 s for one user
on a 4-core CPU with qwen2.5:1.5b) plus headroom for a few users at once.

| SLO | SLI (what we measure) | Target | Error budget |
|---|---|---|---|
| Latency | Share of /ask requests answered in 8 s or less (`helpdesk_request_seconds`) | 95% | 5% of requests may be slower |
| Usable answers | Share of /ask requests that return HTTP 200 from the primary model (not an error, not a fallback) | 99% | 1% may fail or need the fallback |
| Answer quality (offline) | Eval suite pass rate on main (evals/cases.yaml) | 75% or more, every must-refuse case passes | checked on every pull request |

A fallback answer is a served answer, but it comes from a weaker model, so it doesn't count as a good event for
the usable-answer SLO. Cached answers count as good events.

Alerts: p95 above 8 s for 5 minutes; fallback rate above 20% for 1 minute; error rate above 5% for 1 minute
(prometheus/alerts.yml).
EOF
```

## 2. Add the alert rules

2. Create `prometheus/alerts.yml`. Each alert fires on a symptom users feel (slow answers, weaker answers, failed answers), not on a cause such as CPU usage. `for` is how long the condition must hold before the alert moves from *pending* to *firing*:

```bash
cat > prometheus/alerts.yml <<'EOF'
# Alert rules for the helpdesk. Thresholds come from docs/slo.md.
groups:
  - name: helpdesk
    rules:
      - alert: HelpdeskLatencyHigh
        expr: histogram_quantile(0.95, sum by (le) (rate(helpdesk_request_seconds_bucket[5m]))) > 8
        for: 5m
        labels:
          severity: page
        annotations:
          summary: "Helpdesk p95 latency is above the 8 s SLO"
          runbook: "docs/runbook.md#helpdesklatencyhigh"
      - alert: HelpdeskFallbackRateHigh
        expr: sum(rate(helpdesk_fallbacks_total[1m])) / sum(rate(helpdesk_requests_total{status!="cached"}[1m])) > 0.2
        for: 1m
        labels:
          severity: page
        annotations:
          summary: "More than 20% of helpdesk requests need the fallback model"
          runbook: "docs/runbook.md#helpdeskfallbackratehigh"
      - alert: HelpdeskErrors
        expr: sum(rate(helpdesk_requests_total{status="error"}[1m])) / sum(rate(helpdesk_requests_total[1m])) > 0.05
        for: 1m
        labels:
          severity: page
        annotations:
          summary: "More than 5% of helpdesk requests fail"
          runbook: "docs/runbook.md#helpdeskerrors"
EOF
```

   The first two are the SLO alerts: p95 latency over the SLO for 5 minutes, and fallback rate over 20%. The third catches total failure, which you will cause in the drill.

3. Point Prometheus at the rules. Replace `prometheus/prometheus.yml`:

```bash
cat > prometheus/prometheus.yml <<'EOF'
# Prometheus scrapes the helpdesk's /metrics every 5 seconds and evaluates the alert rules.
global:
  scrape_interval: 5s
  evaluation_interval: 5s

rule_files:
  - alerts.yml

scrape_configs:
  - job_name: helpdesk
    static_configs:
      - targets: ["localhost:8000"]
EOF
```

4. Check the files with `promtool` (it ships in the Prometheus image) and reload Prometheus without restarting it:

   ```bash
   docker run --rm -v "$PWD/prometheus:/etc/prometheus" --entrypoint promtool \
     prom/prometheus:v3.17.0 check config /etc/prometheus/prometheus.yml
   curl -s -X POST localhost:9090/-/reload -w "%{http_code}\n"
   ```

   `promtool` prints `SUCCESS: 3 rules found`, and the reload prints `200`. In the Prometheus UI (port 9090 in the **Ports** tab), open **Alerts**: the three rules are listed as **Inactive**.

## 3. Run the failure drill

5. Create the drill load script, which asks a new question every 2 seconds (new, so the cache can't hide the outage) and prints the time, the HTTP status and the seconds taken:

```bash
cat > scripts/drill.sh <<'EOF'
#!/usr/bin/env bash
# Failure drill load: ask a new question every 2 seconds and print the time, HTTP status and seconds taken.
# Stop with Ctrl+C.
i=0
while true; do
  i=$((i + 1))
  out=$(curl -s -o /dev/null -w '%{http_code} %{time_total}s' localhost:8000/ask \
    -H 'Content-Type: application/json' \
    -d "{\"question\": \"How do I reset my password? (drill $i)\", \"user\": \"drill\"}")
  echo "$(date +%T) $out"
  sleep 2
done
EOF
chmod +x scripts/drill.sh
```

6. Start the app in the first terminal:

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

7. Start the steady load in a second terminal and leave it running:

   ```bash
   scripts/drill.sh
   ```

   Lines such as `07:15:26 200 4.789487s` appear every few seconds.

8. Open a third terminal with **+**. Write down the time and stop the model server:

   ```bash
   date +%T; docker stop ollama
   ```

   In the drill terminal, the status turns to `503` within a few seconds. Each failing request still takes about 4 seconds: the client retries the primary model twice with backoff, then tries the fallback model, which lives on the same stopped server. In the app terminal you see `llm:` warnings for each retry and fallback.

9. Leave Ollama stopped for about 90 seconds and watch the **Alerts** page in Prometheus (refresh it). `HelpdeskErrors` and `HelpdeskFallbackRateHigh` go **Pending** and then, after their 1 minute `for`, **Firing**. `HelpdeskLatencyHigh` may go pending but won't fire within the drill, because its condition must hold for 5 minutes.

10. Recover. In the third terminal:

    ```bash
    date +%T; docker start ollama
    ```

    Watch the drill terminal for the first `200`. Recovery time is the time from `docker start` to the end of that first successful request. In our drill it was about 9 seconds: the first answer took longer because the model had to load into memory again (a cold start). After a minute or two the alerts return to **Inactive**.

11. Stop the drill with **Ctrl+C** in its terminal. Write down: when you stopped Ollama, how many requests failed, when the alerts fired, and the recovery time.

## 4. Write the runbook

12. Create `docs/runbook.md` with one section per alert, the first checks, the mitigation levers and your drill record. Replace the drill numbers at the end with yours:

```bash
cat > docs/runbook.md <<'EOF'
# Runbook: Nimbus Notes helpdesk

Dashboards: Prometheus at port 9090 (queries below), Jaeger at port 16686 (service `helpdesk`).
Logs: the uvicorn terminal (`llm:` warnings show retries and fallbacks).

## HelpdeskErrors
More than 5% of /ask requests return 503: neither model answered.
1. Is the model server up? `docker ps --filter name=ollama` and `curl -s localhost:11434/api/tags`.
2. Look at the app log for `ask: ... failed` and the error type (connection refused, timeout, 404 model not found).
3. Mitigate: start or restart the model server (`docker start ollama`); if a model is missing, pull it again.
   Expect a cold start: the first answer after a restart takes several seconds longer while the model loads.

## HelpdeskFallbackRateHigh
More than 20% of requests need the fallback model, so users get weaker answers.
1. Jaeger: open recent traces and look for failed `chat qwen2.5:1.5b` spans and their error.
2. Check `config/models.yaml` and `LLM_MODEL` for a wrong or retired model name.
3. Mitigate: fix the model name or the model server; if the primary model can't recover soon, make the fallback
   the primary deliberately in config (it passed the smoke evals) and announce reduced quality.

## HelpdeskLatencyHigh
p95 latency has been above the 8 s SLO for 5 minutes.
1. Prometheus: `sum by (model) (rate(helpdesk_tokens_total[5m])) * 60` for a token surge, and the request rate.
2. Jaeger: sort by Longest First; check whether the `chat` span or something else takes the time.
3. Mitigate: lower `max_tokens` in config, route short questions to the 0.5B model, or shed load.

## Mitigation levers
- **Fallback model:** automatic in `helpdesk/llm.py`; check its rate and quality.
- **Prompt rollback:** set `PROMPT_VERSION` back to the last good version (for example `answer_v1`) and restart.
- **Feature flag / kill switch:** switch the assistant off for users and show the support email instead, until it
  is healthy (the app doesn't have this flag yet: a gap for the readiness review).

## Failure drill: 23 Dec 2026
Stopped the Ollama container for 95 s during steady load (scripts/drill.sh). Every request returned 503 after
about 4 s of retries and fallback; HelpdeskErrors and HelpdeskFallbackRateHigh fired after about 1 minute;
HelpdeskLatencyHigh stayed pending. Recovery: first 200 response 9 s after `docker start ollama` (cold start).
EOF
```

13. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Add SLOs, alert rules, drill script and runbook"
    git push
    ```

## Check your work

- `docs/slo.md` defines a latency SLO and a usable-answer SLO with targets based on your benchmarks.
- The **Alerts** page in Prometheus lists `HelpdeskLatencyHigh`, `HelpdeskFallbackRateHigh` and `HelpdeskErrors`, so the rules loaded.
- `docs/runbook.md` covers the alerts, first checks and mitigation levers (fallback, prompt rollback, feature flag), and records the drill's error spike and recovery time.

## Clean up

Make sure the Ollama container is running again: `docker ps` must list `ollama` (if not, run `docker start ollama`). Stop Prometheus with `docker stop prometheus`. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
