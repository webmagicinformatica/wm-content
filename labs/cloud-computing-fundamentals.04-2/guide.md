# Lab: Explore regions and run your first commands in a cloud shell

## Goal

Find the regions near you in the console, then open the provider's browser-based shell and run your first two commands: one that lists regions and one that shows who you are signed in as.

## Where and cost

- **Where:** your own free account from the previous lab, in its web console and its browser shell (AWS CloudShell, Azure Cloud Shell or Cloud Shell on Google Cloud).
- **Time:** about 20 minutes.
- **Cost:** nothing. The shells and these read-only commands are free within the shells' normal limits.

## Before you start

Continue in the account you set up in the previous lab, signed in with MFA. Use the same provider's part of each step.

## 1. Find regions in the console

1. **AWS:** at the top right of the AWS Management Console, open the **Region** menu (it shows a name such as *Asia Pacific (Mumbai)*). Look through the list.
2. **Azure:** search `Azure regions`, or open aka.ms/azureregions in a new tab, and look at the map of regions and which ones have availability zones.
3. **Google Cloud:** open cloud.google.com/about/locations in a new tab and look at the regions and their zones.
4. Write down **three regions near you**, and for each one whether it has availability zones (AWS regions all do; Azure shows it per region; Google Cloud lists zones such as `asia-south1-a`).

## 2. Open the browser shell

5. **AWS:** select the **CloudShell** icon (a small terminal symbol) in the top bar, or search `CloudShell`. Wait for the prompt.
6. **Azure:** select the **Cloud Shell** icon in the top bar of the Azure portal. Choose **Bash**. If asked about storage, choose **No storage account required** (an ephemeral session) and your subscription, then **Apply**.
7. **Google Cloud:** select the project `cloudfund-labs-<initials>` in the project picker, then select **Activate Cloud Shell** (the terminal icon at the top right). Select **Continue** or **Authorize** if asked.

The shell is a small Linux machine run by the provider, with the command-line tool already installed and signed in as you.

## 3. List regions from the command line

8. Run the command for your provider:

```bash
# AWS CloudShell
aws ec2 describe-regions --output table
```

```bash
# Azure Cloud Shell (Bash)
az account list-locations --output table
```

```bash
# Cloud Shell on Google Cloud (the Compute Engine API may need enabling: answer y if asked)
gcloud compute regions list
```

You should see a table of region names. On AWS, opt-in regions you haven't enabled appear only if you add `--all-regions`. Find the three regions you wrote down. The names in the command output are the short codes, such as `ap-south-1`, `centralindia` or `asia-south1`.

## 4. See who you are signed in as

9. Run the command for your provider:

```bash
# AWS
aws sts get-caller-identity
```

```bash
# Azure
az account show --query "{Name:name, SubscriptionId:id, TenantId:tenantId}" --output table
```

```bash
# Google Cloud
gcloud config list
```

- AWS prints your **Account** number and the **Arn** of the identity you used (the root user's ARN ends in `:root`).
- Azure prints your subscription **Name**, its **SubscriptionId** and the tenant's **TenantId**.
- Google Cloud prints your **account** (your email) and the current **project**.

10. Notice that the console and the shell show the same account. Both are sending requests to the same provider APIs.

## Check your work

- You have listed regions from the command line and found the three regions you chose.
- You have seen your signed-in identity and your account, subscription or project.

## Clean up

Nothing was created. Close the shell tab or type `exit`. Cloud shells keep a small home directory for you at no charge within their limits; you don't need to delete it. Keep the account, budget and practice container for the next labs.
