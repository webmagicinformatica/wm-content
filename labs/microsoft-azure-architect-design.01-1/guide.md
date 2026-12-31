# Lab: Review a workload with the Well-Architected Framework, Azure Advisor and the pricing calculator

**Goal:** practise the architect's habits the rest of the course builds on: assess a workload against the five Well-Architected pillars, read Azure Advisor's recommendations and score, and price a small design in the Azure pricing calculator.

**Where and cost:** your own Azure subscription and the browser: the Azure portal, Microsoft Learn's Well-Architected Review assessment and the Azure pricing calculator. About 30 minutes. Nothing here costs money.

**Before you start:** sign in to the Azure portal as Owner or Reader of the practice subscription. Sign in to Microsoft Learn with the same or a personal account (the assessment saves your answers to your profile). Watch the lessons on the Well-Architected Framework and the Cloud Adoption Framework in this section.

## 1. Pick a workload to assess

Use this small design throughout (or one from your own work):

> A web shop: an App Service web app in one region, an Azure SQL database, a storage account for product images, Microsoft Entra ID sign-in for staff, and nightly backups. Target: 99.9% availability, recover within 4 hours (RTO) with at most 1 hour of data loss (RPO), and a monthly budget limit.

Write down, before you start, which pillar you think is weakest.

## 2. Run the Well-Architected Review assessment

1. Open Microsoft Learn and search for **Azure Well-Architected Review** (the assessment page). Select **Start** (or **New assessment**) and choose **Azure Well-Architected Review**.
2. Select all five pillars: **Reliability**, **Security**, **Cost Optimization**, **Operational Excellence** and **Performance Efficiency**.
3. Answer the questions for the web shop. Be honest: one region, no load testing, no chaos testing, manual deployments.
4. Finish the assessment and open the results: each pillar has a score and a list of recommendations linked to the guidance.
5. Compare the weakest pillar with your guess. For the web shop, a single region usually scores low on Reliability: the 99.9% target and the 4-hour RTO decide whether a second region (and SQL failover group) is worth its cost.

## 3. Read Azure Advisor for your subscription

1. In the Azure portal, search for **Advisor**.
2. On **Overview**, note the **Advisor score** and the score per category (Cost, Security, Reliability, Operational excellence, Performance). Advisor's categories are the Well-Architected pillars applied to the resources you actually have.
3. Open **Recommendations > Reliability** (or any category with items). Open one recommendation and read **impact**, the affected resources and the action. An empty list is normal on a nearly empty practice subscription.
4. In the Advisor menu, open **Assessments** (if your portal shows it) to see that a Well-Architected assessment can also be tied to a real subscription. You don't need to start one.

## 4. Price the design

1. Open the Azure pricing calculator (search for "Azure pricing calculator"). Set the currency and region you'd use.
2. Add: **App Service** (Linux, Premium v3 P0v3, 1 instance), **Azure SQL Database** (single database, General Purpose serverless, 2 vCores max), **Storage Accounts** (Block Blob, Hot, LRS, 10 GB). Leave the other settings at their defaults.
3. Note the monthly estimate. Then change the storage redundancy to **GZRS** and add a second **App Service** instance: note how much reliability adds.
4. Select **Export** to save the estimate (Excel), or **Save** if you're signed in.

## Check your work

- The assessment shows a score for each of the five pillars and at least three recommendations.
- You can say which Advisor category maps to which pillar.
- You have an estimate for the single-region design and the more reliable one, and you know the difference.

## Clean up

Nothing to delete. The assessment stays in your Learn profile; the estimate is a local file.

## Troubleshooting

- **The assessment doesn't save:** sign in to Microsoft Learn before you start; anonymous assessments are lost when you close the tab.
- **Advisor shows no score:** the score appears once Advisor has evaluated resources; on an empty subscription, wait up to a day after you first deploy something.
- **Prices differ from a colleague's:** the calculator uses the currency, region and offer you selected; agreements and reservations change the price.
