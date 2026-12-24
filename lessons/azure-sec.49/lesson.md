# Defender CSPM: cloud security explorer, attack path analysis and risk prioritization

A subscription shows 400 open recommendations. The team can fix perhaps 20 this month. Which 20? A missing tag on a test VM and a critical vulnerability on an internet-facing VM that can read customer data are both "recommendations", but only one of them is a real path to a breach. **Defender CSPM**, the paid posture plan in **Microsoft Defender for Cloud**, adds the context that tells them apart.

## Foundational CSPM and Defender CSPM

| | Foundational CSPM (free) | Defender CSPM (paid) |
|---|---|---|
| Security recommendations, secure score, asset inventory | Yes | Yes |
| Microsoft cloud security benchmark (MCSB) | Yes | Yes |
| Workflow automation, data export | Yes | Yes |
| Cloud security graph, **attack path analysis**, **cloud security explorer** | No | Yes |
| **Risk prioritization**, critical assets protection, internet exposure analysis | No | Yes |
| **Agentless scanning** of VMs (vulnerabilities, secrets) and container images | No | Yes |
| **Data security posture** (sensitive data discovery), **AI security posture** | No | Yes |
| Governance rules, custom recommendations, regulatory compliance assessments | No | Yes |
| Advanced **DevOps security** (code-to-cloud mapping, pull request annotations) | No | Yes |
| Cloud infrastructure entitlement management (CIEM) | No | Yes |

Foundational CSPM is on by default. Defender CSPM is billed per billable resource (VMs, storage accounts, databases and some serverless resources); check the current pricing page.

## The cloud security graph

Defender CSPM builds a **cloud security graph** of your Azure, AWS and GCP environments. Each asset is a node with its context:

- **Exposure**: is it reachable from the internet?
- **Vulnerabilities and misconfigurations**: from agentless scanning and recommendations.
- **Identities and permissions**: which managed identities or roles it has, and what they can reach.
- **Sensitive data**: what sensitive data discovery found in storage accounts and databases.
- **Criticality**: whether you marked it as a critical asset.

Connections between nodes (network reachability, permissions, data access) are the edges.

## Attack path analysis

Attack path analysis searches the graph for paths from an **exposed entry point** to a **target**, usually a critical asset or sensitive data, that an attacker could actually follow. Each path shows:

- The entry point, each step, and the target.
- The **risk factors** on each node.
- The **recommendations** that would break the path, often a single **choke point** that breaks several paths at once.

Find them in the Defender portal under **Exposure Management > Attack surface > Attack paths**, or in the Azure portal under **Defender for Cloud > Attack path analysis**. An empty list can be good news: no exploitable path to your critical assets was found.

## Cloud security explorer

The **cloud security explorer** lets you query the graph yourself. You build a query from conditions on resources and their relationships, or start from a template, for example:

- Internet-exposed VMs with high-severity vulnerabilities.
- Storage accounts with sensitive data that are accessible from the internet.
- Managed identities with permissions on a critical resource.

Use it for proactive risk hunting, and to answer "how many of these do we have?" questions.

## Risk prioritization

With Defender CSPM, each recommendation gets a **risk level**: **Critical**, **High**, **Medium**, **Low** or **Not evaluated**. The engine combines the issue's severity with the resource's context: internet exposure, sensitive data, lateral movement possibilities, whether it's on an attack path, and whether it's a critical asset. Sort recommendations by risk level, not just severity. Without Defender CSPM, the risk columns appear blurred.

**Critical assets protection** lets you mark assets (by built-in or custom rules, for example by tag) as critical, which raises the risk of anything that can reach them.

## Data and DevOps context

- **Sensitive data discovery** scans storage accounts, databases and AWS and GCP stores for sensitive information types, so the graph knows where valuable data lives.
- **DevOps security** connects GitHub, Azure DevOps and GitLab, maps code to the cloud resources it deploys, and annotates pull requests, so a risk can be fixed at its source.

## Worked example

An attack path appears in Contoso's tenant:

1. **Entry point**: `vm-web01` has a public IP, port 443 open to the internet, and a critical remote code execution vulnerability found by agentless scanning.
2. **Step**: the VM has a **managed identity** with the **Storage Blob Data Reader** role on `stcustomers`.
3. **Target**: `stcustomers` holds credit card numbers, found by sensitive data discovery, and is tagged as a critical asset.

The path lists the recommendations that break it. Contoso picks the choke point, **Machines should have vulnerability findings resolved**, patches the VM, and later scopes the identity's role to one container. The path disappears at the next refresh. A cloud security explorer query then finds two more internet-exposed VMs with identities that can read `stcustomers`, and those go to the top of the list.

## Try it

1. Turn on Defender CSPM for a test subscription (it's paid; check the current pricing page) and enable agentless scanning and sensitive data discovery in its settings.
2. After the graph builds (it can take up to a day), open the **cloud security explorer** and run a template query.
3. Open **Recommendations** and sort by **Risk level**.
4. Clean up: set Defender CSPM back to **Off** if you enabled it only for this.

## Exam tips

- Attack paths, cloud security explorer and risk levels need **Defender CSPM**, not Foundational CSPM.
- An attack path runs from an **exposed entry point** to a **sensitive or critical target**; fix the **choke point**.
- Risk prioritization uses **context**: exposure, sensitive data, lateral movement, critical assets.
- Use the **cloud security explorer** to hunt for risky combinations yourself.

## Key terms

- **Cloud security graph**: the map of assets, their context and connections.
- **Choke point**: a node where one fix breaks several attack paths.
- **Critical asset**: a resource you've marked as business-critical.
