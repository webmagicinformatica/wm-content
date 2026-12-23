# Lab: Build a versioned support-reply prompt in Prompt Management and call it from code

**Goal:** Store the Ridgeway Gear reply prompt in Amazon Bedrock Prompt Management with variables, create two versions, and call each version from Python by its ARN.

**Where and cost:** Your own AWS account, in the Amazon Bedrock console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes. Prompt Management has no hourly cost; the test calls to Nova Lite cost a fraction of a US cent.

## Before you start

- You are signed in as your admin user with the Region set to us-east-1.
- This lab uses **Nova Lite**, which Prompt Management supports in us-east-1.

## Step 1: Create the prompt

1. Open **Amazon Bedrock** and choose **Prompt Management** in the left menu (under **Build** or **Builder tools**).
2. Choose **Create prompt**. Name it `ridgeway-reply`, add the description `Support reply for Ridgeway Gear`, and choose **Create**.
3. In the prompt builder:
   - **Model:** choose **Nova Lite**.
   - **System instructions:** `You write replies for the Ridgeway Gear help desk. Follow the policy exactly. Be warm and brief: at most 90 words. Never promise anything the policy does not allow.`
   - **Message (user):**

     ```text
     Policy: {{policy}}

     Customer email: {{customer_email}}

     Write the reply.
     ```

   - Under **Inference configuration**, set **Temperature** to `0.2` and **Max tokens** to `400`.
4. The console detects `{{policy}}` and `{{customer_email}}` as variables. Choose **Save draft**.

## Step 2: Test and create version 1

1. In the **Test** panel, fill in the variables:
   - **policy:** `Unworn footwear can be returned within 30 days for a full refund. Worn footwear can't be returned but may be covered by the 1-year warranty for defects.`
   - **customer_email:** `I bought trail shoes three weeks ago and wore them twice. They rub my heel. Can I get my money back?`
2. Choose **Run**. The reply should say a refund isn't possible for worn shoes and mention the warranty only for defects.
3. Try a second email: `My new boots arrived yesterday, still in the box, but they are the wrong size. What can I do?` The reply should offer a return.
4. If a reply breaks the policy, tighten the system instructions and run again. When both are right, choose **Create version**. This is version 1.

## Step 3: Change the tone and create version 2

1. In the draft, add this to the system instructions: `Start with one sentence that thanks the customer by name if a name is given, and end by offering further help.`
2. Run both test emails again, plus this one: `Hi, it's Sam. My boots are unworn but I bought them 40 days ago. Can I return them?`
3. Choose **Create version** to create version 2.
4. On the prompt's page, open **Versions**. Copy the ARN of each version. A version ARN ends in `:1` or `:2`, for example `arn:aws:bedrock:us-east-1:111122223333:prompt/ABCDE12345:2` (the prompt ID is 10 characters).

## Step 4: Call a version from code

1. Open **CloudShell** and create `prompt_call.py`:

   ```python
   import sys
   import boto3

   PROMPT_ARN = "PASTE-THE-VERSION-2-ARN-HERE"
   client = boto3.client("bedrock-runtime", region_name="us-east-1")

   email = sys.argv[1] if len(sys.argv) > 1 else "Hi, it's Sam. My boots are unworn but I bought them 40 days ago. Can I return them?"
   policy = ("Unworn footwear can be returned within 30 days for a full refund. Worn footwear can't be "
             "returned but may be covered by the 1-year warranty for defects.")

   response = client.converse(
       modelId=PROMPT_ARN,
       promptVariables={"customer_email": {"text": email}, "policy": {"text": policy}},
   )
   print("".join(b.get("text", "") for b in response["output"]["message"]["content"]))
   print("usage:", response["usage"])
   ```

2. Paste your version 2 ARN, then run `python3 prompt_call.py`. The reply should thank Sam by name and decline the late return politely.

When `modelId` is a prompt ARN, the model, system instructions and inference settings come from the stored prompt, so the call passes only the variables. Converse refuses `system`, `inferenceConfig`, `toolConfig` and `additionalModelRequestFields` when `modelId` is a prompt, so don't add them. Calling a prompt also needs the `bedrock:RenderPrompt` permission, which your admin user already has.

## Step 5: Switch versions

1. Change the ARN's last character from `2` to `1` and run the script again. The reply no longer starts by thanking Sam.
2. Switch it back to `2`.

Pinning a version means a teammate can edit the draft, or create version 3, without changing what your application sends. You move the application to a new version on purpose, after testing it.

## Check your work

- `ridgeway-reply` shows two versions under **Versions**.
- `prompt_call.py` returns a reply with the variables filled in for both version 1 and version 2, and you can see the tone difference.

## Clean up

Keep the prompt: Prompt Management has no hourly cost, and the final lab lists it for deletion. To delete it now instead, open **Prompt Management**, select `ridgeway-reply` and choose **Delete**. Keep `prompt_call.py` in CloudShell.
