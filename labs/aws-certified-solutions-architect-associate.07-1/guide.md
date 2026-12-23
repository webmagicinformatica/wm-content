# Lab: Fan out with an SNS topic to two SQS queues and a dead-letter queue

**Goal:** build the fan-out pattern: one Amazon SNS topic delivering every order message to two Amazon SQS queues, and watch a message that is received too often move to a dead-letter queue.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 20 minutes. Cost: effectively nothing at lab volumes; SQS and SNS charge per million requests and you send a handful.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open AWS CloudShell from the console toolbar.

## Part 1: Create the three queues

Create the dead-letter queue first, so the billing queue can point to it.

1. Open the **Amazon SQS** console and choose **Create queue**.
2. **Type:** `Standard`. **Name:** `saa-lab-dlq`. Keep the other defaults and choose **Create queue**.
3. Go back to **Queues** and choose **Create queue** again. **Type:** `Standard`. **Name:** `saa-lab-orders-billing`.
4. Under **Configuration**, set **Visibility timeout** to `5` **Seconds**, so a received message reappears quickly in Part 4.
5. Under **Dead-letter queue**, choose **Enabled**. **Choose queue:** `saa-lab-dlq`. **Maximum receives:** `2`. Choose **Create queue**.
6. Create a third queue: **Type** `Standard`, **Name** `saa-lab-orders-shipping`, defaults for everything else. Choose **Create queue**.

**Queues** now lists three standard queues.

## Part 2: Create the topic and the subscriptions

7. Open the **Amazon SNS** console, choose **Topics > Create topic**. **Type:** `Standard`. **Name:** `saa-lab-orders`. Choose **Create topic**.
8. Back in the **Amazon SQS** console, open `saa-lab-orders-billing`. On the **SNS subscriptions** tab, choose **Subscribe to Amazon SNS topic**, select the `saa-lab-orders` topic ARN and choose **Save**. The console also adds an access policy to the queue that allows the topic to send messages.
9. Repeat step 8 for `saa-lab-orders-shipping`.
10. In the SNS console, open the `saa-lab-orders` topic. The **Subscriptions** tab shows two subscriptions with protocol **SQS** and status **Confirmed**.

## Part 3: Publish once, receive twice

11. In the topic, choose **Publish message**. **Subject:** `New order`. **Message body:** `{"orderId": "1001", "total": 42}`. Choose **Publish message**.

CLI alternative for the same step:

```bash
TOPIC=$(aws sns list-topics --query "Topics[?ends_with(TopicArn, ':saa-lab-orders')].TopicArn" --output text)
aws sns publish --topic-arn "$TOPIC" --subject "New order" --message '{"orderId": "1001", "total": 42}'
```

The command prints a `MessageId`.

12. In CloudShell, store the queue URLs and receive from the shipping queue, then delete that message:

```bash
BILLING=$(aws sqs get-queue-url --queue-name saa-lab-orders-billing --query QueueUrl --output text)
SHIPPING=$(aws sqs get-queue-url --queue-name saa-lab-orders-shipping --query QueueUrl --output text)
DLQ=$(aws sqs get-queue-url --queue-name saa-lab-dlq --query QueueUrl --output text)

aws sqs receive-message --queue-url "$SHIPPING" --wait-time-seconds 10
```

The output holds one message. Its `Body` is a JSON envelope from SNS, with `"Type": "Notification"`, your `Subject` and, in `Message`, your order JSON. Copy its `ReceiptHandle` and delete it:

```bash
aws sqs delete-message --queue-url "$SHIPPING" --receipt-handle "<paste the ReceiptHandle>"
```

13. Receive from the billing queue, showing how many times the message has been received:

```bash
aws sqs receive-message --queue-url "$BILLING" --wait-time-seconds 10 \
  --attribute-names ApproximateReceiveCount --query "Messages[0].[Attributes.ApproximateReceiveCount, Body]"
```

The output shows `"1"` and the same SNS envelope. Both queues received their own copy of one published message. Do **not** delete this one.

## Part 4: Send a message to the dead-letter queue

The billing message has been received once. With a maximum receive count of 2, the next failed receive moves it to the dead-letter queue.

14. Wait at least 5 seconds for the visibility timeout, then run the same receive command again:

```bash
sleep 6
aws sqs receive-message --queue-url "$BILLING" --wait-time-seconds 2 \
  --attribute-names ApproximateReceiveCount --query "Messages[0].Attributes.ApproximateReceiveCount"
```

It prints `"2"`: the second receive.

15. Wait again and try a third time:

```bash
sleep 6
aws sqs receive-message --queue-url "$BILLING" --wait-time-seconds 2 \
  --attribute-names ApproximateReceiveCount --query "Messages[0].Attributes.ApproximateReceiveCount"
```

This time it prints `null`. The receive count would exceed 2, so SQS moved the message to the dead-letter queue instead of returning it.

16. Read the dead-letter queue:

```bash
aws sqs receive-message --queue-url "$DLQ" --wait-time-seconds 10 --query "Messages[0].Body"
```

You see the same order envelope. In the console, `saa-lab-dlq` shows **Messages available: 1** (the count can take a minute to update). On the dead-letter queue's page, **Start DLQ redrive** would send it back to the source queue once a bug is fixed; you do not need to run it.

## Check your work

- One published message arrived in both `saa-lab-orders-billing` and `saa-lab-orders-shipping` (steps 12 and 13).
- The billing message, received too often without being deleted, is now in `saa-lab-dlq` (step 16).

## Clean up

No later lab uses these resources.

1. **SNS > Subscriptions:** select both subscriptions to `saa-lab-orders` and choose **Delete**.
2. **SNS > Topics:** select `saa-lab-orders`, choose **Delete** and type `delete me` to confirm.
3. **SQS > Queues:** select `saa-lab-orders-billing`, `saa-lab-orders-shipping` and `saa-lab-dlq` one at a time, choose **Delete** and type `delete` to confirm.

CLI alternative (in the same CloudShell session as Part 3):

```bash
TOPIC=$(aws sns list-topics --query "Topics[?ends_with(TopicArn, ':saa-lab-orders')].TopicArn" --output text)
for SUB in $(aws sns list-subscriptions-by-topic --topic-arn "$TOPIC" --query "Subscriptions[].SubscriptionArn" --output text); do
  aws sns unsubscribe --subscription-arn "$SUB"
done
aws sns delete-topic --topic-arn "$TOPIC"
aws sqs delete-queue --queue-url "$BILLING"
aws sqs delete-queue --queue-url "$SHIPPING"
aws sqs delete-queue --queue-url "$DLQ"
```

`aws sqs list-queues --queue-name-prefix saa-lab` then returns nothing (deleting a queue can take up to 60 seconds).
