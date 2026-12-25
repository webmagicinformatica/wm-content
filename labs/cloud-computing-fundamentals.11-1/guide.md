# Lab: Get an email when something breaks: a CloudWatch alarm on a Lambda function's errors

## Goal

Set up the basic monitoring loop: a metric, an alarm with a threshold, and a notification. You create a small Lambda function that can be made to fail, an Amazon CloudWatch alarm on its error count, and an email alert through Amazon SNS. Then you break the function, get the email, find the cause in the logs, and watch the alarm return to OK.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console in your browser, and your email inbox.
- **Time:** about 30 minutes.
- **Cost:** nothing in practice. The CloudWatch free allowance includes 10 alarms, SNS includes 1,000 email notifications a month, and Lambda includes a million requests.

## Before you start

Sign in to the AWS Management Console and choose a region near you in the Region menu, for example **Asia Pacific (Mumbai)**. Use the same region for every step. The lab "Run a serverless function on AWS Lambda" shows the Lambda console in more detail.

## 1. A function that can fail

1. Open **Lambda** > **Create function** (some consoles say **Create Event Function**). Keep **Author from scratch**. **Function name:** `orders-api`. **Runtime:** the newest **Node.js**. Under **Advanced settings** (or **Additional configurations**), turn on the **Function URL** with **Auth type** **NONE**; if you can't find it, add it after creation in **Configuration** > **Function URL** > **Create function URL**. Select **Create function**.
2. Replace `index.mjs` with this code and select **Deploy**:

```javascript
export const handler = async (event) => {
  if (event.queryStringParameters?.fail === "yes") {
    throw new Error("Database connection refused (simulated)");
  }
  return { statusCode: 200, body: "Order accepted\n" };
};
```

3. Open the **Function URL** in a new tab: it shows `Order accepted`. Keep the tab open.

## 2. An email topic

4. Open **Simple Notification Service** (search `SNS`) > **Topics** > **Create topic**. **Type:** **Standard**. **Name:** `ops-alerts`. Select **Create topic**.
5. On the topic page, select **Create subscription**. **Protocol:** **Email**. **Endpoint:** your email address. Select **Create subscription**.
6. Open the email from AWS Notifications and select **Confirm subscription**. Back in SNS, the subscription's status changes from **Pending confirmation** to **Confirmed** (refresh the page).

## 3. The alarm

7. Open **CloudWatch** > **Alarms** > **All alarms** > **Create alarm** > **Select metric**.
8. Choose **Lambda** > **By Function Name**, tick the **Errors** metric for `orders-api`, and select **Select metric**. If `orders-api` isn't listed yet, type `orders-api` in the metric search box, or wait a few minutes and refresh: new metrics can take up to 15 minutes to appear.
9. Set the metric and conditions:
   - **Statistic:** **Sum**. **Period:** **1 minute**.
   - **Threshold type:** **Static**, **Greater/Equal** than `1`.
   - Expand **Additional configuration** and set **Missing data treatment** to **Treat missing data as good (not breaching threshold)**: when nothing runs, Lambda sends no Errors data, and that should count as healthy.
10. Select **Next**. Under **Notification**, keep **In alarm**, choose **Select an existing SNS topic** and pick `ops-alerts`. Select **Next**.
11. **Alarm name:** `orders-api-errors`. Select **Next**, then **Create alarm**.

The alarm starts as **Insufficient data**, and changes to **OK** within a few minutes.

## 4. Break it

12. In the function URL tab, add `?fail=yes` to the URL and open it three or four times. Each time you get `Internal Server Error`.
13. Within two or three minutes, the alarm in CloudWatch turns **In alarm**, and an email titled `ALARM: "orders-api-errors" ...` arrives. It names the metric, the threshold and the time.

## 5. Find the cause

14. In CloudWatch, open **Logs** > **Log groups** > `/aws/lambda/orders-api`, then the newest log stream. You find `ERROR` lines with `Database connection refused (simulated)` and the stack trace.
15. For a quicker view over many streams, open **Logs** > **Logs Insights**, select the log group `/aws/lambda/orders-api`, and run:

```text
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 20
```

It lists the failed requests. Metrics told you *that* something broke; logs tell you *why*.

## 6. Recovery

16. Open the URL without `?fail=yes` a few times. After a few minutes with no errors, the alarm returns to **OK**. If you add a second notification with the alarm state trigger **OK** when you create an alarm, you get a "resolved" email too.
17. Open the alarm and look at its **History** tab: the state changes and the notification are recorded.

## Check your work

- The SNS subscription is **Confirmed**.
- You received the `ALARM: "orders-api-errors"` email after the failing requests.
- Logs Insights found the `Database connection refused (simulated)` lines, and the alarm is back to **OK**.

## Clean up

1. **CloudWatch** > **Alarms**: select `orders-api-errors` > **Actions** > **Delete**.
2. **SNS** > **Topics**: delete `ops-alerts` (its subscription goes with it).
3. **Lambda**: delete `orders-api`.
4. **IAM** > **Roles**: delete the role `orders-api-role-...`.
5. **CloudWatch** > **Log groups**: delete `/aws/lambda/orders-api`.

## Troubleshooting

- **No email arrives.** Check the subscription is **Confirmed** and look in your spam folder. Check the alarm's **Actions** list `ops-alerts`.
- **The alarm stays OK after the failing requests.** The metric arrives a minute or two late. Wait three minutes, check the **Errors** chart in the function's **Monitor** tab shows points, and check the alarm watches `orders-api` and **Sum** of **Errors**.
- **The alarm flips to Insufficient data when the function is idle.** Missing data treatment is still the default. Edit the alarm and set it to treat missing data as good.
