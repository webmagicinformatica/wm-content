# Lab: Review a workload with the AWS Well-Architected Tool

**Goal:** define a workload in the AWS Well-Architected Tool, answer a few review questions, read the improvement plan, and save a milestone, so the six pillars become something you've used rather than a list.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. The Well-Architected Tool is free.

**Before you start:** sign in as your admin identity from the first lab (not root). Imagine a small web shop: one website, a database of orders, and a payment provider.

## 1. Define the workload

1. In the console search bar, type `Well-Architected` and open **AWS Well-Architected Tool**.
2. Choose **Define workload** (or **Workloads**, then **Define workload**).
3. Fill in:
   - Name: `clf-lab-shop`
   - Description: `Small web shop for the review lab`
   - Environment: **Pre-production**
   - Review owner: your name or email address
   - Regions: **AWS Regions**, then `us-east-1`
4. Choose **Next**. On **Apply profile**, choose **Next** without selecting one. On the lens page, keep **AWS Well-Architected Framework** selected, then choose **Define workload**.

The workload page opens with the overview and a **Start reviewing** button.

## 2. Answer Operational Excellence questions

1. Choose **Start reviewing**, then **AWS Well-Architected Framework**.
2. The first pillar is **Operational Excellence**. Read the first question (about how you decide your priorities).
3. Tick the choices that are honestly true for your imagined shop. If none apply, tick **None of these**.
4. Choose the **Info** link next to one choice and read the **Helpful resources** panel on the right.
5. Choose **Next** and answer the second question the same way.

## 3. Answer a Reliability question

1. In the left list of pillars, expand **Reliability** and choose its first question, about how you manage **service quotas and constraints**.
2. Tick what applies. A shop that has never checked its quotas will tick few or none.
3. Choose **Save and exit**.

## 4. Read the improvement plan

1. On the workload page, open the **Improvement plan** tab (or choose the lens, then **Improvement plan**).
2. Read the list of **high-risk issues (HRIs)** and **medium-risk issues (MRIs)**. Each item names the pillar it belongs to.
3. Open one item and read the suggested improvement.

You'll see at least one risk, because unanswered or "None of these" answers are flagged.

## 5. Save a milestone

1. On the workload page, choose **Save milestone**.
2. Milestone name: `first-review`. Choose **Save**.
3. Open the **Milestones** tab and see `first-review` listed with today's date.
4. Back on **Overview**, look at the risk counts per pillar. Pillars you haven't reviewed show as unanswered.

A milestone is a snapshot: later reviews can be compared with it to show progress.

## 6. Think about a trade-off

Write down one trade-off the review made you think about. For example: running the shop's database in two Availability Zones improves **reliability** but raises the monthly bill (**cost optimisation**). Or: adding manual approval to every release improves **security** but slows **operational excellence**. There's no single right answer; the framework asks you to choose knowingly.

## Check your work

- The workload `clf-lab-shop` shows answered questions in Operational Excellence and Reliability.
- The improvement plan lists at least one risk with its pillar.
- The **Milestones** tab shows `first-review`.

## Clean up

1. Open **Workloads**, select `clf-lab-shop`, and choose **Delete**.
2. Type the workload name to confirm and choose **Delete**.

The tool is free, but deleting keeps your account tidy.
