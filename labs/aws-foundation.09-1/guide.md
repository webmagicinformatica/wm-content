# Lab: Fan out messages with an SNS topic, two SQS queues and a dead-letter queue

**Goal**: send one message to an Amazon SNS topic and receive it in two Amazon SQS queues, watch a message that is received too often move to a dead-letter queue, and use a filter policy so one queue only gets the messages it wants.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 30 minutes. SNS and SQS are charged per request, and this lab stays well inside the free allowances. Nothing here is charged by the hour.

**Before you start**

- Pick a Region near you and create everything in it. A topic and its queues must be in the same Region for this lab.

## Create the three queues

1. Open the **Simple Queue Service** console and choose **Create queue**.
2. Type **Standard**, Name `orders-dlq`. Leave the rest and choose **Create queue**.
3. Create a second queue: Type **Standard**, Name `orders-email`, defaults, **Create queue**.
4. Create the third queue, Type **Standard**, Name `orders-billing`, and before you create it change two things:
   - **Configuration > Visibility timeout**: `10` seconds, so a received message comes back quickly.
   - **Dead-letter queue**: **Enabled**, choose the ARN of `orders-dlq`, **Maximum receives** `2`.
5. Choose **Create queue**.

`orders-billing` now has a redrive policy: when a message has been received twice without being deleted, the next receive moves it to `orders-dlq` instead of handing it out again.

## Create the topic and connect the queues

6. Open the **Simple Notification Service** console and choose **Topics > Create topic**. Type **Standard**, Name `orders`, then **Create topic**.
7. Go back to SQS and open `orders-email`. At the top right, open the SNS topic button next to **Send and receive messages** (it adds an Amazon SNS topic to the queue), choose the `orders` topic and **Save**.
8. Do the same for `orders-billing`.

Doing this from the SQS side matters: the console also adds a statement to each queue's access policy that lets the `orders` topic send to it. You can read it on the queue's **Queue policies** tab. Without that policy, SNS could not deliver.

9. In SNS, open the `orders` topic. The **Subscriptions** tab lists two subscriptions with protocol **SQS**, both **Confirmed**.

## Publish one message and receive it twice

10. In the `orders` topic, choose **Publish message**. Set:
    - Message body: `{"orderId": "o-1001", "total": 25.5}`
    - **Message attributes**: Type **String**, Name `type`, Value `confirmation`
11. Choose **Publish message**.
12. In SQS, open `orders-email` and choose **Send and receive messages**. Under **Receive messages**, choose **Edit** in the polling settings, set **Maximum message count** to `1`, then choose **Poll for messages**. One message appears. Open it: the **Body** is an SNS envelope whose `Message` field holds your JSON and whose `MessageAttributes` holds `type`. Select it and choose **Delete**.
13. Open `orders-billing`, set **Maximum message count** to `1` the same way and choose **Poll for messages**. The same message is there. This is fan-out: one publish, one copy per queue. Do not delete it.

## Send a message to the dead-letter queue

14. In `orders-billing`, wait at least 10 seconds (the visibility timeout) and choose **Poll for messages** again. The message comes back, and the receive count shown for it is now `2`.
15. Wait another 10 seconds and poll a third time. Nothing is returned: the receive count would pass the maximum of 2, so SQS moved the message.
16. Open `orders-dlq`, choose **Send and receive messages** and **Poll for messages**. The message is there.

## Filter what orders-email receives

17. In SNS, open **Subscriptions**, choose the subscription whose endpoint ends in `orders-email` and choose **Edit**.
18. Open **Subscription filter policy**, turn it on, set **Filter policy scope** to **Message attributes** and enter:

```json
{
  "type": ["confirmation"]
}
```

19. Choose **Save changes**. Give the change a minute or two to take effect.
20. Publish a message to `orders` with body `{"orderId": "o-1002"}` and attribute Name `type`, Value `shipping`. Poll `orders-email`: nothing arrives. Poll `orders-billing`: the message is there, because its subscription has no filter.
21. Publish once more with `type` = `confirmation`. This time it arrives in both queues.

CLI fallback for the test in CloudShell:

```bash
TOPIC=$(aws sns list-topics --query "Topics[?ends_with(TopicArn, ':orders')].TopicArn" --output text)
EMAIL=$(aws sqs get-queue-url --queue-name orders-email --query QueueUrl --output text)
aws sqs purge-queue --queue-url "$EMAIL"
sleep 60
aws sns publish --topic-arn "$TOPIC" --message '{"orderId": "o-1003"}' --message-attributes '{"type":{"DataType":"String","StringValue":"shipping"}}'
aws sqs receive-message --queue-url "$EMAIL" --wait-time-seconds 5
aws sns publish --topic-arn "$TOPIC" --message '{"orderId": "o-1004"}' --message-attributes '{"type":{"DataType":"String","StringValue":"confirmation"}}'
aws sqs receive-message --queue-url "$EMAIL" --wait-time-seconds 5
```

`purge-queue` empties `orders-email` first (messages left from the console steps would otherwise come back), and the purge can take up to 60 seconds, hence the wait. Each `publish` prints a `MessageId`. The first `receive-message` prints nothing (the shipping message was filtered out); the second prints a message whose body contains `o-1004`.

## Check your work

- One published message arrived in both `orders-email` and `orders-billing`.
- After two receives without a delete, the message was in `orders-dlq`.
- With the filter policy on, a `shipping` message reached `orders-billing` but not `orders-email`, and a `confirmation` message reached both.

## Clean up

This is the only messaging lab, so delete everything.

1. In SNS, open **Subscriptions**, select both SQS subscriptions and choose **Delete**.
2. In **Topics**, select `orders`, choose **Delete**, type `delete me` and confirm.
3. In SQS, select `orders-email`, `orders-billing` and `orders-dlq` one at a time, choose **Delete**, type `delete` and choose **Delete**.
