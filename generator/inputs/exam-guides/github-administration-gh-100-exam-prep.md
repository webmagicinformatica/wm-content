# GitHub Administration (GH-100): exam guide

Source: Microsoft Learn, "Study guide for Exam GH-100: GitHub Enterprise Administrator"
(learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/gh-100, page updated 30 Nov 2026,
"Skills measured as of July 2026") and the certification page "GitHub Administration"
(learn.microsoft.com/en-us/credentials/certifications/github-administration/, updated 7 Dec 2026). Read on
22 Dec 2026. The change log says the exam "changed significantly" in July 2026: new objectives were added, some were
removed, existing objectives moved between functional groups and all were reworded. The skills below are transcribed
from the guide. The exam facts come from the certification page and change, so lessons must tell learners to check
them there.

**Exam facts (22 Dec 2026):** certification "GitHub Administration", exam GH-100 (study guide title "GitHub
Enterprise Administrator"); intermediate level; roles Administrator, DevOps Engineer, Technology Manager.
100 minutes; proctored through Pearson VUE; "you may have interactive components to complete". A score of 700 or
greater (scaled) is required to pass. English only. Price depends on the country or region where the exam is
proctored (check the scheduling page). If you fail, you can retake after 24 hours; later retakes wait longer (retake
policy). GitHub certifications can be renewed on Microsoft Learn during the six months before they expire (check the
renewal page and your Learn profile for the expiry date). There is a free practice assessment and an exam sandbox
(GHCertDemo.starttest.com). Microsoft publishes no question count for this exam. Most questions cover generally
available features; the exam may include Preview features that are commonly used.

**Audience profile (verbatim):** Candidates for this exam should have experience administering GitHub Enterprise
environments, including user identity and access management, GitHub Actions, enterprise-level governance, and the
administration of features that support secure software development (such as GitHub Advanced Security).
Administrators in this role support both GitHub Enterprise Cloud and Server deployments and collaborate with
development, security, and operations teams to ensure effective use of GitHub tools and services.

## Skills at a glance

| Tag | Domain | Weight |
|---|---|---|
| D1 | Manage GitHub identities and access | 15–20% |
| D2 | Administer GitHub Enterprise environment | 10–15% |
| D3 | Implement secure software development and compliance | 25–30% |
| D4 | Manage GitHub Actions | 20–25% |
| D5 | Monitor and optimize GitHub usage | 10–15% |

## D1 Manage GitHub identities and access (15–20%)

### Manage user identities and authentication
- Describe differences between managed users and personal accounts
- Configure and enforce SAML SSO and 2FA
- Understand SCIM and team synchronization: implementation and key differences
- Choose and configure identity providers
- Explain GitHub's authentication and authorization model

### Manage access and permissions
- Configure organization and repository roles
- Define and manage enterprise teams
- Audit access and permissions
- Manage settings, policies, rulesets, and roles

## D2 Administer GitHub Enterprise environment (10–15%)

### Support GitHub Enterprise users and stakeholders
- Identify issues resolvable by admins vs GitHub Support
- Generate support bundles and diagnostics
- Recommend standards for developer processes
- Define standards for workflows, branching, reviews, and releases

### Manage deployment and licensing
- Describe GitHub Enterprise deployment scenarios (GHEC with EMU, GHEC with Data Residency + EMU, GHEC with personal
  accounts, GHES)
- Explain licensing and billing models
- Monitor license usage and consumption

## D3 Implement secure software development and compliance (25–30%)

### Configure security policies and rulesets
- Define organization and enterprise policies
- Strengthen enterprise security posture and data protection
- Implement audit logging and reporting

### Enable repository security features
- Configure vulnerability alerts, secret scanning, and CodeQL
- Manage Dependabot and security advisories
- Define and implement a security response plan

### Manage API access and integrations
- Configure personal access tokens
- Understand rate limits for PATs and GitHub Apps
- Describe GitHub Apps and OAuth Apps
- Approve or deny app usage based on policy

## D4 Manage GitHub Actions (20–25%)

### Configure workflows and reusable components
- Configure and manage reuse of actions and workflows to the enterprise repository
- Apply organizational policies for GitHub Actions

### Manage runners
- Manage runner groups and administer GitHub-hosted vs. self-hosted runner options
- Apply IP allow lists and configure networking (including Azure private networking)
- Monitor and troubleshoot runner performance

### Manage encrypted secrets
- Define scope and access for secrets
- Configure secrets at organization and repository levels
- Integrate third-party vaults

## D5 Monitor and optimize GitHub usage (10–15%)

### Monitor enterprise usage and activity
- Analyze audit logs and API usage
- Distinguish admin responsibilities vs. GitHub Support and generate diagnostics
- Evaluate enterprise usage patterns to identify adoption, activity, and underutilized features

### Optimize cost and performance
- Interpret usage reports for metered products
- Recommend strategies for license and resource optimization

## Official study resources named by the guide

Microsoft Learn learning paths "GitHub Administration Part 1 of 2" and "Part 2 of 2"; modules: Support GitHub
Enterprise for users and key stakeholders; Manage user identities and GitHub authentication; Describe how GitHub is
deployed, distributed, and licensed; Manage access and permissions based on membership; Enable secure software
development and ensure compliance; Manage GitHub Actions. Product documentation: docs.github.com (Enterprise Cloud and
Enterprise Server admin docs).

## Notes for writers

- The domains name both **GitHub Enterprise Cloud (GHEC)** and **GitHub Enterprise Server (GHES)**. Say which one a
  feature belongs to whenever it differs (for example support bundles and the Management Console are GHES; Enterprise
  Managed Users and data residency on GHE.com are GHEC).
- Product names to use: GitHub Enterprise Cloud, GitHub Enterprise Server, Enterprise Managed Users (EMU), GHE.com
  (GHEC with data residency), GitHub Advanced Security split into GitHub Secret Protection and GitHub Code Security,
  security configurations, rulesets, enterprise teams, custom organization roles, custom repository roles, fine-grained
  personal access tokens, GitHub Apps, OAuth apps, larger runners, Azure private networking for GitHub-hosted runners,
  Actions Runner Controller, cost centers and budgets, the enhanced billing platform. Menus and plan limits move:
  say "check the current documentation" for menu paths, prices and limits.
- Practice is possible in a free personal account and a free organization for many objectives; enterprise-only
  features (enterprise policies, EMU, SAML at enterprise level, audit log streaming, enterprise teams, custom
  organization roles, Azure private networking) need GitHub Enterprise Cloud, which offers a free trial; GHES-only
  tasks (support bundles, the Management Console, `ghe-` commands) need a server instance and are shown, not practised.
