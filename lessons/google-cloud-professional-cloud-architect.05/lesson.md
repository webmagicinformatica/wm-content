# Case study: Altostrat Media

Altostrat is a media company with a large library of podcasts, interviews, news broadcasts and documentaries. It's already on Google Cloud for most things, and now wants generative AI to summarise and tag its content, filter harmful material, talk to users in natural language and drive revenue with personalisation. Its leaders say **reliability and cost management are the top priorities**. This case study tests AI design, responsible AI, storage cost, hybrid Kubernetes, CI/CD and observability. It's also one of the two case studies used by the renewal exam.

## What runs today

- **GKE** for the content management and delivery platform.
- The media library in **Cloud Storage**.
- **BigQuery** as the data warehouse for user behaviour and consumption.
- **Cloud Run functions** for event-driven tasks: transcoding, metadata extraction and recommendations.
- **Legacy on-premises** systems for content ingestion and archive, due to move to Google Cloud soon.
- Identity through Google identity and third-party identity providers.
- **Cloud Monitoring** plus open-source **Prometheus**, with alerts mostly by **email**.

## Requirements to designs

| Requirement | Design |
|---|---|
| Automatic summaries of diverse media | **Gemini** multimodal models on **Agent Platform**, reading audio and video directly or transcripts |
| Rich metadata with NLP and computer vision | **Speech-to-Text** transcripts, **Video Intelligence** (shots, labels, text), **Vision** for images, **Natural Language** for entities; results into BigQuery |
| Detect and filter inappropriate content | Gemini **safety filters**, Video Intelligence explicit content detection, **Model Armor** on prompts and responses, and **human review** for borderline items |
| Auditable, explainable AI decisions | Log prompts, model versions, inputs and decisions; keep reasons and scores with each decision; **Cloud Audit Logs**; explainability features for ML models |
| Natural language interaction and 24/7 support | Agents built on **Agent Platform**, and **Conversational Agents** for support, grounded in content and help articles |
| Personalised recommendations | Recommendations from viewing data in BigQuery, using recommendation models or Agent Search recommendations |
| Optimise storage cost for growing media | Cloud Storage **Autoclass** or **lifecycle rules** moving older media to Nearline, Coldline and Archive; keep popular content in Standard |
| Kubernetes on-premises and in the cloud | GKE in the cloud and **GKE on-premises (Google Distributed Cloud)**, managed together as one **fleet** |
| Centralised CI/CD for containers | **Cloud Build** and **Cloud Deploy** with Artifact Registry, deploying to all fleet clusters |
| Secure, high-performance hybrid ingestion | **Dedicated or Partner Interconnect** for ingestion, HA VPN as backup |
| Reliable operations across environments | **Managed Service for Prometheus** to keep existing metrics, Cloud Monitoring alerting policies routed to on-call channels instead of email |
| Trends, insights and content strategy | **BigQuery** with metadata and usage, dashboards in Looker |

## A content pipeline

1. A new episode is uploaded to Cloud Storage.
2. An event starts a Cloud Run function or workflow.
3. Speech-to-Text, Video Intelligence and Gemini produce a transcript, labels, a summary and a safety score.
4. Items flagged as harmful go to a human review queue; others are published.
5. Metadata and summaries land in BigQuery, which feeds search, recommendations and the viewer chat assistant.

## Practice questions

**1. Media storage costs keep rising, and old episodes are rarely watched. What should you do with the least effort?**

Turn on **Autoclass** on the bucket (or lifecycle rules to colder classes). Deleting content or moving it on-premises breaks availability and the cost goal.

**2. Regulators ask why a video was removed. What design supports the answer?**

An auditable pipeline: log the model, version, inputs, scores and the reviewer's decision for each item, and keep them in a locked log bucket or a Cloud Storage bucket with a locked retention policy, with a copy in BigQuery for analysis.

**3. The team wants one way to deploy containers to cloud and on-premises clusters. What fits?**

A GKE fleet including on-premises clusters, with Cloud Build and Cloud Deploy pipelines targeting each cluster.

## Exam tips

- Reliability and cost are the stated priorities: prefer managed, autoscaling services and storage classes that follow access.
- Harmful content answers combine automated detection with human review.
- "Auditable and explainable" means logging decisions and their reasons, not just the final result.
- Alerts by email are a hint to route alerts properly.

## Key terms

- **Autoclass:** Cloud Storage moving objects between classes automatically by access.
- **Multimodal:** a model that takes text, images, audio or video.
- **Transcoding:** converting media into other formats or sizes.
