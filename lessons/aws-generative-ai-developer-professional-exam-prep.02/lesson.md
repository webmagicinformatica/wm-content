# A GenAI lab account: Bedrock access, budgets, one Region and CloudShell

A developer tries a new model on a Friday, leaves a loop running over the weekend, and finds a surprise on Monday's bill. Generative AI labs are cheap when you use small models and short prompts, but only if the account around them is set up with care. Here you prepare one AWS account for hands-on practice: a safe identity, a cost alert, one Region, access to Amazon Bedrock, and a browser shell to run code from.

## Use a sandbox account and a non-root identity

Use a personal or sandbox account, never a production account. Experiments create resources, change settings and occasionally go wrong; a separate account keeps that away from real workloads and real data.

Inside that account, do not work as the **root user**. Root can do everything, including closing the account, and it cannot be limited by IAM policies. Sign in instead as an administrator user or, better, as a user in **IAM Identity Center** with an administrator permission set. Protect root with MFA and put it away.

## AWS Budgets: an alarm, not a cap

Create a small **monthly cost budget** in **AWS Budgets**, for example US$10, with email alerts at 50%, 80% and 100% of actual spend.

A budget alert is a smoke alarm, not a sprinkler: it tells you about the fire, you still have to put it out. An alert does not stop any service. Billing data also arrives with a delay of hours, so a fast-running loop can pass the threshold before the email lands. Budget actions can apply a restrictive policy automatically, but the safest protection is still habit: small models, short runs, and clean-up at the end of every lab.

## What Amazon Bedrock costs, in one line

For on-demand use, Amazon Bedrock charges **per input token and per output token** (or per image for image models). There is no hourly charge for calling a serverless model. A lab that sends a few short prompts to a small model costs a fraction of a cent. Prices differ by model and change over time, so check the current Amazon Bedrock pricing page before you rely on a figure.

## Model access today

You no longer request each model one by one on a model access page. Serverless models in commercial Regions are available to an account whose **IAM permissions allow them**. Some providers ask for use-case details once before first use (Anthropic models are an example). Who may call which model is decided by:

- **IAM policies**: actions such as `bedrock:InvokeModel` (which also authorises Converse calls; there is no separate Converse action) on specific foundation model and inference profile ARNs
- **Service control policies (SCPs)** in AWS Organizations: a guardrail that can deny models or Regions for every account below it

## One Region, model IDs and inference profile IDs

Pick **US East (N. Virginia) us-east-1** and stay there. Model availability differs by Region, and resources created in one Region are invisible in another, which makes clean-up easy to miss.

In the console, open **Amazon Bedrock > Model catalog**. Each model has a **model ID** (the provider and model name with a version). Many newer models are called through an **inference profile ID** instead, which adds a geography prefix:

| Prefix | What it does |
|---|---|
| `us.` | Cross-Region inference that keeps processing inside US Regions |
| `global.` | Routes requests to any supported commercial Region, usually at a lower price |

You pass either kind of ID as the `modelId` in an API call. Copy IDs from the model catalog rather than typing them from memory; they change as new versions arrive.

## AWS CloudShell

**AWS CloudShell** is a browser-based shell you open from the console toolbar. It is already signed in as the identity you used for the console, in the Region you have selected, with the AWS CLI, Python 3 and the **boto3** library installed. Your home directory persists between sessions in each Region. Nothing to install, no access keys on your laptop.

## Worked example: first contact from CloudShell

Confirm who you are, list the inference profiles, then call a model with the `bedrock-runtime` client:

```bash
aws sts get-caller-identity
aws bedrock list-inference-profiles --region us-east-1 \
  --query "inferenceProfileSummaries[].inferenceProfileId"
```

The first command returns your account and an ARN; it should name a user or an assumed role, not `root`. The second lists the profile IDs you can copy.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
response = client.converse(
    modelId="<inference-profile-id>",  # copy it from the model catalog
    messages=[{"role": "user", "content": [{"text": "Say hello in one sentence."}]}],
)
print(response["output"]["message"]["content"][0]["text"])
print(response["stopReason"], response["usage"])
```

If you see `AccessDeniedException`, check your IAM permissions, any SCP, and whether the provider needs its one-time use-case details.

## Try it

1. Sign in as a non-root administrator and switch the Region to us-east-1.
2. Open **Billing and Cost Management > Budgets** and create a monthly cost budget of US$10 with three email alerts.
3. Open **Amazon Bedrock > Model catalog**, choose a low-cost text model such as Amazon Nova 2 Lite and copy its US inference profile ID.
4. Open AWS CloudShell and run `aws sts get-caller-identity`.
5. Clean up: nothing to delete; keep the budget for later practice.

## Exam tips

- "Which control decides whether a team can call a model?" points to **IAM policies and SCPs**, not a console request page.
- An inference profile ID (with a `us.` or `global.` prefix) is a valid `modelId`; the IAM policy must allow the profile and the model.
- On-demand Bedrock cost scales with **tokens**, so prompt length and output length drive the bill.
- AWS Budgets and AWS CloudShell are on the guide's out-of-scope list: lab tools here, not exam answers.

## Key terms

- **Root user**: the account's original identity with unrestricted access; use it only for rare account tasks.
- **AWS Budgets**: alerts when cost or usage passes a threshold; it does not stop spending.
- **Token**: a small piece of text a model reads or writes; the unit of on-demand pricing.
- **Inference profile**: an ID that routes model requests across Regions in a geography or globally.
- **AWS CloudShell**: a signed-in browser shell with the AWS CLI and Python.
