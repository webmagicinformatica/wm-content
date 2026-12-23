# Final review: cost, resilience, migration and operations (Domains 3 to 5)

Domains 3, 4 and 5 make up half of the exam. Their scenarios usually give you numbers: a bill, a recovery time, a server count, a deadline. The right answer meets **every** number at the lowest cost and effort. Here are seven scenarios and a checklist for exam week.

## Scenario 1: cut a large bill without re-architecting

Steady EC2, Fargate and Lambda use, many gp2 volumes, and high NAT gateway charges from instances reading S3.

- **Answer:** **Compute Savings Plans** for the steady baseline (they cover EC2, Fargate and Lambda); **AWS Compute Optimizer** to rightsize; change **gp2 to gp3** volumes in place; add **S3 and DynamoDB gateway endpoints**, which have no charge, so that traffic stops going through NAT.
- **Trap:** Reserved Instances for one instance family lock you in; Spot for steady production risks interruptions.

## Scenario 2: chargeback for 40 teams

Finance wants each team's cost, including shared clusters, and untagged resources must stop appearing.

- **Answer:** **tag policies** in AWS Organizations to standardise keys, an **SCP** that denies creation without the team tag (`aws:RequestTag`), activated **cost allocation tags**, **cost categories** that map accounts and tags to teams, **split cost allocation data** for shared Amazon ECS and Amazon EKS clusters, and an **AWS Budgets** budget per team.

## Scenario 3: migrate 800 servers in six months

Minimal downtime, a small team, mostly rehost, plus several databases.

- **Answer:** collect **discovery** data, group servers into **waves** by application dependency, rehost with **AWS Transform MGN** (continuous block-level replication, test launches, then a short cutover), and move databases with **AWS DMS** using full load plus **change data capture**.
- **Trap:** rebuilding every server by hand, or snapshots copied once, which means long downtime.

## Scenario 4: RTO 15 minutes, RPO near zero, lowest cost

A web application and a relational database across two Regions.

- **Answer:** **warm standby**: a scaled-down copy running in the second Region, an **Amazon Aurora Global Database** (replication lag typically under a second), and **Amazon Application Recovery Controller** Region switch to run the failover plan.
- **Why not others:** **backup and restore** and **pilot light** can't meet 15 minutes reliably; **multi-site active-active** meets it but costs more than needed.

## Scenario 5: backups that survive ransomware

An attacker with administrator access in a workload account must not be able to delete backups.

- **Answer:** **AWS Backup** copies to a vault in a **separate account**, protected by **Vault Lock in compliance mode**, or a **logically air-gapped vault**; plus **restore testing** to prove the backups work.

## Scenario 6: deploy to 60 accounts in three Regions with guardrails

- **Answer:** **CloudFormation StackSets** with service-managed permissions and **automatic deployment** to organizational units, **CloudFormation Hooks** to block non-compliant resources before they are created, and **cross-account pipelines** that assume deployment roles in each target account, with an approval before production.

## Scenario 7: an SLO with alerts that don't wake people for nothing

- **Answer:** define the **SLO** in **CloudWatch Application Signals** (for example 99.9% of requests under 300 ms), and alert on **error budget burn rate** over a short and a long window, combined in a **composite alarm**, rather than on every CPU spike.

## Exam-week checklist

1. Take both **practice exams** under real timing: 75 questions in 180 minutes.
2. Keep a **gap list**: every wrong or guessed answer, with the reason the right one wins.
3. Review the gap list, not whole sections.
4. Pace at about **2 minutes 24 seconds** per question; flag and move on.
5. Sleep. A rested reader spots constraint words a tired one misses.

## Try it

Pick one scenario above and write the two wrong answers an exam would offer, with the number each one fails.

## Exam tips

- Steady use across compute types: **Compute Savings Plans**.
- Minutes of RTO, seconds of RPO, lowest cost: **warm standby with Aurora Global Database**.
- Backups an admin can't delete: **another account plus Vault Lock compliance mode**.
- Many accounts and Regions: **StackSets with auto-deployment**.

## Key terms

- **Warm standby:** a smaller, always-running copy of production in another Region.
- **Change data capture:** streaming ongoing database changes after a full load.
- **Burn rate:** how fast a service is using its error budget.
