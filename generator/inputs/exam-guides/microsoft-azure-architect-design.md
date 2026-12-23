# Microsoft Azure Solutions Architect Expert (AZ-305): exam guide

Source: Microsoft Learn, "Study guide for Exam AZ-305: Designing Microsoft Azure Infrastructure Solutions"
(learn.microsoft.com/credentials/certifications/resources/study-guides/az-305, page updated 30 Nov 2026), the exam
page (learn.microsoft.com/credentials/certifications/exams/az-305, updated 5 Nov 2026) and the certification page
"Microsoft Certified: Azure Solutions Architect Expert" (learn.microsoft.com/credentials/certifications/azure-solutions-architect,
updated 5 Nov 2026). Read on 23 Dec 2026. The functional groups, weights and skills below are transcribed from the
study guide's "Skills measured as of April 17, 2026". Exam facts change, so lessons tell learners to check them on
the exam page.

**Exam facts (23 Dec 2026):** expert level. Passing score 700 (scaled, 1 to 1,000). The certification is
**Microsoft Certified: Azure Solutions Architect Expert**; it needs one exam, AZ-305, plus the prerequisite
certification **Microsoft Certified: Azure Administrator Associate** (AZ-104). The exam can include case studies
and other item types; most questions cover generally available (GA) features, and commonly used Preview features
may appear. Retirement date: none. Languages: English, Japanese, Chinese (Simplified), Korean, German, French,
Spanish, Portuguese (Brazil), Chinese (Traditional), Italian; localized versions are updated about eight weeks
after English, and 30 extra minutes can be requested when the exam isn't in your language. Price depends on the
country where it is taken. A free Practice Assessment is available (AI Skills Navigator, aka.ms/AZ305-PA) and an
exam sandbox demonstrates the interface. Expert certifications expire after one year and are renewed free with an
online assessment on Microsoft Learn. Instructor-led course: AZ-305T00 "Design Microsoft Azure Infrastructure
Solutions".

**What changed on 17 April 2026:** the change log lists only the audience profile as changed ("Minor"); the four
functional groups and their weights are as before. Products have moved on since the previous outline, so lessons
teach the current names and retirements (see `generator/inputs/research/microsoft-azure-architect-design.md`).

**Audience profile:** an Azure solutions architect with subject matter expertise in designing cloud and hybrid
solutions that run on Azure, including compute, network, storage, monitoring and security. Responsibilities include
advising stakeholders and translating business requirements into designs for Azure solutions that align with the
Azure Well-Architected Framework and the Cloud Adoption Framework for Azure. Implements solutions by partnering
with developers, administrators, security engineers and data engineers. Has advanced experience and knowledge of IT
operations, including networking, virtualization, identity, security, business continuity, disaster recovery, data
platforms and governance, and manages how decisions in each area affect an overall solution; has experience with
Azure administration, Azure development and DevOps processes.

## Skills at a glance

| Tag | Functional group | Weight |
|---|---|---|
| D1 | Design identity, governance, and monitoring solutions | 25–30% |
| D2 | Design data storage solutions | 20–25% |
| D3 | Design business continuity solutions | 15–20% |
| D4 | Design infrastructure solutions | 30–35% |

## D1 Design identity, governance, and monitoring solutions (25–30%)

### Design solutions for logging and monitoring
- Recommend a logging solution
- Recommend a solution for routing logs
- Recommend a monitoring solution

### Design authentication and authorization solutions
- Recommend an authentication solution
- Recommend an identity management solution
- Recommend a solution for authorizing access to Azure resources
- Recommend a solution for authorizing access to on-premises resources
- Recommend a solution to manage secrets, certificates, and keys

### Design governance
- Recommend a structure for management groups, subscriptions, and resource groups, and a strategy for resource tagging
- Recommend a solution for managing compliance
- Recommend a solution for identity governance

## D2 Design data storage solutions (20–25%)

### Design data storage solutions for relational data
- Recommend a solution for storing relational data
- Recommend a database service tier and compute tier
- Recommend a solution for database scalability
- Recommend a solution for data protection

### Design data storage solutions for semi-structured and unstructured data
- Recommend a solution for storing semi-structured data
- Recommend a solution for storing unstructured data
- Recommend a data storage solution to balance features, performance, and costs
- Recommend a data solution for protection and durability

### Design data integration
- Recommend a solution for data integration
- Recommend a solution for data analysis

## D3 Design business continuity solutions (15–20%)

### Design solutions for backup and disaster recovery
- Recommend a recovery solution for Azure and hybrid workloads that meets recovery objectives
- Recommend a backup and recovery solution for compute
- Recommend a backup and recovery solution for databases
- Recommend a backup and recovery solution for unstructured data

### Design for high availability
- Recommend a high availability solution for compute
- Recommend a high availability solution for relational data
- Recommend a high availability solution for semi-structured and unstructured data

## D4 Design infrastructure solutions (30–35%)

### Design compute solutions
- Specify components of a compute solution based on workload requirements
- Recommend a virtual machine-based solution
- Recommend a container-based solution
- Recommend a serverless-based solution
- Recommend a compute solution for batch processing

### Design an application architecture
- Recommend a messaging architecture
- Recommend an event-driven architecture
- Recommend a solution for API integration
- Recommend a caching solution for applications
- Recommend an application configuration management solution
- Recommend an automated deployment solution for applications

### Design migrations
- Evaluate a migration solution that leverages the Microsoft Cloud Adoption Framework for Azure
- Evaluate on-premises servers, data, and applications for migration
- Recommend a solution for migrating workloads to infrastructure as a service (IaaS) and platform as a service (PaaS)
- Recommend a solution for migrating databases
- Recommend a solution for migrating unstructured data

### Design network solutions
- Recommend a connectivity solution that connects Azure resources to the internet
- Recommend a connectivity solution that connects Azure resources to on-premises networks
- Recommend a solution to optimize network performance
- Recommend a solution to optimize network security
- Recommend a load-balancing and routing solution
