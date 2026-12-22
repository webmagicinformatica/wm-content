# Prometheus Certified Associate (PCA): exam guide

Source: CNCF, "Prometheus Certified Associate (PCA) Exam Curriculum" (github.com/cncf/curriculum, PCA_Curriculum.pdf),
the certification pages training.linuxfoundation.org/certification/prometheus-certified-associate and
cncf.io/training/certification/pca, and the Linux Foundation candidate documentation for multiple-choice exams
(docs.linuxfoundation.org/tc-docs/certification/faq-mc and important-instructions-mc). Read on 22 Dec 2026. The domain
names, weights and competencies below are transcribed from the curriculum. The exam facts change, so lessons must tell
learners to check them on the official pages.

**Exam facts (22 Dec 2026):** associate level (the Linux Foundation lists it as Beginner). Online, proctored (PSI
secure browser), multiple-choice exam: 60 multiple-choice questions, 90 minutes; a score of 75% or above passes; the
score report is emailed within 24 hours. US$250, which includes one free retake; 12 months to take the exam after
purchase. No prerequisites. The certification is valid for 2 years; renew by passing the exam again before it expires.
The curriculum names no Prometheus version; the current release line is Prometheus 3.x (3.17 in December 2026), so
lessons teach Prometheus 3 and point out where older 2.x material differs.

**Who it is for:** engineers who want to show foundational knowledge of observability and skills with Prometheus:
SREs, DevOps and platform engineers, developers and operators who monitor applications and infrastructure.

## Domain 1: Observability Concepts (18%)
- Metrics
- Understand logs and events
- Tracing and Spans
- Push vs Pull
- Service Discovery
- Basics of SLOs, SLAs, and SLIs

## Domain 2: Prometheus Fundamentals (20%)
- System Architecture
- Configuration and Scraping
- Understanding Prometheus Limitations
- Data Model and Labels
- Exposition Format

## Domain 3: PromQL (28%)
- Selecting Data
- Rates and Derivatives
- Aggregating over time
- Aggregating over dimensions
- Binary operators
- Histograms
- Timestamp Metrics

## Domain 4: Instrumentation and Exporters (16%)
- Client Libraries
- Instrumentation
- Exporters
- Structuring and naming metrics

## Domain 5: Alerting & Dashboarding (18%)
- Dashboarding basics
- Configuring Alerting rules
- Understand and Use Alertmanager
- Alerting basics (when, what, and why)

## Notes for the writer
- Domain tags in the outline: D1 Observability Concepts, D2 Prometheus Fundamentals, D3 PromQL, D4 Instrumentation
  and Exporters, D5 Alerting & Dashboarding.
- Primary references: prometheus.io/docs (concepts, configuration, querying, practices, alerting, instrumenting),
  the Alertmanager docs, the OpenMetrics specification, grafana.com/docs for dashboards, opentelemetry.io for traces,
  and the Google SRE book (sre.google) for SLOs.
- Current versions (Docker Hub tags, 22 Dec 2026): prom/prometheus v3.17.0, prom/alertmanager v0.35.1,
  prom/node-exporter v1.13.1, prom/blackbox-exporter v0.30.0, prom/pushgateway v1.11.5, grafana/grafana 13.0.x,
  Python prometheus-client 0.27.0.
