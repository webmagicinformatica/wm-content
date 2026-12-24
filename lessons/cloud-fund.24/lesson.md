# Keeping cloud costs under control: calculators, budgets, tags and labels, and FinOps habits

A team launches a new service and the first month's cloud bill is three times what anyone expected. Nobody can say which part caused it, because every resource sits in one shared account with no labels. Cloud costs are easy to control once you have a few tools and habits in place: estimate before you build, see where money goes, label everything, act on recommendations, and review regularly.

## Estimate first

Each provider has a free calculator where you describe what you plan to run and see a monthly estimate:

- **AWS Pricing Calculator**
- **Azure pricing calculator**
- **Google Cloud Pricing Calculator**

Add every piece: machines, storage, databases, load balancers and data going out. An estimate is only as good as its inputs, so revisit it once real usage is known. Try another region too: the same setup can cost a different amount there.

## See where the money goes

Cost reports show spending by service, region, account or project, and how it changes over time:

- **AWS Cost Explorer**
- **Microsoft Cost Management** cost analysis
- **Google Cloud Billing** reports

For deeper analysis, all three can **export detailed billing data** to storage or a data warehouse, where you can query it or build dashboards.

## Budgets, alerts and anomaly detection

A **budget** sends alerts when actual or forecast spending crosses thresholds you set. **Anomaly detection** goes further: it learns your normal spending pattern and warns you when something unusual happens, such as a sudden jump in one service.

- **AWS Cost Anomaly Detection**
- **Cost Management anomaly alerts** on Azure
- **Google Cloud Billing anomaly detection**

Remember that alerts tell you about spending; they don't stop it.

## Tags and labels

**Tags** (AWS and Azure) and **labels** (Google Cloud) are key-value pairs you attach to resources, such as:

| Key | Example value |
|---|---|
| `owner` | `team-payments` |
| `environment` | `dev`, `test` or `prod` |
| `project` | `mobile-app` |
| `cost-centre` | `cc-1042` |

With consistent tags, cost reports can be grouped by team or project, so each team sees its own spending. Agree on a small set of required tags, and use policies to enforce them where possible, because resources without tags end up in an "unknown" pile.

## Recommendations

Providers analyse your usage and suggest savings:

- **AWS Trusted Advisor** and **AWS Compute Optimizer**
- **Azure Advisor**
- **Google Cloud Recommender**

Typical suggestions are **rightsizing** (moving to a smaller size because a machine is mostly idle), **deleting idle resources** such as unattached disks and unused IP addresses, and buying commitments for steady usage. Review each suggestion before acting; the tool doesn't know about next month's launch.

## FinOps

**FinOps** is a way of working in which engineering, finance and business teams share responsibility for cloud spending. The FinOps Foundation describes it as a loop of three phases:

1. **Inform**: make costs visible and assign them to teams (reports, tags, budgets).
2. **Optimise**: reduce waste and get better rates (rightsizing, deleting idle resources, commitments).
3. **Operate**: build these into daily habits and decisions, then measure again.

Simple habits that make a big difference:

- **Switch off development environments at night and at weekends**, on a schedule.
- **Delete what you don't need**: old snapshots, test environments, unattached disks.
- **Review the bill every month** with the teams who spend it.

## A worked example

A company has three teams on one cloud.

1. Before a new project, the team builds an estimate in the pricing calculator.
2. Every resource gets `owner`, `environment` and `project` tags, enforced by a policy.
3. Each team has a budget with alerts, and anomaly detection is on for the whole organisation.
4. The cost report, grouped by the `owner` tag, shows the data team spending more than expected. A recommendation shows three oversized machines; they are rightsized.
5. Development machines now stop every evening on a schedule. The monthly review checks the result.

## Try it

1. Open the pricing calculator of one provider.
2. Estimate one small Linux virtual machine running all month, plus 50 GB of disk.
3. Change the region and see whether the estimate changes.
4. The calculator creates nothing, so there is nothing to clean up.

## Common mistakes

- Building first and estimating later.
- Using tags inconsistently, such as `env`, `Environment` and `environment` for the same thing.
- Treating a budget alert as a spending cap.
- Leaving development environments running all night and all weekend.
- Ignoring recommendations, or applying them without thinking.

## Key terms

- **Pricing calculator**: a tool for estimating cost before you build.
- **Cost report**: a view of spending by service, team or time.
- **Anomaly detection**: alerts for unusual changes in spending.
- **Tag or label**: a key-value pair on a resource, used to group costs.
- **Rightsizing**: changing a resource to a size that matches its real use.
- **FinOps**: shared responsibility for cloud spending across engineering, finance and business.
