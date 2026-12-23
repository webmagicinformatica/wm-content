# Lab: Build a serverless API with AWS Lambda and an API Gateway HTTP API

**Goal:** write a small Python Lambda function, read its logs, publish it as `GET /hello` through an Amazon API Gateway HTTP API, call it with `curl`, and then change its memory and reserved concurrency.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 20 minutes. Cost: effectively nothing at lab volumes, because Lambda and HTTP API requests are charged per million and a few test calls cost a tiny fraction of a cent.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open AWS CloudShell from the console toolbar.

## Part 1: Create the function

1. Open the **Lambda** console and choose **Create function**.
2. Choose **Author from scratch**. **Function name:** `saa-lab-hello`. **Runtime:** the newest **Python 3** version in the list. **Architecture:** `x86_64`.
3. Under **Change default execution role**, keep **Create a new role with basic Lambda permissions** (this lets the function write logs). Choose **Create function**.
4. In the **Code** tab, replace the contents of `lambda_function.py` with:

```python
import json
from datetime import datetime, timezone


def lambda_handler(event, context):
    body = {
        "greeting": "Hello from Lambda",
        "time": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(body))
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }
```

5. Choose **Deploy**. A banner confirms the function was updated.

## Part 2: Test it and read the logs

6. Choose **Test**. In **Configure test event**, choose **Create new event**, **Event name:** `test1`, **Template:** `hello-world`. Choose **Save**, then **Test** again.
7. The **Execution results** show **Status: Succeeded** and a response with `"statusCode": 200` and a `body` containing your greeting and the current UTC time.
8. Open the **Monitor** tab and choose **View CloudWatch logs**. In the log group `/aws/lambda/saa-lab-hello`, open the newest log stream. You see a `START` line, the JSON your code printed, an `END` line, and a `REPORT` line with **Duration**, **Billed Duration** and **Memory Size: 128 MB**.

## Part 3: Create the HTTP API

9. Open the **API Gateway** console and choose **Create API**. Under **HTTP API**, choose **Build**.
10. **Integrations > Add integration:** **Lambda**, **AWS Region** `us-east-1`, **Lambda function** `saa-lab-hello`. **API name:** `saa-lab-api`. Choose **Next**.
11. **Configure routes:** **Method** `GET`, **Resource path** `/hello`, **Integration target** `saa-lab-hello`. Choose **Next**.
12. **Configure stages:** keep the `$default` stage with **Auto-deploy** turned on. Choose **Next**, then **Create**.
13. On the API's page, copy the **Invoke URL**, for example `https://abc123def4.execute-api.us-east-1.amazonaws.com`. The console has also given API Gateway permission to invoke the function.

## Part 4: Call the API

14. In CloudShell:

```bash
URL=https://abc123def4.execute-api.us-east-1.amazonaws.com   # your invoke URL
curl -s $URL/hello
```

The response is the JSON from your function, such as `{"greeting": "Hello from Lambda", "time": "2026-12-23T10:15:30.123456+00:00"}`. A call to `$URL/other` returns `{"message":"Not Found"}`, because only `GET /hello` has a route.

## Part 5: Change memory and reserved concurrency

15. In the Lambda console, open `saa-lab-hello`, then **Configuration > General configuration > Edit**. **Memory:** `256` MB. Choose **Save**. Lambda gives the function proportionally more CPU too.
16. Choose **Configuration > Concurrency and recursion detection**, then under **Concurrency** choose **Edit**. Select **Reserve concurrency** and enter `1`. Choose **Save**. The function can now never run more than one copy at a time.

    If the console will not let you reserve concurrency, your account probably has a low total concurrency limit (common for new accounts). Note the message, skip this step, and check **Service Quotas > AWS Lambda > Concurrent executions** later.

17. Call the API again with `curl -s $URL/hello`. It still answers, because one request at a time fits within a reserved concurrency of 1.

CLI fallback for steps 15 and 16, with checks:

```bash
aws lambda update-function-configuration --function-name saa-lab-hello --memory-size 256
aws lambda put-function-concurrency --function-name saa-lab-hello --reserved-concurrent-executions 1
aws lambda get-function-configuration --function-name saa-lab-hello --query MemorySize
aws lambda get-function-concurrency --function-name saa-lab-hello
```

The last two commands print `256` and `{"ReservedConcurrentExecutions": 1}`.

On a new account with a low concurrency quota, `put-function-concurrency` fails with `InvalidParameterValueException`; skip it, and `get-function-concurrency` then prints nothing.

## Check your work

- `curl` on the invoke URL with `/hello` returns the JSON from the function.
- The function's configuration shows **Memory** 256 MB and **Reserved concurrency** 1 (or you noted that your account's quota did not allow it).

## Clean up

No later lab in this section uses these resources:

1. **API Gateway > APIs:** select `saa-lab-api`, **Actions > Delete**, confirm.
2. **Lambda > Functions:** select `saa-lab-hello`, **Actions > Delete**, confirm.
3. **CloudWatch > Log groups:** select `/aws/lambda/saa-lab-hello`, **Actions > Delete log group(s)**.
4. In **IAM > Roles**, delete the execution role the console created (its name starts with `saa-lab-hello-role-`). Then in **IAM > Policies**, delete the policy it used, whose name starts with `AWSLambdaBasicExecutionRole-`. Both are free, but tidy up.

CLI fallback (replace the API ID with yours from `aws apigatewayv2 get-apis`):

```bash
aws apigatewayv2 delete-api --api-id abc123def4
aws lambda delete-function --function-name saa-lab-hello
aws logs delete-log-group --log-group-name /aws/lambda/saa-lab-hello
```
