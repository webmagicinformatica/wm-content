# Lab: Give a role access to one Bedrock model only

**Goal:** Create an IAM policy that lets a role call one foundation model, Amazon Nova Micro in us-east-1, and nothing else. Then use the IAM policy simulator to show that Nova Micro is allowed and Nova Pro is denied. This applies least privilege to an AI application.

**Where and cost:** Your own AWS account, in the AWS console in your browser. It takes about 12 minutes. IAM roles, IAM policies and the policy simulator cost nothing. The lab never calls a model, so you pay no tokens.

**Before you start**

- Sign in as your admin user (IAM Identity Center or IAM), not the root user.
- Keep the `helpdesk-agent` files in CloudShell, `helpdesk-guardrail`, the knowledge base and its buckets from the earlier labs. The invocation logging lab later in this section uses them, then cleans up the course.
- You do not need model access for this lab, because the simulator evaluates permissions without calling the model.

## Find the two model ARNs

An ARN (Amazon Resource Name) is the unique identifier of an AWS resource. Foundation model ARNs have an empty account field, so you see two colons in a row.

1. In the top bar, confirm the Region is **US East (N. Virginia) us-east-1**.
2. Open **Amazon Bedrock** and go to the model catalog. Open **Amazon Nova Micro** and note its model ID. At the time of writing it is `amazon.nova-micro-v1:0`.
3. Do the same for **Amazon Nova Pro**. At the time of writing it is `amazon.nova-pro-v1:0`.
4. Your two ARNs are:

```text
arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0
arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-pro-v1:0
```

If the console shows a different model ID, use the ID it shows.

## Create the policy

A note on actions: there is no separate IAM action for the Converse API. A `Converse` call is authorised by `bedrock:InvokeModel`, and `ConverseStream` is authorised by `bedrock:InvokeModelWithResponseStream`. So this policy allows `bedrock:InvokeModel` only. It covers both InvokeModel and Converse calls to Nova Micro. To confirm the current action names, check the Service Authorization Reference for Amazon Bedrock.

1. Open **IAM** and choose **Policies > Create policy**.
2. In **Policy editor**, switch from **Visual** to **JSON**.
3. Replace the contents with:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "InvokeNovaMicroOnly",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0"
    }
  ]
}
```

4. Check the panel under the editor. It should show no security warnings, errors or suggestions. Choose **Next**.
5. Fill in the details:
   - **Policy name:** `bedrock-nova-micro-invoke`
   - **Description:** `Invoke Amazon Nova Micro in us-east-1 only`
6. Choose **Create policy**. A green banner confirms it was created.

## Create the role

1. In IAM, choose **Roles > Create role**.
2. Set the trusted entity:
   - **Trusted entity type:** **AWS account**
   - **An AWS account:** **This account**
3. Choose **Next**.
4. On **Add permissions**, search for `bedrock-nova-micro-invoke` and tick its checkbox. Select nothing else. Choose **Next**.
5. **Role name:** `bedrock-nova-micro-only`. Review the trust policy. Its principal should be your own account.
6. Choose **Create role**.

## Test with the policy simulator

1. Open the IAM Policy Simulator from the IAM dashboard (it is under **Tools**). It opens in a new tab.
2. In the left panel, set the dropdown to **Roles** and select `bedrock-nova-micro-only`. Its one policy appears ticked.
3. On the right:
   - **Select service:** **Amazon Bedrock**
   - **Select actions:** `InvokeModel`
4. In the results table, expand the **InvokeModel** row. In the **Resource** field, paste the Nova Micro ARN.
5. Choose **Run Simulation**. The result should show **allowed**.
6. Replace the resource with the Nova Pro ARN and choose **Run Simulation** again. The result should show **denied**. Expand the row to see the reason: the request is implicitly denied because no statement matched.

"Implicitly denied" means nothing allows the request. Everything in IAM is denied by default. An explicit deny would come from a `Deny` statement, and you did not need one here.

**CLI fallback (optional).** If you already have the AWS CLI configured on your own computer with your admin credentials, you can run the same check from there. Replace `111122223333` with your account ID:

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:role/bedrock-nova-micro-only \
  --action-names bedrock:InvokeModel \
  --resource-arns \
    arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0 \
    arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-pro-v1:0 \
  --query 'EvaluationResults[].[EvalResourceName,EvalDecision]' \
  --output table
```

You should see a two-row table: the Nova Micro ARN with `allowed`, and the Nova Pro ARN with `implicitDeny`.

**A note for real applications:** if an application calls a model through a cross-Region inference profile, the policy must also allow the inference profile ARN and the matching foundation model ARNs. For the details, check the current Amazon Bedrock documentation on inference profiles.

## Write your least-privilege sentence

Write one sentence in your notes. For example:

*"An application that assumes `bedrock-nova-micro-only` can invoke only Nova Micro in us-east-1. If its credentials leak, they cannot be used to run more expensive models or call any other Bedrock or AWS API."*

## Check your work

- The policy simulator shows **allowed** for `InvokeModel` on the Nova Micro ARN.
- The policy simulator shows **denied** (implicitly denied) for `InvokeModel` on the Nova Pro ARN.
- The role `bedrock-nova-micro-only` has exactly one permissions policy, `bedrock-nova-micro-invoke`.
- Your least-privilege sentence is written down.

## Clean up

The next lab does not need this role or policy. Delete the role first, so that the policy is no longer attached.

1. **IAM > Roles**: select `bedrock-nova-micro-only`, choose **Delete**, type the role name to confirm, and choose **Delete**.
2. **IAM > Policies**: set the filter to **Customer managed**, select `bedrock-nova-micro-invoke`, choose **Delete**, type the policy name to confirm, and choose **Delete**.

Keep your agent, guardrail, knowledge base, buckets and budget. The invocation logging lab uses the agent and then cleans up everything.
