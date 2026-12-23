# Azure Advisor: recommendations for cost, security, reliability, performance and operations

A company has run on Azure for a year. Some VMs sit almost idle, a production database has no zone redundancy, a storage account has no soft delete, and nobody has bought reservations for machines that run all day. None of this is broken, but all of it could be better. **Azure Advisor** finds these issues and tells you what to do about them.

## What Azure Advisor is

**Azure Advisor** is a **free** service that **analyses your Azure resources** and their usage, and gives you **personalised recommendations** based on best practices. It's like a consultant who reviews your subscriptions every day and leaves you a to-do list.

## The five categories

Advisor groups its recommendations into **five categories**:

| Category | Helps you | Example recommendation |
|---|---|---|
| **Reliability** | Keep business-critical apps running | Use availability zones; enable backup for VMs |
| **Security** | Detect threats and vulnerabilities (from **Microsoft Defender for Cloud**) | Enable MFA; restrict network access to storage |
| **Performance** | Improve the speed and responsiveness of apps | Upgrade a database tier that's at its limit |
| **Cost** | Reduce and optimise overall Azure spending | **Right-size** or **shut down** underused VMs; buy **reservations** |
| **Operational excellence** | Improve process and workflow efficiency, manageability and deployment practices | Create Service Health alerts; follow tagging best practice |

The five categories match the pillars of the **Azure Well-Architected Framework**, Microsoft's guidance for designing good workloads.

## Advisor score

The **Advisor score** shows, as a percentage, how well you follow the best practices, **overall** and **per category**. Fixing recommendations raises the score. It's a quick way to track progress over time and to see which category needs the most attention.

## Working with recommendations

Each recommendation shows the **impact** (high, medium or low), the **affected resources** and the **steps to fix** it. For each one you can:

- **Act** on it, often with a quick-fix button or a link to the right page.
- **Postpone** it for a while, or **dismiss** it if it doesn't apply.
- **Set alerts** so you're notified when new recommendations appear.
- **Download** recommendations as a PDF or CSV report to share.
- **Configure** Advisor, for example the CPU threshold it uses to call a VM underused.

## Advisor and other tools

- **Microsoft Defender for Cloud** provides the **security** recommendations that appear in Advisor, and has its own **secure score**.
- **Microsoft Cost Management** shows Advisor's **cost** recommendations next to your spending.
- **Azure Policy** enforces rules; Advisor only **recommends**, it never changes anything on its own.

## A worked example

1. The company opens **Advisor** and sees an overall score of 62%.
2. **Cost**: Advisor finds six VMs averaging under 5% CPU and suggests resizing them; it also suggests a reservation for the always-on web servers.
3. **Reliability**: it recommends zone-redundant storage for the production database's backups.
4. **Operational excellence**: it suggests creating **Service Health** alerts.
5. The team acts on the high-impact items first, postpones two, and sets an alert for new cost recommendations. The score rises.

## Try it

1. In the Azure portal, search for **Advisor**.
2. Open the **Overview** and look at your **Advisor score** and the five category tiles.
3. Open one recommendation and read its impact and steps. In a new subscription there may be none yet.

## Exam tips

- **Azure Advisor** = **free**, **personalised** best-practice recommendations.
- **Five categories**: **reliability, security, performance, cost, operational excellence**.
- Advisor **recommends**; it doesn't enforce (that's **Azure Policy**).

## Key terms

- **Recommendation**: a suggested change, with impact and steps.
- **Advisor score**: a percentage showing how well you follow best practices.
- **Well-Architected Framework**: Microsoft's guidance for high-quality workloads.
