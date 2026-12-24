# Cloud Computing Fundamentals: research notes (CB44, read 24 Dec 2026)

Vendor-neutral beginner course; not an exam course. Sources: the providers' own pages and docs, read 24 Dec 2026.

## Definitions
- NIST SP 800-145 (The NIST Definition of Cloud Computing): five essential characteristics (on-demand self-service,
  broad network access, resource pooling, rapid elasticity, measured service), three service models, four deployment
  models. Still the standard reference definition.

## Free offers (change often: lessons tell learners to check the provider's page)
- AWS (accounts created after 15 July 2025): Free plan or paid plan. US$100 credits at sign-up plus up to US$100 for
  completing activities. The Free plan ends after 6 months or when the credits are used; then upgrade or the account
  closes. Joining an AWS Organization ends Free Tier credits. Older accounts keep the legacy 12-month Free Tier.
  (aws.amazon.com/free, AWS News Blog July 2025, AWS Free Tier FAQs.)
- Microsoft Azure free account: US$200 credit to use within 30 days; some services free for 12 months; always-free
  services; move to pay-as-you-go to continue. Phone, card and a Microsoft or GitHub account; one per customer.
  (azure.microsoft.com/free and the free account FAQ.)
- Google Cloud: free trial US$300 credit for 90 days for new customers; Free Tier products free within monthly limits
  (e2-micro in some US regions, Cloud Storage and others); if not upgraded the trial billing account closes.
  (cloud.google.com/free, docs.cloud.google.com/free.)

## Current names and recent changes to teach (Dec 2026)
- Microsoft Entra ID (formerly Azure Active Directory). Microsoft Foundry (formerly Azure AI Foundry). Microsoft Fabric
  for warehouse/lakehouse analytics (Azure Synapse is the older product). Azure Managed Redis (Azure Cache for Redis
  retiring).
- Google Cloud: Gemini Enterprise Agent Platform (formerly Vertex AI; per the repository's gcp-shared.md naming);
  Cloud Run functions (formerly Cloud Functions); Google Cloud Observability (formerly the operations suite);
  Infrastructure Manager runs Terraform (Deployment Manager reached end of support in 2026); Google Cloud
  Well-Architected Framework (formerly the Architecture Framework); Cloud NGFW policies.
- AWS: AWS App Runner closed to new customers; Amazon SageMaker AI; AWS Health Dashboard; Support plans changed (see the
  CLF-C02 research); AWS European Sovereign Cloud.
- Terraform is HashiCorp, an IBM company (acquisition closed Feb 2025); OpenTofu is the open-source fork.

## Not stated as numbers on purpose
- Region and zone counts and market-share percentages change every quarter; lessons say "dozens of regions" and give
  the order (AWS largest, then Microsoft, then Google) without percentages, and point to the providers' live maps.
