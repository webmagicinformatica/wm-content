# Cloud and AI Security Engineer Associate (SC-500): exam guide

**The course targets SC-500** (same slug as the old AZ-500 course, `microsoft-azure-security-technologies`, retitled
"Cloud and AI Security Engineer (SC-500) Exam Prep").

Sources, read on 24 Dec 2026:
- Microsoft Learn, "Study guide for Exam SC-500: Implementing End-to-End Security Controls for Cloud and AI Workloads"
  (learn.microsoft.com/credentials/certifications/resources/study-guides/sc-500, page updated 30 Nov 2026).
- The certification page "Microsoft Certified: Cloud and AI Security Engineer Associate"
  (learn.microsoft.com/credentials/certifications/cloud-and-ai-security-engineer-associate, updated 24 Nov 2026).
- The retired certification page "Microsoft Certified: Azure Security Engineer Associate"
  (learn.microsoft.com/credentials/certifications/azure-security-engineer, updated 31 Aug 2026).
- Microsoft Skills Hub blog "The AI job boom is here. Are you ready to showcase your skills?" (techcommunity, 2026).

Exam facts change, so lessons tell learners to check them on the exam page.

**What changed:** AZ-500 (Microsoft Certified: Azure Security Engineer Associate), its exam and its renewal
assessment **retired on 31 August 2026**. Earned AZ-500 certifications are not revoked, but a retired certification
can no longer be earned or renewed. The successor is **SC-500 "Implementing End-to-End Security Controls for Cloud and
AI Workloads"**, leading to **Microsoft Certified: Cloud and AI Security Engineer Associate** (beta from May 2026,
generally available from about July 2026; not beta on 24 Dec 2026). SC-500 keeps most of AZ-500 (Entra ID, Key Vault,
governance, storage, SQL, networking, compute, Defender for Cloud, Sentinel) and adds AI security (Purview DSPM for AI,
Copilot Studio agent protection, Microsoft Entra Agent ID, AI gateway in API Management for Microsoft Foundry,
Defender for AI Services, Foundry guardrails, Data and AI security dashboard, agents in the Microsoft 365 admin
center), Microsoft Entra Private Access, Azure Virtual Network Manager, Defender EASM, Machine Configuration and
Microsoft Security Copilot.

## Exam facts

- Exam: SC-500, Implementing End-to-End Security Controls for Cloud and AI Workloads. Level: intermediate (associate).
- 120 minutes; proctored; may include interactive components. Passing score 700 (scaled 1-1,000).
- Languages: English, Japanese, Chinese (Simplified), Chinese (Traditional), Korean, German, French, Italian,
  Portuguese (Brazil), Spanish. 30 extra minutes can be requested if the exam isn't in your language.
- Retake after 24 hours for the first retake; later retakes wait longer (retake policy).
- Practice Assessment on AI Skills Navigator (aka.ms/SC500-PA); exam sandbox (aka.ms/examdemo).
- Associate certifications renew every year with a free online assessment on Microsoft Learn.
- Price depends on the country or region; scheduled through Pearson VUE.
- Most questions cover generally available features; preview features can appear if commonly used.

## Audience profile

A security engineer who protects organizational systems and data across cloud and hybrid environments by implementing
comprehensive security controls that proactively help prevent unauthorized access and mitigate risks; the role spans
identity, network, application, data and compute, and helps ensure that platforms, data, identities and
infrastructure used by AI workloads are securely implemented and monitored. Responsibilities: securing access with
Microsoft Entra ID and Azure Key Vault; enforcing security and regulatory compliance; securing storage, databases and
networking; securing compute; securing AI solutions; managing and monitoring security posture. Works with architects,
administrators, engineers, analysts and developers (Azure, Microsoft 365, identity, information protection, security
operations, DevOps, app development, databases, networks). Needs practical experience administering Azure and hybrid
environments (compute, network, storage), strong familiarity with Microsoft Entra ID, and familiarity with Microsoft
365 administration.

## Skills at a glance

| Tag | Domain | Weight |
|---|---|---|
| D1 | Manage identity, access, and governance | 20–25% |
| D2 | Secure storage, databases, and networking | 25–30% |
| D3 | Secure compute | 20–25% |
| D4 | Manage and monitor security posture | 20–25% |

## D1 Manage identity, access, and governance (20–25%)

### Secure access to resources by using Microsoft Entra ID
- Implement and configure Privileged Identity Management (PIM)
- Implement conditional access policies
- Implement and configure authentication methods, including multifactor authentication (MFA) and passwordless
- Implement and configure identity for applications, including enterprise applications and app registrations
- Manage OAuth permission grants and consent settings
- Implement and configure managed identities for Azure resources

### Secure secrets and keys by using Azure Key Vault
- Deploy Key Vault
- Configure Key Vault settings
- Configure access to Key Vault
- Configure firewall settings on Key Vault
- Manage keys, secrets, and certificates
- Scan for secrets by using Defender Cloud Security Posture Management (Defender CSPM)
- Implement Defender for Key Vault

### Implement governance to enforce security and regulatory compliance
- Implement and configure security controls by using Azure Policy, including built-in and custom policy definitions
- Evaluate regulatory compliance by using Microsoft Defender for Cloud
- Implement and configure security controls in Defender for Cloud, including security standards and recommendations
- Implement resource locks
- Manage Azure built-in role assignments
- Manage custom roles, including Azure roles and Microsoft Entra roles
- Evaluate and remediate overprivileged access assignments by using Azure role-based access control (RBAC)
- Configure security controls for backup protection by using Azure Backup security features
- Implement and configure security controls by using infrastructure as code

## D2 Secure storage, databases, and networking (25–30%)

### Implement security for storage accounts
- Implement and configure security for storage accounts
- Configure Azure Storage firewall rules
- Implement Defender for Storage threat protection configurations
- Manage access to storage, including access policies

### Implement security for databases
- Implement platform-level security configurations in Azure SQL
- Configure database auditing for Azure SQL Database and Azure SQL Managed Instance
- Configure Defender for Databases protection across Azure database services

### Implement security for Azure network services
- Implement and manage network security groups (NSGs) and application security groups (ASGs)
- Implement and configure network access policies by using Azure Virtual Network Manager
- Configure security for an Azure Virtual WAN
- Implement and configure security for virtual private network (VPN) connections
- Implement and configure Microsoft Entra Private Access
- Configure Azure private endpoints to secure access to Azure platform as a service (PaaS) resources
- Configure Azure Private Link services to secure access to network resources
- Implement and configure Azure Firewall
- Evaluate effective security rules by using Azure Network Watcher diagnostics

## D3 Secure compute (20–25%)

### Implement security for AI
- Identify overexposure of data in SharePoint
- Identify risks related to Microsoft Copilot and AI apps by using Microsoft Purview Data Security Posture Management (DSPM)
- Enable and configure real-time protection for Microsoft Copilot Studio agents
- Implement conditional access for Microsoft Entra Agent ID
- Analyze blast radius for security risks related to Entra Agent ID by using Defender XDR
- Manage Entra Agent ID access
- Configure and deploy AI Gateway in Azure API Management for Microsoft Foundry
- Enable Defender for AI Service in Cloud Workload Protection in Defender for Cloud
- Configure guardrails for agent security in Foundry
- Monitor AI security by using the Data and AI security dashboard in Defender for Cloud
- Manage agents in Microsoft 365 admin center

### Implement security for servers and virtual machines (VMs)
- Implement and configure disk encryption
- Plan and implement Azure Bastion
- Enable and enforce use of just-in-time (JIT) VM access
- Extend security controls to hybrid and multicloud servers by using Azure Arc
- Onboard servers to Defender for Servers in Defender for Cloud, including hybrid and multicloud scenarios
- Configure Defender for Servers settings, including vulnerability scanning, and endpoint detection and response (EDR)
- Implement and manage agentless scanning for VMs in Defender for Servers
- Configure security features on a VM, including secure boot, virtual Trusted Platform Module (vTPM), integrity monitoring, and security type
- Enforce security configuration of Azure-managed servers by using Azure Machine Configuration

### Implement security for application platform services
- Detect misconfigurations and runtime risks in container workloads by using Defender for Containers
- Implement and configure security controls for Azure Kubernetes Service (AKS)
- Implement and configure security controls for Azure Container Registry
- Implement and configure security controls for Azure Container Instances and Azure Container Apps
- Implement and configure security controls for Azure Functions, including authentication and network access
- Implement and configure security controls for Azure Logic Apps
- Implement and configure security controls for Azure App Service
- Implement and configure Azure Web Application Firewall
- Implement security policies for back-end API protection by using API Management

## D4 Manage and monitor security posture (20–25%)

### Manage security posture by using Defender for Cloud
- Identify security risks by using Defender CSPM
- Evaluate compliance against security frameworks by using Defender for Cloud
- Enable and configure Defender for Cloud workload protection plans
- Connect hybrid cloud and multicloud environments to Defender for Cloud, including Amazon Web Services (AWS) and Google Cloud Platform (GCP)
- Configure Microsoft Defender Vulnerability Management settings for Azure VMs
- Discover unprotected assets and vulnerabilities by using Microsoft Defender External Attack Surface Management (EASM)

### Implement activity and event collection in Microsoft Sentinel
- Create and connect workspaces in Microsoft Sentinel
- Assign roles in Microsoft Sentinel
- Implement and use content hub solutions
- Configure and use Microsoft data connectors for Azure resources
- Implement and configure syslog and Common Event Format (CEF) event collections
- Implement and configure collection of Windows Security events by using data collection rules, including Windows Event Forwarding (WEF)
- Create custom log tables in the workspace to store ingested data
- Implement automation rules and playbooks in Microsoft Sentinel
- Implement data retention in Microsoft Sentinel data stores
- Query Microsoft Purview Audit in Defender XDR

### Implement Microsoft Security Copilot
- Configure workspaces for Security Copilot
- Manage permissions and roles in Security Copilot
- Enable and configure plugins
- Enable and configure Microsoft agents and Security Store agents

## Current-state notes for writers (Dec 2026; verify on Microsoft Learn before stating details)

- Microsoft Sentinel in the Azure portal retires on **31 March 2027** (extended from 1 July 2026); after that Sentinel
  is used in the Microsoft Defender portal only. Teach the Defender portal as the home of Sentinel; the Azure portal
  path may still be mentioned as "until March 2027".
- Conditional Access for agent identities (Microsoft Entra Agent ID) is in preview; it needs Entra ID P1/P2 and
  Microsoft Agent 365 licensing; risk-based agent policies use Entra ID Protection.
- Real-time (runtime) protection for Copilot Studio agents: Copilot Studio calls an external threat detection
  provider (Microsoft Defender via Defender for Cloud Apps) by webhook before a tool, topic or knowledge action runs;
  a Power Platform admin turns on external threat detection; the Microsoft 365 app connector in Defender for Cloud
  Apps makes alerts and incidents appear in the Defender portal.
- Use current names: Microsoft Entra ID (not Azure AD), Microsoft Foundry (not Azure AI Foundry / Azure AI Studio),
  Azure Monitor Agent (the Log Analytics agent retired 31 Aug 2024), Microsoft Defender for Cloud plans (Defender for
  Servers Plan 1/Plan 2, Defender CSPM), Microsoft Defender Vulnerability Management (Qualys-based VA retired),
  Azure Machine Configuration (formerly Azure Policy guest configuration).
