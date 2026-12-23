# Research notes: Microsoft Azure Fundamentals (AZ-900), read 23 Dec 2026

Sources: the AZ-900 study guide and certification page (see `exam-guides/microsoft-azure-fundamentals.md`) and the
Microsoft Learn documentation pages cited in the mock-test pack. Current state taught in the course:

- **Names:** Microsoft Entra ID (formerly Azure Active Directory), Microsoft Entra Domain Services (formerly Azure AD
  Domain Services), Microsoft Entra External ID for external identities (B2B collaboration and customer identity;
  Azure AD B2C is no longer sold to new customers), Microsoft Defender for Cloud (formerly Azure Security Center and
  Azure Defender), Microsoft Purview (formerly Azure Purview plus Microsoft 365 compliance), Microsoft Cost Management.
- **Azure Blueprints is retiring:** phased retirement from 31 July 2026, final retirement 31 January 2027; replaced by
  template specs (definitions and versions) and deployment stacks (assignment, lifecycle and deny settings). Not in
  the July 2026 skills list: the course mentions it once as retiring and teaches Azure Policy, locks and IaC.
- **TCO calculator:** the standalone Azure TCO calculator is no longer offered; for on-premises vs Azure comparisons
  Microsoft points to the Azure Migrate business case. The skills list names only the pricing calculator.
- **Networking:** new virtual networks get private subnets with no default outbound internet access (Microsoft retired
  default outbound access for new VNets in 2026: check the current docs); Basic SKU public IP
  addresses retired on 30 September 2025 (Standard SKU only). Teach "outbound access needs a NAT gateway, a load
  balancer or a public IP" only at the fundamentals level.
- **Availability sets** remain on the exam; Microsoft recommends availability zones or Virtual Machine Scale Sets
  with flexible orchestration for new workloads.
- **Storage:** blob access tiers hot, cool, cold (online) and archive (offline, rehydrate to read); minimum storage
  durations cool 30 days, cold 90 days, archive 180 days. Redundancy LRS, ZRS, GRS, GZRS, with RA-GRS and RA-GZRS for
  read access to the secondary. Standard general-purpose v2 is the recommended account type; premium block blob,
  premium file shares and premium page blob accounts for low latency.
- **Monitoring:** Azure Monitor (metrics, logs in Log Analytics workspaces queried with KQL, alerts with action groups,
  Application Insights for application performance monitoring, with OpenTelemetry); Azure Service Health = Azure
  status (status page), Service Health (your subscriptions' services and regions) and Resource Health; Azure Advisor
  five categories: reliability, security, performance, cost and operational excellence, plus Advisor score.
- **Exam:** 45 minutes, pass 700, price by country (US$99 in the US at the time of writing), certification doesn't
  expire, minor update 20 July 2026.
