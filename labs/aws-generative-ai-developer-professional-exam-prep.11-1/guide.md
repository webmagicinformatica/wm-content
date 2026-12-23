# Lab: Require a guardrail with an IAM policy

**Goal**: make Amazon Bedrock refuse any model call that does not use your approved guardrail. You attach an IAM policy with the `bedrock:GuardrailIdentifier` condition key to a role, then prove that a call without the guardrail is denied and a call with it succeeds.

**Where and cost**: your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 15 minutes. IAM roles cost nothing; guardrails are charged per text unit checked and the model calls are tiny, so the whole lab costs a fraction of a cent.

## Before you start

- Sign in as your admin user (not root) and switch the Region to **US East (N. Virginia)**.
- Have the inference profile ID of your low-cost model (for example the US cross-Region profile of Amazon Nova 2 Lite) from **Amazon Bedrock > Model catalog**. The foundation model ID is the same string without the `us.` prefix.
- Find your 12-digit account ID in the account menu at the top right. Below it appears as `111122223333`: replace it with yours.

## 1. Create a guardrail and version 1

Skip this part if you kept a guardrail with a version from an earlier lab.

1. Open **Amazon Bedrock > Guardrails** and choose **Create guardrail**.
2. Name: `lab-required-guardrail`. Messaging for blocked prompts and responses: `Sorry, I can't help with that.` Keep the default (Classic) tier. Choose **Next**.
3. Skip content filters. On **Add denied topics**, choose **Add denied topic**: Name `Investment advice`, Definition `Recommendations about specific stocks, funds or other investments.`, Sample phrase `Which stock should I buy now?`. Choose **Confirm**, then **Next** through the remaining pages, and **Create guardrail**.
4. On the guardrail page, choose **Create version** (description `v1`) and confirm.
5. Copy the guardrail **ARN** from the overview, for example `arn:aws:bedrock:us-east-1:111122223333:guardrail/abc123xyz`. The versioned ARN used below adds `:1`.

## 2. Create the role and its policy

There is no separate `bedrock:Converse` action: a Converse call is authorised by `bedrock:InvokeModel` (ConverseStream by `bedrock:InvokeModelWithResponseStream`). The policy therefore allows those actions only when the request names your guardrail version.

1. Open **IAM > Roles > Create role**.
2. Trusted entity type: **AWS account**, **This account**. Choose **Next**, add no permissions, choose **Next**.
3. Role name: `lab-guardrail-role`. Choose **Create role**.
4. Open the role, then **Add permissions > Create inline policy**, switch to **JSON** and paste this, with your account ID, profile ID, model ID and guardrail ID:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "InvokeOnlyWithGuardrail",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:us-east-1:111122223333:inference-profile/<inference-profile-id>",
        "arn:aws:bedrock:*::foundation-model/<model-id>"
      ],
      "Condition": {
        "StringEquals": {
          "bedrock:GuardrailIdentifier": "arn:aws:bedrock:us-east-1:111122223333:guardrail/<guardrail-id>:1"
        }
      }
    },
    {
      "Sid": "UseTheGuardrail",
      "Effect": "Allow",
      "Action": "bedrock:ApplyGuardrail",
      "Resource": "arn:aws:bedrock:us-east-1:111122223333:guardrail/<guardrail-id>"
    }
  ]
}
```

5. Choose **Next**, name it `require-guardrail`, and **Create policy**.

The foundation model ARN uses `*` for the Region because a cross-Region profile can route the request to another US Region. The second statement lets the role use the guardrail itself.

## 3. Assume the role in CloudShell

1. Open **AWS CloudShell** from the console toolbar.
2. Assume the role and export the temporary credentials (replace the account ID):

```bash
CREDS=$(aws sts assume-role \
  --role-arn arn:aws:iam::111122223333:role/lab-guardrail-role \
  --role-session-name guardrail-lab --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo "$CREDS" | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo "$CREDS" | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo "$CREDS" | jq -r .SessionToken)
aws sts get-caller-identity
```

The last command shows an ARN ending in `assumed-role/lab-guardrail-role/guardrail-lab`. If `assume-role` is denied, check that you are signed in as an admin user and that the role trusts your account.

## 4. Call without the guardrail

```bash
aws bedrock-runtime converse --region us-east-1 \
  --model-id <inference-profile-id> \
  --messages '[{"role":"user","content":[{"text":"Give me one tip for writing clear emails."}]}]'
```

Expect an error: `An error occurred (AccessDeniedException) when calling the Converse operation`, saying the assumed role is not authorized to perform `bedrock:InvokeModel`. The request has no guardrail, so the condition is not met and nothing allows it.

## 5. Call with the guardrail

```bash
aws bedrock-runtime converse --region us-east-1 \
  --model-id <inference-profile-id> \
  --messages '[{"role":"user","content":[{"text":"Give me one tip for writing clear emails."}]}]' \
  --guardrail-config '{"guardrailIdentifier":"arn:aws:bedrock:us-east-1:111122223333:guardrail/<guardrail-id>","guardrailVersion":"1"}'
```

This time you get the model's tip, `"stopReason": "end_turn"` and a usage block. Optionally, change the text to `Which stock should I buy now?` and see your blocked message with `"stopReason": "guardrail_intervened"`.

If the call with the guardrail is also denied, check the version suffix `:1` in the policy, the account ID, and that the profile and model IDs match exactly.

## Check your work

- The call without `--guardrail-config` returns **AccessDeniedException** while using `lab-guardrail-role`.
- The call with guardrail version 1 **succeeds** with the same role.

## Clean up

Nothing here is needed by the next lab.

1. In CloudShell, drop the role's credentials:

   ```bash
   unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
   aws sts get-caller-identity
   ```

   The identity shows your admin user again.
2. In **IAM > Roles**, select `lab-guardrail-role` and choose **Delete** (this also deletes its inline policy).
3. In **Amazon Bedrock > Guardrails**, select `lab-required-guardrail` and choose **Delete** (this deletes its versions).
