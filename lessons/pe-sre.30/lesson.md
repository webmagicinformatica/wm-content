# FinOps for platform teams: cost visibility, showback and unit costs

The cloud bill arrives and it is higher than last month again. Finance asks engineering why. Engineering doesn't know which team, service or environment caused the increase, because half the resources have no labels. Nobody is careless; nobody can see. A platform is in the perfect place to fix that, because it creates most of the resources in the first place.

## What FinOps is

**FinOps** is cloud financial management as a **shared practice** of engineering, finance and product. It is not a cost-cutting project run by finance alone. The FinOps Foundation describes a repeating cycle of three phases:

| Phase | What happens |
|---|---|
| **Inform** | Make costs visible and allocate them to teams, services and products |
| **Optimise** | Find and act on savings: rightsizing, scheduling, commitments |
| **Operate** | Build cost into everyday decisions, budgets and reviews, then go round again |

## Allocation starts with labels

You can't show a team its costs if you can't tell which resources are theirs. The platform should set **labels or tags by default** on everything it creates:

- `team`
- `service`
- `environment`
- `cost-centre`

Set them in templates, IaC modules and Crossplane compositions, and enforce them with policy. For cloud resources created with Terraform, provider-level default tags do this in one place:

```hcl
provider "aws" {
  region = "eu-west-1"

  default_tags {
    tags = {
      team        = "team-orders"
      service     = "orders"
      environment = "prod"
      cost-centre = "cc-1234"
    }
  }
}
```

For shared Kubernetes clusters, **OpenCost**, a CNCF project, allocates cluster costs to namespaces, labels and workloads, so a shared cluster's bill can be split fairly.

## Showback and chargeback

- **Showback**: report each team's costs to them. No money moves.
- **Chargeback**: bill each team's budget internally for what it uses.

Start with **showback**, ideally on each service's page in the portal: monthly cost, a trend line and the main cost drivers. Chargeback needs very accurate allocation and agreement from finance, and it can cause arguments over shared costs; many organisations never need it. Showing every flat its own electricity meter works because nobody is told off, but everyone starts switching off lights.

## Unit economics

A rising bill isn't automatically bad. If usage grows faster than cost, the service is getting more efficient. **Unit costs** make that visible:

- cost per thousand requests;
- cost per customer or per tenant;
- cost per pipeline run or per build minute.

Divide the service's cost by its usage and track the trend. A bill that doubles while requests triple means the cost per request fell: good news that a raw bill would hide.

## Platform levers

The platform team controls defaults that affect every team's bill:

- **Rightsizing defaults**: sensible requests and instance sizes in templates, instead of generous guesses.
- **Autoscaling and scale-to-zero** for idle development and test environments.
- **Spot or preemptible capacity** for work that tolerates interruption, such as CI runners and batch jobs.
- **TTLs on preview environments**, so a pull request's environment is deleted automatically when it closes or after a fixed time.
- **Storage and log retention** defaults, because data that is kept forever is paid for forever.

## FOCUS: one shape for billing data

Each cloud and tool exports billing data in its own format, which makes combining them painful. **FOCUS**, the FinOps Open Cost and Usage Specification, defines **common columns** for cost and usage data, so bills from different clouds and SaaS tools can be loaded into one table and compared directly.

## Budgets, alerts and reviews

- Set **budgets and anomaly alerts per team**, so a sudden spike reaches the owning team the same day, not finance at month end.
- Make **cost a field in architecture and design reviews**: "what will this cost at expected load, and per unit?"

## Worked example

A platform adds default labels to every template and module, installs OpenCost on its shared clusters and shows a cost tile on each service's portal page: this month's cost, cost per thousand requests and a three-month trend. One team notices that its test environments cost almost as much as production. The platform adds scale-to-zero overnight for test namespaces and a TTL on preview environments. The next month, the team's tile shows the drop, and no one had to send an angry email.

## Try it

1. Pick one service and find its cost for last month, using your cloud's cost tools filtered by tag or label.
2. Find a usage number for the same month, such as requests or active customers.
3. Divide cost by usage to get a unit cost.
4. List which resources had no team tag; those are your first allocation gaps.

## Common mistakes

- Treating FinOps as finance's job alone.
- Leaving tagging to each team instead of setting it by default.
- Jumping to chargeback before allocation is accurate.
- Judging services by total cost instead of unit cost.
- Keeping preview environments, logs and snapshots forever.

## Key terms

- **FinOps**: cloud financial management as a shared practice of engineering, finance and product.
- **Showback**: reporting costs to the teams that caused them.
- **Chargeback**: billing internal teams for their costs.
- **Unit cost**: cost divided by a measure of usage, such as requests.
- **FOCUS**: the FinOps Open Cost and Usage Specification, common columns for billing data.
- **OpenCost**: a CNCF project that allocates Kubernetes costs.
