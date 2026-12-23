# Lab: Ordered, de-duplicated events with EventBridge and an SQS FIFO queue

## Goal

See a FIFO queue keep order per message group and drop duplicates, then feed it from an EventBridge rule so a repeated event becomes one message.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: a few hundred requests, a fraction of a cent.

## Before you start

Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Create the FIFO queue

```bash
Q=$(aws sqs create-queue --queue-name sap-orders.fifo \
  --attributes FifoQueue=true,ContentBasedDeduplication=true --query QueueUrl --output text)
echo $Q
```

The output is the queue URL, ending in `sap-orders.fifo`. With content-based deduplication, SQS uses a hash of the message body as the deduplication ID, and drops a message with the same body sent within five minutes.

## Step 2: Send four orders and one repeat

```bash
for C in 1 2; do for O in 1 2; do
  aws sqs send-message --queue-url $Q --message-group-id customer-$C \
    --message-body "{\"customer\":$C,\"order\":$O}" --query MessageId --output text
done; done
aws sqs send-message --queue-url $Q --message-group-id customer-1 \
  --message-body '{"customer":1,"order":2}' --query MessageId --output text
```

Five message IDs print. The last send succeeds, but SQS treats it as a duplicate of the second message.

## Step 3: Receive and check order

```bash
aws sqs receive-message --queue-url $Q --max-number-of-messages 10 \
  --attribute-names MessageGroupId --query 'Messages[].[Attributes.MessageGroupId,Body]' --output table
```

You see four messages, not five. Within `customer-1`, order 1 comes before order 2, and the same for `customer-2`. If fewer appear, run the command again after the visibility timeout (30 seconds). Then purge the queue so the next test starts empty:

```bash
aws sqs purge-queue --queue-url $Q
```

## Step 4: Route events from EventBridge to the queue

1. Create the bus in CloudShell:

```bash
aws events create-event-bus --name sap-bus
```

2. In the console, open **Amazon EventBridge > Rules**, choose event bus `sap-bus`, then **Create rule**. Name: `sap-orders-rule`. Rule type: **Rule with an event pattern**. Choose **Next**.
3. Event source: **Other**. Creation method: **Custom pattern (JSON editor)**, and enter:

```json
{"source": ["orders.app"]}
```

4. Choose **Next**. Target type **AWS service**, target **SQS queue**, queue `sap-orders.fifo`. Message group ID: `orders`.
5. Expand **Additional settings**. Configure target input: **Part of the matched event**, and enter `$.detail`. Every event has a unique `id` and `time`, so sending the whole event would never de-duplicate; sending only the detail lets the body repeat.
6. Choose **Next** until **Create rule**. The console adds a queue policy that lets EventBridge send to the queue.

## Step 5: Put the same event twice

```bash
E='[{"EventBusName":"sap-bus","Source":"orders.app","DetailType":"OrderPlaced","Detail":"{\"customer\":3,\"order\":1}"}]'
aws events put-events --entries "$E"
aws events put-events --entries "$E"
sleep 5
aws sqs receive-message --queue-url $Q --max-number-of-messages 10 --query 'Messages[].Body'
```

Each `put-events` returns `"FailedEntryCount": 0`. The queue returns one body, `{"customer":3,"order":1}`, because the second copy was dropped as a duplicate.

## Check your work

- The direct messages arrived in order per customer, four in total, with no duplicate.
- The two identical events produced one message.

## Clean up

```bash
aws events remove-targets --event-bus-name sap-bus --rule sap-orders-rule --ids $(aws events list-targets-by-rule --event-bus-name sap-bus --rule sap-orders-rule --query 'Targets[].Id' --output text)
aws events delete-rule --event-bus-name sap-bus --name sap-orders-rule
aws events delete-event-bus --name sap-bus
aws sqs delete-queue --queue-url $Q
```

Each command prints nothing when it succeeds.
