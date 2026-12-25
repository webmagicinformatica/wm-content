# Lab: Document a model with a SageMaker model card and read an AWS AI Service Card

**Goal:** Practise AI transparency. Create a **model card** in Amazon SageMaker AI for the loan-approval model from the bias lab: its purpose, intended uses, risk rating, known limits and ethical considerations. Edit it to create a new version, move it through review statuses and see its history. Then read an **AWS AI Service Card**, AWS's own documentation of a service's intended uses and limits, and compare the two.

**Where and cost:** Your own AWS account, in AWS CloudShell and the SageMaker AI console, in US East (N. Virginia) `us-east-1`. The lab takes about 15 minutes. SageMaker model cards are free, and nothing else is created, so the lab costs nothing.

## Before you start

- Sign in as your admin user, not the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Open **CloudShell** from the console's top bar.
- It helps to have done the bias lab first, but you don't need its files.

## Step 1: Write the card's content

A model card is a JSON document with sections. Create one for the loan model:

```bash
cat > card.json <<'EOF'
{
  "model_overview": {
    "model_description": "Predicts whether a personal loan applicant is likely to repay. Used to pre-screen applications.",
    "model_owner": "Credit Risk team",
    "problem_type": "Binary classification"
  },
  "intended_uses": {
    "purpose_of_model": "Pre-screen personal loan applications so that loan officers review the clearest cases faster.",
    "intended_uses": "Advisory only. A loan officer makes every final decision. Not for business loans or applicants under 18.",
    "factors_affecting_model_efficiency": "Trained on 2023-2025 applications; performance drops for applicant groups with little training data.",
    "risk_rating": "High",
    "explanations_for_risk_rating": "Decisions affect people's access to credit, a regulated area with fairness obligations."
  },
  "additional_information": {
    "ethical_considerations": "Subgroup audit found recall of 60% for group B against 90% for group A (disparate impact 0.65). Group B cases go to human review until the model is retrained.",
    "caveats_and_recommendations": "Monitor per-group recall and approval rates monthly. Retrain with more representative data before using the model without human review."
  }
}
EOF
python3 -m json.tool card.json > /dev/null && echo "valid JSON"
```

Each section answers a question a reviewer, an auditor or a new team member would ask: what is it, what is it for, what is it **not** for, how risky is it, and what do we know about its weaknesses.

## Step 2: Create the model card

```bash
aws sagemaker create-model-card --model-card-name loan-screening-model \
  --content file://card.json --model-card-status Draft --query ModelCardArn --output text
aws sagemaker describe-model-card --model-card-name loan-screening-model \
  --query '[ModelCardName, ModelCardStatus, ModelCardVersion]' --output text
```

Output: the card's ARN, then `loan-screening-model  Draft  1`.

## Step 3: Look at it in the console

1. In the console search bar, type `SageMaker` and open **Amazon SageMaker AI**.
2. In the left menu, find **Governance** and choose **Model cards**. (If the menu has changed, search the SageMaker AI console for "model cards".)
3. Open `loan-screening-model`. Read the sections you wrote: **Model overview**, **Intended uses** with the risk rating **High**, and **Additional information**.
4. Notice the sections you left empty, such as training details and evaluation details. For a model trained in SageMaker, the card can link to the model and fill in training and evaluation information automatically.

## Step 4: Send it for review and see the versions

A model card has a status that follows your review process: **Draft**, **Pending review**, **Approved** and **Archived**. Edits to the **content** create a new version, so the history is kept; changing only the **status** doesn't. Content and status are changed in separate calls.

First, the author adds a sentence to the caveats after a colleague's comment, and saves the change as version 2:

```bash
sed -i 's/without human review."/without human review. Do not use it for applicants under 21, who are missing from the training data."/' card.json
aws sagemaker update-model-card --model-card-name loan-screening-model --content file://card.json \
  --query ModelCardArn --output text > /dev/null
```

Then the card goes for review and is approved:

```bash
aws sagemaker update-model-card --model-card-name loan-screening-model --model-card-status PendingReview \
  --query ModelCardArn --output text > /dev/null
aws sagemaker update-model-card --model-card-name loan-screening-model --model-card-status Approved \
  --query ModelCardArn --output text > /dev/null
aws sagemaker list-model-card-versions --model-card-name loan-screening-model \
  --query 'ModelCardVersionSummaryList[].[ModelCardVersion, ModelCardStatus]' --output text
```

You see two versions: version 1, and version 2 with the status `Approved`. The two status changes didn't add versions; the content edit did. Refresh the console page: the card shows **Approved**. In a real team, the reviewer is someone other than the author, and IAM permissions decide who may approve.

## Step 5: Read an AWS AI Service Card

AWS publishes **AI Service Cards** for some of its own AI services and models. Each one describes intended use cases, limitations, how AWS designed and tested the service responsibly, and best practices for customers.

1. In a new browser tab, search the web for `AWS AI Service Cards`, and open the AWS page that lists them (under AWS's Responsible AI resources).
2. Open the card for **Amazon Rekognition face matching**, or for an **Amazon Nova** model.
3. Find three things and note them down:
   - one **intended use case**,
   - one **limitation** or situation where the service performs worse,
   - one **best practice** AWS asks customers to follow (for example a confidence threshold or human review).

## Step 6: Compare the two

Write two sentences:

- How is a model card (written by **you** for **your** model) different from an AI Service Card (written by **AWS** for **its** service)?
- Under the shared responsibility model, which of the two documents would an auditor ask **you** for?

A good answer: the AI Service Card tells you how AWS built and tested its service and how to use it responsibly; the model card documents your own model and how you use it. The auditor asks you for your model card, and checks that you followed the Service Card's best practices when you use an AWS AI service.

## Check your work

- `list-model-card-versions` shows two versions, the latest one `Approved`.
- The console shows the card with the risk rating **High** and your ethical considerations.
- You noted an intended use, a limitation and a best practice from an AI Service Card.

## Clean up

```bash
aws sagemaker delete-model-card --model-card-name loan-screening-model
rm -f card.json
```

## Troubleshooting

- **`ValidationException` on `create-model-card`**: the content didn't match the model card schema; check `card.json` is exactly as in Step 1 (keys are lower case with underscores).
- **`ValidationException` on `update-model-card`**: send the content and the status in separate calls, as above.
- **`sed` changed nothing**: check `card.json` with `cat card.json`; edit the caveats line with `nano card.json` instead.
- **You want to keep a card but stop changes to it**: set its status to **Archived**, which means no more updates should be made.
- **You can't find Model cards in the console**: the CLI commands do everything in this lab; the console step is only for looking.
