# Lab: Estimate a small web app's monthly cost in the AWS Pricing Calculator

**Goal**: build a monthly estimate for a small web application (two web servers, a load balancer, a database, storage and data transfer), see how a Savings Plan and Multi-AZ change it, find the most expensive line, and write down two ways to lower the total.

**Where and cost**: any web browser, at the public AWS Pricing Calculator. No AWS account is needed and nothing is created anywhere, so it costs nothing. About 30 minutes.

**Before you start**

- Open a note or a sheet of paper with three lines to fill in: the starting monthly total, the total with a Savings Plan, and the total with a Multi-AZ database.
- The calculator's prices change over time and differ by Region, so your numbers will not match anyone else's exactly. That is expected.

## Create an estimate

1. Go to **calculator.aws** and choose **Create estimate**.
2. On **Add service**, keep **Location type: Region** and choose a Region near you, for example **Asia Pacific (Mumbai)**. Use the same Region for every service in this lab.

## Add the web tier

3. In the search box type `Amazon EC2` and choose **Configure** on **Amazon EC2**.
4. Set:
   - Description: `Web servers`
   - Tenancy: **Shared Instances**; Operating system: **Linux**
   - Workload: **Constant usage**; Number of instances: `2`
   - EC2 instance: search for `t3.small` and select it (or a similar small general purpose type)
   - Payment options: **On-Demand**
   - Amazon Elastic Block Store (EBS): **General Purpose SSD (gp3)**, storage amount `20` GB per instance
   - Data transfer: under **Outbound Data Transfer**, choose **Internet**, amount `100` GB per month
5. Read the **Total monthly cost** at the bottom, then choose **Save and add service**.
6. Search for `Elastic Load Balancing`, choose **Configure**, and select **Application Load Balancer**. Description `Load balancer`, Number of Application Load Balancers `1`, and enter small traffic figures: processed bytes `100` GB per month, average new connections `1` per second, average connection duration `5` seconds, average requests `2` per second, average rule evaluations `5` per request. Choose **Save and add service**.

## Add the data tier

7. Search for `Amazon RDS for PostgreSQL` and choose **Configure**. Set:
   - Description: `Database`
   - Nodes: `1`; Instance type: `db.t4g.micro` (or the smallest burstable type offered)
   - Utilization (On-Demand only): `100` %Utilized/Month
   - Deployment option: **Single-AZ**; Pricing model: **OnDemand**
   - Storage: **General Purpose SSD (gp3)**, `20` GB

   Choose **Save and add service**.
8. Search for `Amazon S3` and choose **Configure**. Under **S3 Standard**, set storage to `50` GB per month and leave requests small (for example `10000` PUT and `100000` GET requests). Description `Static files`. Choose **Save and view summary**.
9. Write down the **monthly total** on the **My Estimate** page. This is your starting figure.

## Compare a Savings Plan and Multi-AZ

10. On **My Estimate**, find `Web servers`, choose **Edit** (from the row's actions), and change **Payment options** to **Compute Savings Plans**, Reservation term **1 Year**, Payment option **No upfront**. Choose **Update** (or **Save and view summary**).
11. Write down the new monthly total and the difference. A Compute Savings Plan trades a one-year commitment to a steady amount of compute spend for a lower rate, and it still applies if you later change instance type, size or Region.
12. Edit `Database` and change **Deployment option** to **Multi-AZ**. Save and write down the new total. The database line roughly doubles, because Multi-AZ runs and stores a standby copy in a second Availability Zone.

## Group the services and find the biggest line

13. On **My Estimate**, choose **Create group**, name it `web` and create it. Create a second group named `data`.
14. Select `Web servers` and `Load balancer` and move them to `web` (use the move option in the actions menu). Move `Database` and `Static files` to `data`.
15. Read each group's monthly cost and each service's monthly cost. Note which single line costs the most. In most Regions it is either the two web servers or the Multi-AZ database, but go by what your estimate shows.

## Export or share the estimate

16. Choose **Share**, read the notice, choose **Agree and continue**, then **Copy public link**. Anyone with the link can see the estimate (not change it), so share it only with people who need it.
17. Or choose **Export** and pick **CSV**, **PDF** or **JSON** to save a copy.
18. Below your three totals, write two ways to bring the total down. Ideas to choose from:
    - Use AWS Graviton (Arm) instance types, such as `t4g.small`, for the web servers if the software runs on Arm.
    - Keep Multi-AZ for production only, and run test copies Single-AZ.
    - Put Amazon CloudFront in front of the app so cached files are served from the edge instead of as data transfer from EC2.
    - Right-size: check real CPU use after launch and pick a smaller instance if it stays low.

## Check your work

- Your estimate shows a monthly total for EC2, the load balancer, RDS and S3, with 100 GB of data transfer out.
- You wrote down how much the Compute Savings Plan saved and how much Multi-AZ added.
- The estimate has `web` and `data` groups, and you know which line costs the most.
- You have a shared link or an exported file, and two cost ideas written down.

## Clean up

Nothing to clean up: the calculator creates nothing in any AWS account.
