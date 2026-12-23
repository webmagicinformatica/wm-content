# Lab: A Lambda function that calls Bedrock with retries

**Goal:** build a Python AWS Lambda function that calls Amazon Bedrock with the Converse API, retries with the SDK's adaptive retry mode, returns the answer with token counts, and is limited by IAM to one approved model.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. Lambda's free usage covers the tests, and a few short model calls cost cents at most; check the current Amazon Bedrock pricing page.

**Before you start:** sign in as a user or role that can create IAM roles and Lambda functions. In the Amazon Bedrock console (left menu, **Cross-Region inference**), copy two inference profile IDs for the US geography: one low-cost model you will allow, such as **Amazon Nova 2 Lite** (ID starts with `us.`), and a second, different model you will *not* allow. Also note the allowed model's own model ID (shown on the profile's page) and your 12-digit account ID (top right menu). Anthropic models need the one-time use case form first.

## 1. Create the IAM role

1. Open **IAM > Roles > Create role**.
2. Trusted entity type: **AWS service**. Use case: **Lambda**. Choose **Next**.
3. Search for and select **AWSLambdaBasicExecutionRole**. Choose **Next**.
4. Role name: `lab-bedrock-lambda-role`. Choose **Create role**.
5. Open the role. On the **Permissions** tab choose **Add permissions > Create inline policy**, switch to **JSON**, and paste the policy below with your values in place of the placeholders.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowOneModelOnly",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:us-east-1:<account-id>:inference-profile/<allowed-inference-profile-id>",
        "arn:aws:bedrock:*::foundation-model/<allowed-model-id>"
      ]
    }
  ]
}
```

6. Choose **Next**, name it `allow-one-bedrock-model`, and choose **Create policy**.

The Converse API is authorised by the `bedrock:InvokeModel` action, and ConverseStream by `bedrock:InvokeModelWithResponseStream`. The second resource uses `*` for the Region because a cross-Region profile can route the call to any Region in its geography.

## 2. Create the function

1. Open **Lambda > Functions > Create function**. Choose **Author from scratch**.
2. Function name: `lab-bedrock-retries`. Runtime: the latest **Python 3.x**. Architecture: **x86_64**.
3. Expand **Change default execution role**, choose **Use an existing role**, and select `lab-bedrock-lambda-role`. Choose **Create function**.
4. On the **Code** tab, replace the contents of `lambda_function.py` with the code below and choose **Deploy**.

```python
import base64
import json
import os

import boto3
from botocore.config import Config

client = boto3.client(
    "bedrock-runtime",
    config=Config(retries={"mode": "adaptive", "max_attempts": 5}, read_timeout=25),
)


def lambda_handler(event, context):
    body = event.get("body")
    if body and event.get("isBase64Encoded"):
        body = base64.b64decode(body).decode()
    payload = json.loads(body) if body else event
    question = payload.get("question", "").strip()
    if not question:
        return {"statusCode": 400, "body": json.dumps({"error": "Send a question."})}

    model_id = os.environ["MODEL_ID"]
    print(json.dumps({"request_id": context.aws_request_id, "model": model_id, "question": question}))

    response = client.converse(
        modelId=model_id,
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"maxTokens": 300},
    )
    result = {
        "answer": response["output"]["message"]["content"][0]["text"],
        "stopReason": response["stopReason"],
        "inputTokens": response["usage"]["inputTokens"],
        "outputTokens": response["usage"]["outputTokens"],
    }
    print(json.dumps({"request_id": context.aws_request_id, "usage": response["usage"]}))
    return {"statusCode": 200, "body": json.dumps(result)}
```

5. Open **Configuration > General configuration > Edit**. Timeout: `0` min `30` sec. Choose **Save**.
6. Open **Configuration > Environment variables > Edit > Add environment variable**. Key: `MODEL_ID`. Value: your allowed inference profile ID. Choose **Save**.

The adaptive mode retries throttling and other temporary errors up to five attempts, with growing waits, and slows the client down when it sees throttling. The 25-second read timeout keeps the call inside the 30-second function timeout.

## 3. Test and read the logs

1. On the **Test** tab, choose **Create new event**. Event name: `ask`. Event JSON:

```json
{"question": "In two sentences, what is an idempotency key?"}
```

2. Choose **Save**, then **Test**. Expand **Details**: `statusCode` is 200 and `body` holds the answer, `stopReason` (`end_turn`) and the input and output token counts.
3. Open **Monitor > View CloudWatch logs**, open the newest log stream, and find the two JSON lines your code printed: the request (model and question) and the usage.

## 4. Prove the IAM limit

1. **Configuration > Environment variables > Edit**. Change `MODEL_ID` to the second (not allowed) inference profile ID. **Save**.
2. On the **Test** tab, run `ask` again. The result is an error of type `AccessDeniedException`, with a message saying the role is not authorized to perform `bedrock:InvokeModel` on that resource. Access errors are not retried, so it fails at once.
3. Set `MODEL_ID` back to the allowed profile ID and **Save**. Run the test again to confirm it works.

## 5. Optional: call it through a function URL with IAM auth

1. **Configuration > Function URL > Create function URL**. Auth type: **AWS_IAM**. **Save**, and copy the URL.
2. Open **AWS CloudShell** and run the following, with your URL in place of the placeholder. It signs the request with your CloudShell credentials (Signature Version 4).

```bash
cat > call_url.py <<'PY'
import json, sys, urllib.request
import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

url = sys.argv[1]
body = json.dumps({"question": "Name one benefit of exponential backoff."})
creds = boto3.Session().get_credentials().get_frozen_credentials()
req = AWSRequest(method="POST", url=url, data=body, headers={"Content-Type": "application/json"})
SigV4Auth(creds, "lambda", "us-east-1").add_auth(req)
r = urllib.request.Request(url, data=body.encode(), headers=dict(req.headers), method="POST")
print(urllib.request.urlopen(r).read().decode())
PY
python3 call_url.py "<function-url>"
```

You should see the JSON body with the answer and token counts. An unsigned `curl` to the same URL returns `403 Forbidden`. If your identity lacks permission to invoke the URL, check the current Lambda documentation on function URL permissions.

## Check your work

- The `ask` test returns an answer with `inputTokens` and `outputTokens`.
- The CloudWatch log stream shows the request line your function printed.
- With the disallowed model ID, the test fails with `AccessDeniedException`.

## Clean up

1. **Lambda > Functions**, select `lab-bedrock-retries`, **Actions > Delete**. This also removes its function URL.
2. **CloudWatch > Log groups**, select `/aws/lambda/lab-bedrock-retries`, **Actions > Delete log group(s)**.
3. **IAM > Roles**, select `lab-bedrock-lambda-role`, **Delete** (its inline policy goes with it).
4. In CloudShell, run `rm -f call_url.py` if you created it.
