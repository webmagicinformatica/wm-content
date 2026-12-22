# Lab: Build a knowledge base over your own help-desk documents

**Goal:** Build a small retrieval-augmented generation (RAG) setup in Amazon Bedrock. Three help-desk documents go into an S3 bucket. Bedrock Knowledge Bases splits them into chunks, embeds them with Amazon Titan Text Embeddings V2 and stores the vectors in Amazon S3 Vectors. You then ask Amazon Nova Lite a question and check that the answer cites your password-reset document.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) us-east-1. It takes about 15 minutes. The cost should be a few cents or less: S3 storage for three tiny files, embedding a few hundred tokens, S3 Vectors storage and queries, and a few Nova Lite calls. Check the current Amazon Bedrock and Amazon S3 pricing pages. Your budget alert from the account setup lab is still watching.

> **Cost warning:** Some vector stores bill **by the hour while they exist**, even when nobody uses them. Amazon OpenSearch Serverless is one of them. This lab uses Amazon S3 Vectors so that nothing bills by the hour.

## Before you start

- Continue in the us-east-1 Bedrock console from the temperature lab. Nothing from that lab is needed here.
- Sign in as your admin user, not the root user.
- On your computer, create three plain-text files with the contents below. Use any text editor and save them as UTF-8.

`password-reset.txt`
```text
Password reset
To reset your company password, open the self-service portal at https://password.example.com.
Choose "Forgot password", enter your employee ID, and approve the request in your authenticator app.
Your new password must be at least 14 characters. If the portal says your account is locked, call the help desk on extension 4000.
```

`vpn.txt`
```text
VPN connection problems
If the VPN will not connect, first check that your internet connection works without the VPN.
Restart the VPN client and sign in again with your company account.
If it still fails, note the error code shown in the client and open a ticket in the help-desk portal.
```

`laptop-requests.txt`
```text
Laptop requests
New or replacement laptops are requested through the help-desk portal under "Hardware request".
Your manager must approve the request. Standard laptops are delivered within five working days after approval.
Return your old laptop to the IT desk within two weeks of receiving the new one.
```

## Step 1: Create the S3 bucket and upload the documents

1. In the console search bar, type **S3** and open **Amazon S3**.
2. In the top bar, confirm the Region is **US East (N. Virginia) us-east-1**.
3. Choose **Create bucket**.
4. Fill in the form:
   - **Bucket type:** `General purpose`
   - **Bucket name:** `helpdesk-docs-` followed by your initials and a few random digits, for example `helpdesk-docs-ak-48213`. Bucket names must be unique across all of AWS.
   - Leave **Block all public access** turned on, and leave the other settings at their defaults.
5. Choose **Create bucket**.
6. Open your new bucket and choose **Upload > Add files**. Select the three `.txt` files, then choose **Upload**. You should see three objects listed with the status "Succeeded".

**CLI fallback** (AWS CLI on your own computer, configured for your admin user; replace the bucket name with yours):

```bash
aws s3 mb s3://helpdesk-docs-ak-48213 --region us-east-1
aws s3 cp password-reset.txt s3://helpdesk-docs-ak-48213/
aws s3 cp vpn.txt s3://helpdesk-docs-ak-48213/
aws s3 cp laptop-requests.txt s3://helpdesk-docs-ak-48213/
```

The first command prints `make_bucket: helpdesk-docs-ak-48213`. Each copy prints an `upload:` line.

## Step 2: Create the knowledge base

1. Open **Amazon Bedrock**. In the left menu, choose **Knowledge Bases**. The menu groups change over time, so look under the build or builder tools group.
2. Choose **Create**, then **Knowledge Base with vector store**.
3. On the knowledge base details page:
   - **Knowledge Base name:** `helpdesk-kb`
   - **IAM permissions:** `Create and use a new service role`
   - **Data source:** `Amazon S3`
   - Choose **Next**.
4. On the data source page:
   - **Data source name:** `helpdesk-docs`
   - **S3 URI:** choose **Browse S3** and select your `helpdesk-docs-...` bucket.
   - Leave parsing and chunking at their defaults. Choose **Next**.
5. On the embeddings and vector store page:
   - **Embeddings model:** choose **Select model**, then **Amazon > Titan Text Embeddings V2**, then **Apply**.
   - **Vector store:** choose **Quick create a new vector store**, then **Amazon S3 Vectors**.
   - If S3 Vectors is not offered, stop and re-read the cost warning above. Pick a store only after you have checked its billing on the current pricing page. If you choose OpenSearch Serverless, delete it the same day.
   - Choose **Next**.
6. Review the settings and choose **Create Knowledge Base**. Creation takes a minute or two. If the console asks you to request access to a model, do it, then continue.

The exact labels may differ slightly from the ones above. If they do, check the current Amazon Bedrock Knowledge Bases documentation.

## Step 3: Sync the data source

1. On the `helpdesk-kb` page, scroll to **Data source** and select `helpdesk-docs`.
2. Choose **Sync**. Syncing reads the files, chunks them, embeds the chunks and writes the vectors.
3. Wait until the sync status shows as completed and the knowledge base status is **Available**. With three small files this usually takes under a minute.

## Step 4: Test the knowledge base with Nova Lite

1. On the right of the knowledge base page, open the **Test knowledge base** panel.
2. Make sure response generation is turned on. Choose **Select model**, then **Amazon > Nova Lite**, then **Apply**.
3. Type `How do I reset my password?` and send it.
4. Read the answer. It should mention the self-service portal, the "Forgot password" step and the 14-character rule. All of these come from your file.
5. Open the citation, either the numbered marker or **Show source details**. You should see the retrieved chunk and its source location ending in `password-reset.txt`.
6. Optional: ask `What is the canteen menu today?` A grounded setup should say it can't find this in the documents, rather than invent an answer.

## Check your work

You are done when:

- The test answer is based on your document: the portal, "Forgot password" and the 14-character rule.
- The source citation points to the `password-reset.txt` file in your bucket.

## Clean up

**Keep** `helpdesk-kb`, its S3 Vectors store and the `helpdesk-docs-...` bucket. The help-desk agent lab uses them. Stored files and vectors cost very little, and nothing here bills by the hour, as long as you used S3 Vectors.

**If you stop here**, delete everything you created:

1. **Bedrock > Knowledge Bases**, select `helpdesk-kb`, choose **Delete**, then confirm.
2. Delete the vector store. In **Amazon S3**, open **Vector buckets** in the left menu and find the bucket that quick create made. Delete its index first, then the vector bucket. If you used another store, delete it in that store's console, and delete an OpenSearch Serverless collection without delay.
3. In **Amazon S3 > General purpose buckets**, select your `helpdesk-docs-...` bucket. Choose **Empty** and confirm, then **Delete** and confirm.
4. Optional: in **IAM > Roles**, delete the service role whose name starts with `AmazonBedrockExecutionRoleForKnowledgeBase`.
