# Lab: Create a knowledge base from Ridgeway Gear's help documents

**Goal:** Put five short help documents in Amazon S3, build an Amazon Bedrock knowledge base from them, and test it with questions it can and can't answer.

**Where and cost:** Your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 25 minutes. Five tiny documents and a few queries cost cents. Avoid the OpenSearch Serverless vector store in this lab: it bills by the hour for as long as it exists.

## Before you start

- You are signed in as your admin user with the Region set to us-east-1.
- You will keep this knowledge base for the next lab and the agents section. The final lab deletes it.

## Step 1: Create the documents and the bucket

1. Open **CloudShell** and create a folder with the five documents and their metadata files:

   ```bash
   mkdir -p ~/ridgeway-help && cd ~/ridgeway-help
   echo "Returns: Unworn items can be returned within 30 days of delivery for a full refund. Worn footwear can't be returned unless it is faulty. Tents can be returned within 60 days if unused. Start a return from your account page." > returns.txt
   echo "Shipping: Standard delivery takes 3 to 5 working days and is free over 75 dollars. Express delivery takes 1 to 2 working days and costs 12 dollars. Orders placed before 2 pm ship the same day." > shipping.txt
   echo "Warranty: All boots and backpacks carry a 1-year warranty against manufacturing defects such as broken buckles, failed seams and sole separation. Normal wear is not covered. Send a photo to the help desk to start a claim." > warranty.txt
   echo "Sizing: Ridgeway boots run half a size small. Measure your foot in the evening, with hiking socks on, and choose half a size up if you are between sizes." > sizing.txt
   echo "Store hours: The Ridgeway Gear flagship store is open 9 am to 7 pm Monday to Saturday and 10 am to 4 pm on Sunday. The help desk answers chats from 8 am to 8 pm every day." > store-hours.txt
   for f in returns shipping warranty sizing store-hours; do
     echo "{\"metadataAttributes\": {\"category\": {\"value\": {\"type\": \"STRING\", \"stringValue\": \"$f\"}}}}" > $f.txt.metadata.json
   done
   ls
   ```

   Each `name.txt.metadata.json` file sits next to its document and gives it a `category` you can filter on in the next lab. Run `cat returns.txt.metadata.json` to check one; this typed form, where the attribute names its data type, works for both knowledge base types.

2. Create a bucket with a unique name and upload the folder:

   ```bash
   ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
   BUCKET=ridgeway-help-$ACCOUNT
   aws s3 mb s3://$BUCKET --region us-east-1
   aws s3 cp ~/ridgeway-help s3://$BUCKET/ --recursive
   echo $BUCKET
   ```

   Note the bucket name.

## Step 2: Create the knowledge base

Managed knowledge bases are created in the Amazon Bedrock AgentCore console, not in the Bedrock console's Knowledge Bases page.

1. In the console search bar, type **AgentCore** and open **Amazon Bedrock AgentCore**. In the left menu, choose **Built-in tools > Knowledge Base**.
2. Choose **Create Managed Knowledge Base** and fill in:
   - **Name:** `ridgeway-help`
   - Under **Additional configurations**, leave the embedding model type as **Managed**, and for IAM permissions choose **Create and use a new service role**.
   - **Data source:** give it the name `ridgeway-s3`, choose **Amazon S3**, keep **This AWS account**, then choose **Browse S3** and select your `ridgeway-help-...` bucket. Leave **Metadata files prefix** empty, because each metadata file sits next to its document.
   - Leave **Content parsing and chunking** at the defaults (managed parser, default chunking). Bedrock runs the embeddings, the datastore and reranking for you.
   - Choose **Create Knowledge Base**.
3. **Customer-managed path**, only if managed knowledge bases aren't offered in your account: open **Amazon Bedrock**, choose **Knowledge Bases > Create > Knowledge Base with vector store**, name it `ridgeway-help`, create a new service role, add an **Amazon S3** data source pointing at your bucket, choose **Titan Text Embeddings V2** as the embeddings model, and under **Vector store** choose **Quick create a new vector store** with **Amazon S3 Vectors**. Choose **Create knowledge base**. Note that you took this path: the next lab needs one extra setting for it.
4. Wait for the knowledge base and data source to be created (two to five minutes). Note the **Knowledge base ID** (10 characters, such as `AB12CD34EF`) shown on its page.

## Step 3: Sync the data source

1. On the knowledge base page, in the **Data source** section, select the S3 data source and choose **Sync**.
2. Wait for the green success banner (about a minute for five files). Open the data source's **Sync history**: five documents should be added, with no failures. If a job reports problems, choose **View warnings**; a failed file usually means a bad metadata file name, which must be the document name plus `.metadata.json`.

## Step 4: Test retrieval and generation

1. On the knowledge base page, choose **Test knowledge base** (the test panel opens on the right).
2. Turn **Generate responses** off, so you see retrieval only. Ask: `Can I return boots I have worn?` You should see chunks from `returns.txt` and `warranty.txt` with their scores.
3. Turn **Generate responses** on and choose **Nova Lite** as the model. Ask these three questions:
   - `Can I return boots I have worn?`
   - `How long does express delivery take and what does it cost?`
   - `My backpack buckle broke after 4 months. What should I do?`
4. For each answer, choose the citation number or **Show details** to see which document and chunk it came from. The backpack answer should cite `warranty.txt`.

## Step 5: Ask something the documents don't cover

1. Ask: `Do you sell kayaks?`
2. The answer should say the documents don't contain that information, rather than inventing a product range. If it guesses, note it: the evaluation section shows how to measure this.

## Check your work

- The data source sync shows five documents ingested and no failures.
- Each of the three questions gets an answer with a citation to the right document.
- The kayak question gets an "I can't find that" answer.

## Clean up

Keep the knowledge base, its data source and the S3 bucket: the next lab and the agents section use them, and the final lab deletes them. If you are stopping the course here, delete the knowledge base where you created it (**Amazon Bedrock AgentCore > Built-in tools > Knowledge Base** for the managed path, **Amazon Bedrock > Knowledge Bases** for the customer-managed path), then empty and delete the bucket with `aws s3 rb s3://$BUCKET --force`, and on the customer-managed path delete the S3 vector bucket too.
