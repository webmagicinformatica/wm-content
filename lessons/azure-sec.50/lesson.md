# Defender for Cloud plans and multicloud connectors: enabling workload protection and connecting AWS and GCP

Your company runs production in Azure, a data platform in AWS and a few analytics projects in Google Cloud. The security team wants one list of recommendations and one stream of alerts. **Microsoft Defender for Cloud** can give them that, but only if two things are set up: the right **workload protection plans** on each subscription, and **connectors** for the other clouds.

## The workload protection plans

Foundational CSPM is free. Threat protection comes from paid **Cloud Workload Protection (CWP)** plans, each for one kind of resource:

| Plan | What it protects |
|---|---|
| Defender for Servers (Plan 1, Plan 2) | Azure VMs, Azure Arc-enabled servers, AWS EC2 and GCP VMs |
| Defender for App Service | App Service apps |
| Defender for Databases | Azure SQL, SQL servers on machines, open-source relational databases, Azure Cosmos DB |
| Defender for Storage | Storage accounts |
| Defender for Containers | AKS, Amazon EKS, GKE, registries and images |
| Defender for Key Vault | Key vaults |
| Defender for Resource Manager | The Azure management layer |
| Defender for APIs | APIs published through API Management |
| Defender for AI Services | Azure AI and Foundry workloads |

Plans are switched on in the Azure portal under **Defender for Cloud > Environment settings > (subscription) > Defender plans**, or in the Defender portal's cloud settings. Most are enabled **per subscription**, and some can also be enabled or excluded **per resource** (for example Defender for Storage per account; Defender for Servers Plan 1 can be enabled per machine, while Plan 2 is enabled per subscription and can only be disabled per machine). Each plan has its own price; check the current pricing page or the cost calculator first.

### Defender for Resource Manager

This plan watches **resource management operations**, whether they come from the portal, REST APIs, the Azure CLI or other clients. It raises alerts for suspicious operations, such as operations from malicious IP addresses, disabling antimalware, or suspicious scripts run through VM extensions, for the use of exploitation toolkits, and for lateral movement from the management layer to the data plane.

## Environment settings

**Environment settings** shows your management groups, subscriptions and connectors in one tree. Useful settings:

- **Management group inheritance**: security policies assigned to a management group apply to every subscription under it. To enable a plan across many subscriptions, assign the built-in Azure Policy definitions that enable Defender plans at the management group.
- **Settings & monitoring** (formerly auto-provisioning): which components each plan deploys, such as Defender for Endpoint, vulnerability assessment, the Azure Arc agent and the Defender sensor for containers. Defender assigns **DeployIfNotExists** policies so new resources get them too.
- **Workflow automation**: runs a Logic App when a recommendation, alert or regulatory compliance assessment changes.
- **Email notifications**: who gets alert emails (for example the subscription Owner role) and from which severity.
- **Continuous export**: streams recommendations, alerts and secure score to a Log Analytics workspace or Azure Event Hubs.

## Connecting AWS

Go to **Defender for Cloud > Environment settings > Add environment > Amazon Web Services**.

1. Choose **Single account** or **Management account**. A management account connector auto-provisions connectors for member accounts, including new ones. Use the real management account; delegated administrator accounts aren't supported.
2. Pick the AWS regions, the Azure subscription, resource group and location for the security connector, and a scan interval (4, 6, 12 or 24 hours).
3. Select plans: Defender CSPM, Defender for Servers, Defender for Containers, and the database plans (Defender for SQL on EC2, open-source databases on RDS).
4. Choose **Default access** or **Least privilege access**, then deploy the generated **CloudFormation** template (a StackSet for an organization) or Terraform. It creates IAM roles that Defender for Cloud assumes through federated trust, so no long-lived keys are stored.

Servers in AWS need **Azure Arc** (auto-provisioning recommended) and the AWS SSM Agent. When you add a plan later, update the CloudFormation stack.

## Connecting GCP

Go to **Add environment > Google Cloud Platform**, choose a **single project** or an **organization** (with optional excluded projects or folders), select plans, and run the generated **gcloud script** in Cloud Shell. The script creates a **workload identity pool and providers**, **service accounts** and policy bindings, so Defender for Cloud uses **workload identity federation** instead of stored keys.

Check **Connectivity status** in Environment settings for either connector.

## Hybrid and DevOps

- **On-premises and other servers**: onboard them with **Azure Arc**, then Defender for Servers covers them like Azure VMs.
- **DevOps security**: connect **GitHub**, **Azure DevOps** and **GitLab** from the same Add environment menu, to see code and pipeline findings next to cloud findings.

## Worked example

Fabrikam has eight Azure subscriptions under one management group, an AWS organization and one GCP project.

1. They enable Defender for Servers Plan 2, Defender for Storage, Defender for Key Vault and Defender for Resource Manager on the production subscriptions, and exclude a sandbox storage account.
2. They create an AWS **management account** connector with Defender CSPM and Defender for Servers, and the AWS admin deploys the StackSet. Connectors for twelve member accounts appear automatically.
3. They connect the GCP project with Defender CSPM, run the gcloud script in Cloud Shell, and check that the connectivity status is healthy.
4. They set **continuous export** of alerts to their Log Analytics workspace and add the SOC mailbox to email notifications.

## Try it

1. In a test subscription, open **Environment settings > Defender plans** and review the plans and prices.
2. Turn on **Defender for Resource Manager** and save.
3. If you have an AWS test account, start **Add environment > Amazon Web Services** and review the generated template without deploying it.
4. Clean up: turn the plan back **Off** and delete any connector you created.

## Exam tips

- Threat protection needs the **CWP plan** for that resource type; Foundational CSPM alone gives no alerts.
- AWS: **management account** plus a **CloudFormation** StackSet covers the organization. GCP: a **gcloud script** sets up **workload identity federation**.
- Servers in AWS, GCP and on-premises need **Azure Arc** for Defender for Servers.
- **Defender for Resource Manager** alerts on suspicious management operations, not on traffic to your apps.

## Key terms

- **CWP plan**: a paid Defender plan with threat protection for one resource type.
- **Security connector**: the Azure resource that represents an AWS account, GCP project or DevOps organization.
- **Continuous export**: streaming Defender data to Log Analytics or Event Hubs.
