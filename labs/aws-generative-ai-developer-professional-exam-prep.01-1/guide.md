# Lab: Prepare your account and call Amazon Bedrock from CloudShell

**Goal:** set up a cost alert, find the ID of a low-cost model, confirm you are not working as root, and make your first Amazon Bedrock call from AWS CloudShell, reading the answer, the stop reason and the token usage.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. AWS Budgets alerts and CloudShell have no charge for this use (check the current pricing pages). The two model calls use a few dozen tokens on a low-cost model and cost a fraction of a cent.

**Before you start:**

- Sign in to a personal or sandbox account (not production) as an administrator user or an IAM Identity Center user, not as the root user.
- Have an email address ready for budget alerts.

## Create a monthly cost budget

1. In the console search bar, type `Budgets` and open **Billing and Cost Management > Budgets**.
2. Choose **Create budget**.
3. Under **Budget setup**, choose **Customize (advanced)**. Under **Budget types**, choose **Cost budget**, then **Next**.
4. Set the budget details:
   - **Budget name:** `genai-lab-monthly`
   - **Period:** Monthly
   - **Budget renewal type:** Recurring budget
   - **Budgeting method:** Fixed
   - **Enter your budgeted amount:** `10` (US$)
5. Choose **Next**. On the alerts page choose **Add an alert threshold** and enter:
   - **Threshold:** `50`, **% of budgeted amount**
   - **Trigger:** Actual
   - **Email recipients:** your email address
6. Choose **Add an alert threshold** twice more and create the same alert with thresholds `80` and `100`.
7. Choose **Next**, skip **Attach actions**, choose **Next** again, review, and choose **Create budget**.

Console labels can differ slightly as the page is updated; the values are what matter. Remember that this budget only sends emails. It does not stop any spending.

## Find a low-cost model and its inference profile ID

1. Use the Region picker in the top bar to choose **US East (N. Virginia) us-east-1**.
2. Open **Amazon Bedrock** and choose **Model catalog** in the navigation pane.
3. Filter or search for **Amazon Nova 2 Lite** (or another low-cost text model) and open it.
4. Find its **US cross-Region inference profile ID** (it starts with `us.`) and copy it. If the model page does not show it, open the **Cross-region inference** page in the Bedrock navigation pane and copy the ID from the list.

You will paste this ID in the next steps. Use the ID exactly as shown; do not type it from memory.

## Confirm your identity in CloudShell

1. Choose the **CloudShell** icon in the console top bar (or search for `CloudShell`). Wait for the prompt to appear. Check that the Region shown is us-east-1.
2. Run:

```bash
aws sts get-caller-identity
```

You should see JSON with `UserId`, `Account` and `Arn`. The `Arn` must end in a user name (`:user/...`) or an assumed role (`:assumed-role/...`). If it ends in `:root`, sign out and sign back in as an administrator user before you continue.

If you could not find the profile ID in the console, list the profiles here and copy the Nova 2 Lite one:

```bash
aws bedrock list-inference-profiles --region us-east-1 \
  --query "inferenceProfileSummaries[].inferenceProfileId" --output text
```

## Call the model with the Converse API

1. Save the ID in a variable (replace the placeholder with the ID you copied):

```bash
MODEL_ID="<inference-profile-id>"
```

2. Send a one-sentence message:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id "$MODEL_ID" \
  --messages '[{"role": "user", "content": [{"text": "Explain what Amazon Bedrock is in one sentence."}]}]'
```

The response is JSON. Find three parts:

- `output.message.content[0].text`: the model's sentence.
- `stopReason`: `end_turn`, meaning the model finished on its own.
- `usage`: `inputTokens`, `outputTokens` and `totalTokens`. These numbers are what you pay for.

If you get `AccessDeniedException`, check that your identity's IAM policy allows `bedrock:InvokeModel` (or administrator access), that no service control policy blocks the model, and that the provider does not need one-time use-case details. A `ValidationException` about the model ID usually means a typo or the wrong Region.

## Cut the answer short with maxTokens

Run the same call with a low output limit and a longer request:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id "$MODEL_ID" \
  --messages '[{"role": "user", "content": [{"text": "Explain what Amazon Bedrock is in three paragraphs."}]}]' \
  --inference-config maxTokens=20 \
  --query '{text: output.message.content[0].text, stop: stopReason, usage: usage}'
```

The text stops mid-sentence, `stop` shows `max_tokens`, and `outputTokens` is 20 or just under it. The model did not finish; your limit ended the answer. In an application, `max_tokens` is the signal to raise the limit or ask for a shorter answer.

## Check your work

- **Billing and Cost Management > Budgets** lists `genai-lab-monthly`, and opening it shows three alerts (50%, 80% and 100% of actual spend).
- `aws sts get-caller-identity` shows a user or assumed-role ARN, not root.
- The first `converse` call returned text with `stopReason` `end_turn` and a `usage` block; the second returned `max_tokens`.

## Clean up

Nothing to delete. Keep the budget for the labs that follow; it costs nothing and keeps watching your spend. The two calls cost a fraction of a cent. You can close CloudShell; the `MODEL_ID` variable is lost when the session ends, so copy the ID somewhere for the next labs.
