# Lab: Open a free cloud account safely with MFA and a budget alert

## Goal

Set up one practice account on AWS, Microsoft Azure or Google Cloud with three safety nets: multi-factor authentication (MFA) on your sign-in, a small monthly budget that emails you as spending grows, and one place to keep every practice resource so that clean-up is easy.

## Where and cost

- **Where:** your own free account on the cloud you choose, in its web console in your browser.
- **Time:** about 25 minutes, most of it the sign-up.
- **Cost:** nothing. Accounts, MFA, budgets, empty resource groups and empty projects are free.

## Before you start

- A phone number, a credit or debit card (all three providers use them for identity checks) and an authenticator app on your phone, such as Google Authenticator, Microsoft Authenticator or another TOTP app.
- Pick **one** provider for now. You can add the others later; some labs use a specific cloud and say so in their title.

## 1. Read the free offer and create the account

1. Open the provider's free page and read what is included today, because offers change:
   - AWS: aws.amazon.com/free (new accounts get a Free plan with credits for a limited time).
   - Azure: azure.microsoft.com/free (credit for the first 30 days, some services free for 12 months, and always-free services).
   - Google Cloud: cloud.google.com/free (a free trial credit for 90 days, plus Free Tier products).
2. Select the sign-up button and follow the steps. Use a **strong, unique password** that you don't use anywhere else.
3. On AWS, choose the **Free plan** when asked. On Google Cloud, accept the free trial. On Azure, choose the free account.

## 2. Turn on MFA straight away

Do the part for your provider.

4. **AWS:** sign in as the root user, open the account menu (your account name, top right) > **Security credentials**. Under **Multi-factor authentication (MFA)**, select **Assign MFA device**, enter a device name such as `root-phone`, choose **Authenticator app**, scan the QR code with your app and enter two codes in a row. Select **Add MFA**.
5. **Azure:** go to mysignins.microsoft.com/security-info (or your Microsoft account's **Security** page for a personal account) and add **Microsoft Authenticator** or another authenticator app as a sign-in method. If you see a prompt to set up MFA when you first sign in to the Azure portal, follow it.
6. **Google Cloud:** go to myaccount.google.com > **Security** > **2-Step Verification**, turn it on and add an authenticator app.
7. Sign out and sign back in once to check that the code is asked for.

## 3. Create a monthly budget with three alerts

A budget warns you by email. It does **not** stop spending, so it is a warning light, not a brake.

8. **AWS:** in the search bar type `Budgets` and open **AWS Budgets** > **Create budget**. Choose **Customize (advanced)** > **Cost budget**. Name: `cloudfund-budget`, Period: **Monthly**, Budgeted amount: `5`. Select **Next**, then **Add an alert threshold** three times: `50`, `80` and `100` (% of budgeted amount, **Actual**), each with your email. Select **Next** and **Create budget**.
9. **Azure:** in the search bar type `Budgets` and open **Budgets** (part of Cost Management). Check the **Scope** is your subscription, select **+ Add**. Name: `cloudfund-budget`, Reset period: **Monthly**, Amount: `5`. Select **Next**, add three alert conditions of type **Actual** at `50`, `80` and `100` percent, add your email, then **Create**.
10. **Google Cloud:** open the navigation menu > **Billing** > **Budgets & alerts** > **Create budget**. Name: `cloudfund-budget`, scope: all projects. Amount: **Specified amount** `5`. Under **Actions**, the default thresholds are 50%, 90% and 100%: change the 90% threshold to `80%`, so you have `50%`, `80%` and `100%` of **Actual** spend, and keep **Email alerts to billing admins and users** ticked. Select **Finish**.

The amount is in your billing currency. Pick a small number you would notice.

## 4. Create your practice container

11. **Azure:** search `Resource groups` > **+ Create**. Resource group: `rg-cloudfund`, Region: one near you. **Review + create** > **Create**.
12. **Google Cloud:** in the project picker at the top select **New project**. Project name: `cloudfund-labs-<initials>` (for example `cloudfund-labs-ak`). Link it to your trial billing account and select **Create**.
13. **AWS:** AWS has no folder-like container in a single account, so decide on a tag instead: every resource you create in these labs gets the tag `project` = `cloudfund`. Write it down. Later you can find everything with **AWS Resource Explorer** (type `Resource Explorer` in the search bar), searching for `tag:project=cloudfund`. It searches the Region you're in, so switch Region if you created resources elsewhere.

## Check your work

- Signing in asks for your MFA code.
- Your budget is listed with three email alerts at 50%, 80% and 100%.
- Your practice container is ready: the resource group `rg-cloudfund`, the project `cloudfund-labs-<initials>`, or your written tag plan `project=cloudfund` on AWS.

## Clean up

Keep the account, the budget and the empty container for the next labs: none of them costs anything. If you ever stop using the cloud, delete the container first (the resource group or the project), then close the account from its account or billing settings.
