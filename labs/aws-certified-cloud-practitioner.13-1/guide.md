# Lab: Send notifications and queue messages with Amazon SNS and Amazon SQS

**Goal:** publish one message to an Amazon SNS topic and see it delivered two ways: as an email to a person straight away, and into an Amazon SQS queue that holds it until a program is ready.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. A few messages are well inside the SNS and SQS free allowances.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and have your email inbox open in another tab.

## 1. Create a topic

1. Open **Amazon SNS** and choose **Topics**, then **Create topic**.
2. **Type**: **Standard**.
3. **Name**: `clf-lab-alerts`.
4. Keep the other settings and choose **Create topic**.

A topic is a channel: anything published to it goes to every subscriber.

## 2. Subscribe your email

1. On the topic page, choose **Create subscription**.
2. **Protocol**: **Email**. **Endpoint**: your email address.
3. Choose **Create subscription**. Its status is **Pending confirmation**.
4. In your inbox, open the email from **AWS Notifications** and choose **Confirm subscription**.
5. Back in SNS, refresh the topic's **Subscriptions** tab: the status is **Confirmed**.

## 3. Create a queue and subscribe it

1. Open **Amazon SQS** and choose **Create queue**.
2. **Type**: **Standard**. **Name**: `clf-lab-orders`.
3. Keep the defaults and choose **Create queue**.
4. On the queue's page, choose **Subscribe to Amazon SNS topic** (under the **SNS subscriptions** tab or the **Actions** menu).
5. Choose the topic `clf-lab-alerts` and choose **Save**.

The console adds an access policy to the queue that lets this topic send messages to it.

## 4. Publish a message

1. Return to **Amazon SNS**, open `clf-lab-alerts`, and choose **Publish message**.
2. **Subject**: `New order`.
3. **Message body**: `Order 1001 placed`.
4. Choose **Publish message**.

## 5. See both deliveries

1. Check your inbox: an email with the subject **New order** and the body **Order 1001 placed** arrives within a minute.
2. In **Amazon SQS**, open `clf-lab-orders` and choose **Send and receive messages**.
3. Under **Receive messages**, choose **Poll for messages**.
4. One message appears. Open it and read the **Body**: it's JSON from SNS, with `"Subject": "New order"` and `"Message": "Order 1001 placed"` inside.

## 6. Delete the message and compare

1. Select the message and choose **Delete**, then **Delete** again.
2. Note the difference:
   - **SNS** pushed the message to you at once. If nobody had been subscribed, the message would simply not have been delivered anywhere.
   - **SQS** kept the message until something polled for it. A program that's busy or offline can pick up work later, which is how a queue **decouples** systems.

## Check your work

- Your inbox has the **New order** email from SNS.
- The SQS queue `clf-lab-orders` received the same message.

## Clean up

1. In **Amazon SNS**, choose **Subscriptions**, select both subscriptions for `clf-lab-alerts` (the email and the SQS queue), choose **Delete**, and confirm.
2. Choose **Topics**, select `clf-lab-alerts`, choose **Delete**, type `delete me`, and confirm.
3. In **Amazon SQS**, select `clf-lab-orders`, choose **Delete**, type `confirm`, and choose **Delete**.
