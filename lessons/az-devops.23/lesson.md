# Microsoft Defender for Cloud DevOps security: connecting Azure DevOps and GitHub

Your company has three Azure DevOps organizations and two GitHub organizations. Each one has its own scanning results, and the security team asks a simple question: which repositories have exposed secrets right now, and which of them build code that is running in production? Answering that by opening every repository doesn't scale. DevOps security in **Microsoft Defender for Cloud** gives you one place to answer it.

## What DevOps security adds

Defender for Cloud is Microsoft's cloud security posture and workload protection service. Its DevOps security feature extends it from cloud resources to the places where code is written and built.

- **One inventory.** Connectors for **Azure DevOps**, **GitHub** and **GitLab** list your organizations, projects and repositories in one view, with their security coverage.
- **Findings in one place.** Code, secret and dependency findings from GitHub Advanced Security and GitHub Advanced Security for Azure DevOps appear next to infrastructure-as-code (IaC) misconfigurations, grouped by severity.
- **Posture recommendations.** Defender for Cloud checks how the DevOps platforms themselves are configured and recommends fixes, for example turning on secret scanning or adding branch protection.
- **Code to cloud.** With the paid Defender CSPM plan and the Microsoft Security DevOps extension (Azure DevOps) or action (GitHub) in the pipeline, it can link a container image running in Azure back to the repository and pipeline that built it.

Defender for Cloud doesn't replace your scanners: it collects their results and adds context.

## How the connection works

A connector is an Azure resource (type `Microsoft.Security/securityConnectors`) that lives in a subscription and resource group you choose. When you create it, you authorize Defender for Cloud to read your DevOps platform, and you choose the scope: all existing organizations, or all existing and future ones.

The portal path is the same for each platform:

1. **Microsoft Defender for Cloud > Environment settings > Add environment**, then **Azure DevOps** or **GitHub**.
2. Enter a connector name, subscription, resource group and region.
3. **Authorize** the connection and pick the organizations to include.
4. **Create**. Resources can take a few hours to appear in the inventory.

### What each side needs

| Where | Permission needed |
|---|---|
| Azure subscription | Contributor or Security Admin, to create the connector |
| Azure DevOps | Project Collection Administrator with a **Basic** access level (Stakeholder is not enough), and **Third-party application access via OAuth** turned on in Organization settings > Policies |
| GitHub | An organization owner, who installs the GitHub app the connector asks for |
| Viewing findings | Security Reader on the subscription is enough |

Actions taken through the connector are recorded against the identity that authorized it. Many teams use a dedicated service account for that step, so the connection doesn't break when one person leaves.

Support is limited to Azure DevOps Services, GitHub Enterprise Cloud and GitLab SaaS, in a set of Azure regions. Check the current documentation for the supported regions and platforms before you plan the rollout.

## What it costs

| Capability | Foundational CSPM (free) | Defender CSPM (paid) |
|---|---|---|
| DevOps inventory | Yes | Yes |
| DevOps posture recommendations | Yes | Yes |
| Code, secret, dependency and IaC findings | Yes | Yes |
| Pull request annotations (Azure DevOps, IaC findings) | No | Yes |
| Code-to-cloud mapping | No | Yes |
| Attack path analysis | No | Yes |

The findings still have to come from a scanner: GitHub Advanced Security, GitHub Advanced Security for Azure DevOps, the Microsoft Security DevOps extension or action, or Defender for Cloud's agentless code scanning, which needs no pipeline change and is in preview; check its current status. For Defender CSPM prices, check the current pricing page.

## Worked example: code to cloud

A team keeps an API in an Azure DevOps repository. Azure Pipelines, with the Microsoft Security DevOps extension, builds a container image, pushes it to Azure Container Registry, and the image runs in Azure Kubernetes Service.

With the Azure DevOps connector and Defender CSPM turned on, Defender for Cloud records which pipeline built which image. When it finds a critical vulnerability in the running container, the finding shows the repository behind it. An attack path can then show that the vulnerable container is exposed to the internet and can reach a database.

The security team sees the risk in the posture view and sets priorities. The developer sees which repository the finding traces back to and fixes it in the code, not in the running cluster. Infrastructure-as-code misconfigurations in that repository also appear as annotations on their pull requests. Security watches posture; developers fix in their pull requests.

## Try it

You need an Azure subscription and an Azure DevOps organization where you are a Project Collection Administrator.

1. In Azure DevOps, open **Organization settings > Policies** and check that **Third-party application access via OAuth** is on.
2. In the Azure portal, open **Microsoft Defender for Cloud > Environment settings > Add environment > Azure DevOps**.
3. Name the connector `devops-connector`, choose a new resource group `rg-devops-security`, a supported region, and select **Next**.
4. Select **Authorize**, sign in, choose your organization, then **Create**.
5. After a few hours, open **DevOps security** in Defender for Cloud and look at the inventory and recommendations.
6. Clean up: delete the connector from **Environment settings**, delete the `rg-devops-security` resource group, and turn the OAuth policy off again if you turned it on only for this test.

## Exam tips

- Connecting Azure DevOps needs Project Collection Administrator with Basic access, and third-party application access via OAuth turned on.
- Connecting GitHub needs an organization owner to install the app.
- Pull request annotations (Azure DevOps, for IaC findings), code-to-cloud mapping and attack paths need the paid Defender CSPM plan; inventory, recommendations and findings work with foundational CSPM.
- Exposed-secret and dependency findings come from GitHub Advanced Security or GitHub Advanced Security for Azure DevOps; Defender for Cloud shows them in one place.
- Security Reader is enough to view DevOps findings.

## Key terms

- **Connector**: the Azure resource that links Defender for Cloud to a DevOps platform.
- **Foundational CSPM**: the free posture tier of Defender for Cloud.
- **Defender CSPM**: the paid posture plan with attack paths, code-to-cloud mapping and pull request annotations.
- **Code-to-cloud mapping**: tracing a running workload back to the repository and pipeline that built it.
- **Attack path**: a chain of weaknesses that an attacker could follow to reach a sensitive resource.
