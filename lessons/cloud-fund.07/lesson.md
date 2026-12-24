# Free tiers and safe practice: AWS, Azure and Google Cloud accounts, budgets and clean-up

A learner creates a virtual machine to practise, finishes the exercise, closes the laptop and forgets about it. A month later there is a bill. This is the most common way people lose money while learning cloud, and it is easy to avoid. All three big providers offer free credits and free products for new accounts, and a few simple habits keep your practice free.

The details below were correct in December 2026. Free offers change often, so always read each provider's free page before you sign up.

## The free offers

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Credit | US$100 at sign-up, plus up to US$100 more for completing activities | US$200 | US$300 |
| How long | Up to 6 months, or until the credits are used | 30 days | 90 days |
| After that | Upgrade to a paid plan, or the account closes | Move to pay-as-you-go to keep going | Upgrade to a paid account to keep going |
| Free beyond credit | Some services stay always free | Some popular services free for 12 months, plus always-free services | Free Tier products with monthly limits |

### AWS

Accounts created since 15 July 2025 start on a **Free plan**. You get US$100 in credits when you sign up and can earn up to US$100 more by completing activities, such as trying certain services. The Free plan lasts up to six months or until the credits are used. Then you choose to upgrade to a paid plan, or the account closes. Some services also have always-free usage.

### Microsoft Azure

An **Azure free account** gives US$200 credit to use within 30 days, some popular services free for 12 months, and a list of services that are always free up to a limit. To continue after the credit period, you move to **pay-as-you-go**.

### Google Cloud

New customers get a **free trial** with US$300 credit for 90 days. Separately, **Free Tier** products stay free within monthly limits, for example one small e2-micro virtual machine in some US regions.

## Two kinds of free

Credits are money you can spend on many services, but they end after a set time or when they are used up, and a large machine uses them quickly. Always-free products cover only a listed set of services and stay free only within their limits; use more and you pay the normal price for the extra. Read the limits for anything you plan to use, and pick small sizes for practice.

## What you need to sign up

All three ask for a phone number and a payment card for identity checks, even for free use. As soon as the account exists, turn on **multi-factor authentication (MFA)** for the account owner. A stolen password on an account with a card attached can be expensive. Use an email address you check often, because budget alerts and security notices go there.

## Budgets and alerts

Each provider lets you set a **budget** and send alerts when spending, or forecast spending, crosses a threshold:

- **AWS Budgets**
- **Microsoft Cost Management** budgets
- **Google Cloud Billing** budgets

A common pattern is alerts at 50, 80 and 100 percent of a small monthly amount. Remember what a budget alert is: a smoke alarm, not a sprinkler. It tells you about spending; it does not stop it. Stopping resources is still your job.

## The clean-up habit

Put everything for one exercise into one container, and delete the container at the end:

| Provider | Container for one exercise | How to clean up |
|---|---|---|
| AWS | A tag on every resource, or a CloudFormation stack | Delete the stack, or find and delete the tagged resources |
| Microsoft Azure | A resource group | Delete the resource group |
| Google Cloud | A project | Shut down the project |

Also know that **stopped is not deleted**. A stopped virtual machine stops charging for compute, but its disks, snapshots and any reserved public IP addresses can still cost money.

## A worked example

Meera wants to practise creating a web server on Azure.

1. She creates a resource group called `rg-practice-web`.
2. She creates a virtual machine, its disk, network and public IP address inside that group.
3. She already set a budget with alerts at 50, 80 and 100 percent of a small amount.
4. When she finishes, she deletes `rg-practice-web`. Everything inside it is deleted together.
5. The next day she checks the cost view to confirm nothing is still running.

## Try it

1. Open the free offer page for one provider and read what it includes today.
2. If you already have an account, open its billing or cost section and find where budgets are created.
3. Create a budget for a small amount with alerts at 50, 80 and 100 percent, sent to your email.
4. Turn on MFA for your sign-in if it is not on already.
5. A budget costs nothing to keep; if you don't want it, delete it in the same page.

## Common mistakes

- Assuming "free" means nothing can ever be charged.
- Thinking a budget alert will stop spending.
- Stopping a virtual machine and forgetting its disk and IP address.
- Creating practice resources in many places, which makes them hard to find and delete.
- Skipping MFA on a new account.

## Key terms

- **Credit**: an amount of money the provider gives you to spend on its services.
- **Free Tier or always-free**: products that stay free within set limits.
- **Pay-as-you-go**: paying for what you use after free credits end.
- **Budget alert**: a message when spending crosses a threshold you set.
- **Resource group**: an Azure container whose contents are deleted with it.
- **Project**: the Google Cloud container that resources belong to.
- **MFA**: multi-factor authentication, a second proof of identity at sign-in.
