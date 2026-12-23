# Lab: Prepare your account and send your first prompt in the Bedrock Workbench

**Goal:** Make your AWS account safe for the labs, then send your first prompt to an Amazon Nova model in the Amazon Bedrock console and confirm that AWS CloudShell can see Bedrock.

**Where and cost:** Your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 15 minutes. MFA, AWS Budgets alerts of this kind and CloudShell cost nothing; a few test prompts to Nova 2 Lite cost a fraction of a US cent.

## Before you start

- You need an AWS account and the root user's email and password.
- Have an authenticator app on your phone (for example Google Authenticator or Microsoft Authenticator), or a security key.
- If your account already has MFA on the root user and an admin user, skip to step 2.

## Step 1: Protect the root user and stop using it

1. Sign in to the console as the root user.
2. Open the account menu (your account name, top right) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. Enter a device name such as `root-phone`, choose **Authenticator app**, scan the QR code and type two codes in a row. Choose **Add MFA**.
4. Create an identity for daily work. The simplest choice is **IAM Identity Center**: open it, choose **Enable**, create a user for yourself, and give it the `AdministratorAccess` permission set on this account. (An IAM user with the `AdministratorAccess` policy and its own MFA also works.)
5. Sign out, then sign in again as that admin user. Use this identity for every lab from now on. Never create access keys for the root user.

## Step 2: Create a budget alert

1. In the search bar, type **Billing** and open **Billing and Cost Management**.
2. In the left menu, choose **Budgets**, then **Create budget**.
3. Choose **Customize (advanced)** and **Cost budget**, then **Next**.
4. Fill in:
   - **Budget name:** `bedrock-labs`
   - **Period:** `Monthly`, **Budget renewal type:** `Recurring budget`
   - **Budget amount:** `10` (US dollars)
5. Choose **Next**. Add three alert thresholds, each with **Trigger:** `Actual`, at `50`, `80` and `100` percent of the budgeted amount, and your email address as the recipient.
6. Choose **Next**, then **Create budget**.

A budget sends emails when spend crosses a threshold. It does not stop any resource, so the clean-up step of every lab still matters.

## Step 3: Read a model card in Amazon Bedrock

1. In the top bar, set the Region to **US East (N. Virginia) us-east-1**.
2. Search for **Bedrock** and open **Amazon Bedrock**.
3. Open the **Model catalog**. Filter by provider **Amazon** and choose **Nova 2 Lite**.
4. On the model card, find and write down:
   - the model ID (`amazon.nova-2-lite-v1:0`) and the inference profile IDs, such as `us.amazon.nova-2-lite-v1:0` and `global.amazon.nova-2-lite-v1:0`;
   - the input and output modalities and the context window;
   - two Bedrock features it supports and one it doesn't.

Nova 2 Lite is offered in us-east-1 through cross-Region inference profiles, which is why the labs call it with the `us.` ID. Amazon Nova models work straight away: there is no access request to make.

## Step 4: Send your first prompt in the Workbench

1. From the model card, choose **Open in Workbench** (in some accounts the page is still called **Playground** or **Chat playground**). Check that **Nova 2 Lite** is selected.
2. Type this prompt and send it:

   ```text
   You work at the help desk of Ridgeway Gear, an outdoor-gear shop. A customer asks: "My new hiking boots feel tight at the toes after two walks. Will they stretch, or should I return them?" Reply in three sentences.
   ```

3. Read the answer. Then find the metrics for the run: **input tokens**, **output tokens** and **latency**. Write them down next to your model card notes.

## Step 5: Check Bedrock from AWS CloudShell

1. Choose the **CloudShell** icon in the console's top bar (a small terminal symbol). Wait for the prompt to appear; the first start takes a minute.
2. Confirm who you are:

   ```bash
   aws sts get-caller-identity
   ```

   You should see your account number and an ARN for your admin user or Identity Center role, not `root`.

3. List the Amazon model IDs Bedrock offers in this Region:

   ```bash
   aws bedrock list-foundation-models --region us-east-1 --by-provider amazon --query 'modelSummaries[].modelId' --output text
   ```

   You should see a list that includes `amazon.nova-micro-v1:0`, `amazon.nova-lite-v1:0`, `amazon.nova-2-lite-v1:0` and `amazon.titan-embed-text-v2:0`, among others.

## Check your work

- The root user shows an MFA device under **Security credentials**, and you are signed in as an admin user.
- The `bedrock-labs` budget is listed with three alerts.
- The Workbench answered your Ridgeway Gear prompt and showed input and output token counts and latency.
- CloudShell printed your admin identity and a list of Amazon model IDs.

## Clean up

Nothing to delete: keep the budget, MFA and CloudShell for the rest of the course. The few test prompts cost a fraction of a cent, and Workbench runs keep no resources.
