# Lab: Create and test an AWS Lambda function

**Goal:** create a small AWS Lambda function, test it with an event, find its logs in Amazon CloudWatch, see how memory affects duration, and look at what can trigger it.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. A few test runs are well inside Lambda's free monthly allowance of requests and compute time.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. Create the function

1. Open **AWS Lambda** and choose **Create function**.
2. Choose **Author from scratch**.
3. **Function name**: `clf-lab-hello`.
4. **Runtime**: the latest **Python 3.x** in the list.
5. **Architecture**: keep the default.
6. Under **Change default execution role**, keep **Create a new role with basic Lambda permissions**. This role lets the function write logs to CloudWatch, and nothing more.
7. Choose **Create function**.

## 2. Write the code

1. In the **Code** tab, open `lambda_function.py` and replace everything with:

```python
def lambda_handler(event, context):
    name = event.get("name", "there")
    return {"message": f"Hello, {name}. Greetings from AWS Lambda."}
```

2. Choose **Deploy**. Wait for the message that the function was updated.

The handler receives the event as a Python dictionary and returns a result. You don't choose a server, an operating system or a web framework.

## 3. Test it

1. Choose **Test** (or the **Test** tab), then **Create new test event**.
2. **Event name**: `asha`. Replace the event JSON with:

```json
{"name": "Asha"}
```

3. Choose **Save**, then **Test**.
4. Read the **Execution results**:
   - **Response**: `{"message": "Hello, Asha. Greetings from AWS Lambda."}`
   - **Duration** (for example 1.5 ms) and **Billed duration** (rounded up to the next millisecond)
   - **Max memory used**

Run it a second time and compare the duration: the first run includes a cold start.

## 4. Find the logs

1. Open the **Monitor** tab and choose **View CloudWatch logs**.
2. The log group `/aws/lambda/clf-lab-hello` opens. Choose the newest **log stream**.
3. Read the `START`, `END` and `REPORT` lines. `REPORT` shows the same duration, billed duration and memory figures.

## 5. Change the memory

1. Back in Lambda, open **Configuration**, then **General configuration**, and choose **Edit**.
2. Set **Memory** to `256` MB and choose **Save**.
3. Run the `asha` test again and compare **Duration**.

Lambda gives more CPU power with more memory. For this tiny function the difference is small, but for heavier work more memory can make a function both faster and, sometimes, cheaper.

## 6. Look at triggers

1. On the function's overview at the top, choose **Add trigger**.
2. Open the **Select a source** list and read some options: **S3**, **EventBridge (CloudWatch Events)**, **API Gateway**, **SQS**, **SNS**, **DynamoDB**.
3. Choose **Cancel**: you won't add one.

A trigger is an event source: a file arriving in Amazon S3, a schedule in Amazon EventBridge, or a web request through Amazon API Gateway can run the function.

## Check your work

- The `asha` test returns your greeting.
- The log stream for your test run is visible in CloudWatch Logs under `/aws/lambda/clf-lab-hello`.

## Clean up

1. In Lambda, select `clf-lab-hello`, choose **Actions**, then **Delete**, and confirm.
2. Open **CloudWatch**, choose **Log groups**, select `/aws/lambda/clf-lab-hello`, choose **Actions**, then **Delete log group(s)**, and confirm.
3. Open **IAM**, choose **Roles**, search for `clf-lab-hello-role`, select the role whose name starts with that, choose **Delete**, and confirm.
