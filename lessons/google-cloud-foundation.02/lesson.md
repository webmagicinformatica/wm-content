# Putting it together: a reference architecture, clean-up and next steps

You've learned the city. This lesson is the map you'll keep using as you explore new neighbourhoods: one reference architecture built from everything in the course, a safe clean-up, the habits that keep cloud work safe, and where to go next.

## A reference architecture

Picture a small online shop, built the way the course taught, layer by layer.

**Organisation and access**

- An **organization** with **folders** for production and non-production, and **organization policies** such as "no service account keys" and "allowed regions".
- **A project per environment**: `shop-dev`, `shop-test`, `shop-prod`, each linked to the billing account with a **budget** and labels.
- **Groups** get IAM roles, not individuals, with **least privilege**; workloads run as their own **service accounts**, with no downloaded keys.

**Network**

- A **custom-mode VPC** with planned subnet ranges, **firewall policies** using secure tags, and SSH only through **IAP**.
- **Cloud NAT** for outbound calls and **Private Google Access** for Google APIs, so no VM needs a public IP.
- A **global external Application Load Balancer** on a static IP, with **Cloud Armor** in front and a **Cloud DNS** record for the shop's domain.

**Compute**

- The web front end and APIs on **Cloud Run**, built by **Cloud Build** and stored in **Artifact Registry**, rolled out with canary traffic splits.
- A background service on **GKE Autopilot**.
- Events flow through **Pub/Sub** and **Eventarc** to small functions.

**Data**

- **Cloud SQL** with **high availability** and backups for orders.
- **Cloud Storage** for images, with **lifecycle rules** that move old files to colder classes.
- **BigQuery** for reporting.

**Operations and security**

- **Cloud Monitoring** dashboards, **uptime checks** and **alerting policies**; **Cloud Logging** with a sink for audit logs.
- **Secret Manager** for passwords and API keys; **Cloud KMS** keys where a customer-managed key is required.
- **Security Command Center** for findings; **VPC Service Controls** around sensitive data.
- **Terraform** for all of it, kept in version control, so every environment is built the same way.

## Clean-up

When you finish the course, remove your lab project so nothing keeps costing money:

```bash
gcloud projects delete $PROJECT_ID
```

- The project is **shut down** at once and deleted for good after **30 days**; you can restore it with `gcloud projects undelete` until then.
- **Check the billing report the next day** to confirm charges have stopped.
- Remove budgets and alert channels you no longer need.

## Habits that keep cloud work safe

- **Labels** on everything, so costs can be traced.
- **Budgets** with alerts on every billing account.
- **Least privilege**, reviewed with the IAM recommender.
- **Infrastructure as code**, so changes are reviewed and repeatable.
- **Regular review of Recommender** suggestions for idle resources and right-sizing.

## Adapting it

You won't need every piece on day one. A small team might start with one project, Cloud Run, Cloud SQL and a budget, then add the load balancer, Cloud Armor and VPC Service Controls as traffic and data grow. Because everything is in Terraform, each addition is a reviewed change rather than a manual one.

## Next steps

- **Cloud Digital Leader**: the business view of Google Cloud.
- **Associate Cloud Engineer**: hands-on deployment and administration, the natural next step after this course.
- Then a professional certification: **Cloud Architect**, **Cloud DevOps Engineer**, **Data Engineer** or **Security Engineer**.
- Practise with free **Google Cloud Skills Boost** labs.

## Keep current

Google Cloud changes every week. Follow the **Google Cloud release notes** and the **Google Cloud blog**, and check the documentation when a screen looks different.

## Try it

1. Sketch the reference architecture for an app you know, layer by layer.
2. Run `gcloud projects list` and make sure no lab projects are left that you don't need.
3. Do the clean-up lab, which lists what's left in your lab project and then deletes it. Check the billing report the next day.

## Key terms

- **Reference architecture**: a proven design you adapt for new projects.
- **Project deletion**: shuts a project down now and deletes it after 30 days.
- **Infrastructure as code**: defining cloud resources in files such as Terraform.
- **Recommender**: Google Cloud's suggestions for cost, security and performance.
