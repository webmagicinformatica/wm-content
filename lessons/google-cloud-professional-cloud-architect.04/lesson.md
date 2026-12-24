# Case study: Cymbal Retail

Cymbal is a fast-growing online retailer with a huge product catalogue spread across several retail sub-verticals. Keeping that catalogue accurate is a constant struggle, shoppers find it hard to discover products, and call-centre agents type orders in by hand. Cymbal wants generative AI to fix all three, on a modernised stack. This case study tests AI design, human review, conversational commerce, data integration, monitoring and security. It's also one of the two case studies used by the renewal exam.

## Three goals

1. **Catalogue and content enrichment:** generate product attributes, descriptions and images from supplier information, consistently across channels.
2. **Conversational commerce with product discovery:** AI virtual agents in the website and mobile app, using Google's product discovery AI to find the most relevant products.
3. **Technical stack modernisation:** cut manual processes, data transfers and error handling with cloud infrastructure, secure data handling, third-party integrations and proactive monitoring.

## What runs today

- A mix of on-premises and cloud systems.
- MySQL, Microsoft SQL Server, Redis and MongoDB for catalogue and customer data.
- Kubernetes clusters for containerised apps.
- Legacy **SFTP file transfers** and **ETL batch** processing.
- A custom web app that searches relational databases by product name and category.
- An **IVR** that routes calls; agents type orders by hand when customers can't finish online.
- Grafana, Nagios and Elastic for monitoring; data silos and hard-to-integrate tools.

## Requirements to designs

| Requirement | Design |
|---|---|
| Attribute generation from titles, descriptions and images | **Gemini** multimodal models through **Agent Platform**, prompted with the catalogue's category structure, with structured (JSON) output |
| Image variations, background and colour changes, text overlays | **Imagen** image generation and editing |
| Human-in-the-loop review | A review web app (for example on **Cloud Run**) where associates approve, reject or edit suggestions before the catalogue is updated |
| Natural-language product discovery | **Agent Search for commerce** (the case study's Discovery AI, formerly Vertex AI Search for commerce) |
| Virtual agents in web and app | **Conversational Agents** in **Customer Engagement Suite**, grounded in the catalogue and calling order APIs |
| Reduce call-centre costs | Virtual agents for routine calls replacing the IVR; **Agent Assist** helping human agents |
| Scalability and performance | Managed, autoscaling services: GKE or Cloud Run, Cloud SQL, Memorystore, Agent Search |
| Replace SFTP and batch ETL | **Pub/Sub** and **Dataflow** for event-driven pipelines; **Cloud Storage** landing for supplier files; **BigQuery** for a unified customer view |
| Proactive monitoring | **Cloud Monitoring** and Cloud Logging, Managed Service for Prometheus for existing dashboards |
| Data security and compliance | IAM least privilege, **Sensitive Data Protection** to find and mask customer data, **Model Armor** to screen prompts and responses, CMEK and audit logs |
| Reduce data-centre hosting costs | Move databases to Cloud SQL and Memorystore with Database Migration Service |

## Practice questions

**1. Generated descriptions sometimes contain wrong claims. What does the case study already require that addresses this?**

Human-in-the-loop review: associates approve, reject or edit each suggestion before the catalogue changes.

**2. Shoppers type "waterproof hiking boots under 100 for wide feet". The current app only matches names and categories. What should replace it?**

Agent Search for commerce, which understands natural language and ranks products for relevance.

**3. Supplier data arrives by nightly SFTP, and errors are found days later. What should you recommend?**

Supplier files land in Cloud Storage, which triggers an event; Pub/Sub and Dataflow validate and process them as they arrive, and errors go to a dead-letter topic for review.

**4. Prompts to the shopping assistant may contain card numbers. What reduces the risk?**

Model Armor to screen prompts and responses, plus Sensitive Data Protection to find and mask sensitive data in logs.

## Exam tips

- Generated catalogue content (attributes, descriptions, images) always goes through human review before publishing; live virtual-agent replies rely on grounding, safety filters and Model Armor instead.
- "Discovery AI" in the case study means Google's retail search and recommendations, today's Agent Search for commerce.
- Replacing SFTP and batch ETL points to event-driven pipelines.
- Don't train a model from scratch when a foundation model with good prompts and grounding meets the need.

## Key terms

- **IVR:** interactive voice response, the phone menu that routes calls.
- **Conversational commerce:** shopping through natural-language chat or voice.
- **HITL:** human in the loop, a person checking AI output before it's used.
