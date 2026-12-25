# Lab: Build a serverless API with AWS Lambda and an Amazon API Gateway HTTP API

**Goal**: write a Python Lambda function that returns a JSON greeting, test it in the console, put an HTTP API in front of it with a `GET /hello` route, call it with curl, change the code and read the calls in CloudWatch Logs.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 30 minutes. Lambda and HTTP APIs are charged per request and Lambda also per millisecond of run time; within the free allowances this lab costs nothing. Nothing here is charged by the hour.

**Before you start**

- Pick a Region near you and stay in it. The previous lab's ECS resources are already deleted, and nothing from them is needed.

## Create the function

1. Open the **Lambda** console and choose **Functions > Create function**.
2. Set:
   - **Author from scratch**
   - Function name: `lab-hello`
   - Runtime: the newest **Python** version in the list
   - Architecture: **x86_64** (either works)
   - Permissions: **Create a new role with basic Lambda permissions** (this role may write to CloudWatch Logs and nothing else)
3. Choose **Create function**.
4. On the **Code** tab, replace the contents of `lambda_function.py` with:

```python
import json
from datetime import datetime, timezone


def lambda_handler(event, context):
    path = event.get("rawPath", "/")
    body = {
        "message": "Hello from Lambda",
        "path": path,
        "time": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(body))
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }
```

5. Choose **Deploy**. A banner says the function was updated. Until you deploy, test calls run the old code.

## Test it in the console

6. Choose **Test** (in the code editor's **Test** section choose **Create new test event**, or open the **Test** tab). Event name: `hello-test`. Keep the event JSON as it is, or replace it with `{"rawPath": "/console-test"}`. Save it and choose **Test** (or **Invoke**).
7. Read the result:
   - **Response**: `statusCode` 200 and a `body` string with your message, path and time.
   - **Function Logs**: the `print` line, then a `REPORT` line with **Duration**, **Billed Duration**, **Memory Size** and **Max Memory Used**. The first call also shows **Init Duration**, the cold start.

Lambda bills by **Billed Duration** in 1 ms steps, multiplied by the memory size.

## Create the HTTP API

8. Open the **API Gateway** console and choose **Create API**. Under **HTTP API**, choose **Build**.
9. **Create and configure integrations**: choose **Add integration**, Integration type **Lambda**, the same AWS Region, Lambda function `lab-hello`, Version **2.0**. API name: `lab-hello-api`. Choose **Next**.
10. **Configure routes**: Method **GET**, Resource path `/hello`, Integration target `lab-hello`. Choose **Next**.
11. **Configure stages**: keep the stage **$default** with **Auto-deploy** on. Choose **Next**, then **Create**.
12. On the API's page, copy the **Invoke URL**, for example `https://abc123def4.execute-api.ap-south-1.amazonaws.com`. The console also gave API Gateway permission to call the function; you can see it under the function's **Configuration > Permissions > Resource-based policy statements**.

## Call the API

13. In CloudShell, paste your invoke URL and call the route:

```bash
URL=https://abc123def4.execute-api.ap-south-1.amazonaws.com
curl -s "$URL/hello"
```

You get one line of JSON: `"message": "Hello from Lambda"`, `"path": "/hello"` and the current UTC time. Calling `"$URL/other"` returns `{"message":"Not Found"}` because only `GET /hello` has a route.

14. Open `https://<your invoke URL>/hello` in your browser. You see the same JSON.

If you lost the URL, CloudShell can find it:

```bash
aws apigatewayv2 get-apis --query "Items[?Name=='lab-hello-api'].ApiEndpoint" --output text
```

## Change the code and read the logs

15. Back in the function's **Code** tab, change the message line to `"message": "Hello again from Lambda",` and add a line `"version": 2,` below it. Choose **Deploy**.
16. Run `curl -s "$URL/hello"` again. The new message and `"version": 2` appear straight away: the HTTP API always calls the function's latest code.
17. On the function's **Monitor** tab, choose **View CloudWatch logs**. The log group is `/aws/lambda/lab-hello`. Open the newest log stream: you see `START`, your printed JSON with `"path": "/hello"`, `END` and `REPORT` for each call.

From CloudShell you can follow the same log:

```bash
aws logs tail /aws/lambda/lab-hello --since 15m
```

## Check your work

- `curl "$URL/hello"` returns your function's JSON, including the changed message.
- The call appears as a printed line in the `/aws/lambda/lab-hello` log group.

## Clean up

Nothing from this lab is needed later.

1. In **API Gateway > APIs**, select `lab-hello-api`, choose **Actions > Delete** (or **Delete**), and confirm.
2. In **Lambda > Functions**, select `lab-hello`, choose **Actions > Delete**, type `confirm` and choose **Delete**.
3. In **IAM > Roles**, search for `lab-hello-role` (the console adds a random suffix), select it and choose **Delete**, typing the role name to confirm.
4. In **CloudWatch > Log groups**, select `/aws/lambda/lab-hello` and choose **Actions > Delete log group(s)**.

Or from CloudShell (replace the API ID with yours, the part of the URL before `.execute-api`):

```bash
aws apigatewayv2 delete-api --api-id abc123def4
aws lambda delete-function --function-name lab-hello
aws logs delete-log-group --log-group-name /aws/lambda/lab-hello
```
