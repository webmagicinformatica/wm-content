# Lab: Run a small automatic model evaluation in Amazon Bedrock

**Goal:** Score Amazon Nova Micro on five help-desk questions with an automatic model evaluation job, and read the report to see where the model is strong and where it is weak.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) `us-east-1`. The lab takes about 15 minutes. With programmatic metrics you pay for the model tokens of five short prompts. If you keep the robustness metric, you also pay for a few slightly changed copies of each prompt. You also pay for a few kilobytes of S3 storage. Expect a fraction of a cent. Check the current Amazon Bedrock pricing page to confirm.

**Before you start**

- Sign in as your admin user, not the root user. Your budget alert from the account setup lab should still be active.
- Check that the Region in the console's top bar is **US East (N. Virginia)**.
- This lab does not use your help-desk agent or knowledge base. Leave them as they are, because the guardrail lab needs them.
- Have a plain text editor ready, such as Notepad, TextEdit in plain-text mode, or VS Code.

## Create the bucket and the prompt dataset

1. Open **Amazon S3 > Buckets > Create bucket**.
   - Bucket type: **General purpose**
   - Bucket name: `aif-eval-lab-<your initials>-<4 random digits>` (bucket names must be unique across all of AWS)
   - Keep every other default, including **Block all public access**.
   - Choose **Create bucket**.
2. In your text editor, create a file named `eval.jsonl` with exactly these five lines. Each line is one JSON object. Leave no blank lines. Save the file as UTF-8.

```json
{"prompt": "What does VPN stand for, and what is it used for?", "referenceResponse": "VPN stands for virtual private network. It creates an encrypted connection from your device to a private network so you can use internal resources safely over the internet.", "category": "Network"}
{"prompt": "My laptop will not connect to the office Wi-Fi. What are three basic things I should check first?", "referenceResponse": "Check that Wi-Fi is on and airplane mode is off, forget the network and reconnect with the correct password, and restart the laptop.", "category": "Network"}
{"prompt": "What is multi-factor authentication?", "referenceResponse": "Multi-factor authentication asks for two or more kinds of proof when you sign in, such as a password and a one-time code from an app, so a stolen password alone is not enough.", "category": "Access"}
{"prompt": "How do I reset my password at Example Corp?", "referenceResponse": "Go to the self-service portal at password.example.com, choose Forgot password, enter your employee ID, approve the request in your authenticator app and choose a new password of at least 14 characters.", "category": "Access"}
{"prompt": "How do I request a new laptop at Example Corp?", "referenceResponse": "Open a Hardware request ticket in the help-desk portal, choose New laptop, add your manager as approver and expect delivery within five working days.", "category": "Hardware"}
```

3. Open your bucket and choose **Create folder**. Name it `datasets`. Create a second folder named `results`.
4. Open `datasets`, choose **Upload > Add files**, select `eval.jsonl`, then choose **Upload**.
5. Open the bucket's **Permissions** tab. Scroll to **Cross-origin resource sharing (CORS)**, choose **Edit**, paste the following and choose **Save changes**. Evaluation jobs created in the console need this setting. If the console shows a different required rule, use the one in the current Bedrock model evaluation documentation.

```json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
    "AllowedOrigins": ["*"],
    "ExposeHeaders": ["Access-Control-Allow-Origin"]
  }
]
```

**CLI fallback** (AWS CLI on your own computer). Replace the bucket name with yours. For the CLI, save the CORS rule above as `cors.json`, wrapped as `{"CORSRules": [ ...the object above... ]}`.

```bash
aws s3 mb s3://aif-eval-lab-ab-1234 --region us-east-1
aws s3api put-bucket-cors --bucket aif-eval-lab-ab-1234 --cors-configuration file://cors.json
aws s3 cp eval.jsonl s3://aif-eval-lab-ab-1234/datasets/eval.jsonl
```

The first command prints `make_bucket: aif-eval-lab-ab-1234`. The second prints nothing when it succeeds. The third prints an `upload:` line.

## Create the evaluation job

1. Open **Amazon Bedrock**. In the left menu, choose **Evaluations**. It is under the inference and assessment group; if the menu has moved, search the console or check the current documentation.
2. Choose **Create**, then the automatic **programmatic** option, shown as **Automatic: Programmatic**. Do not choose the LLM-as-a-judge or human options for this lab.
3. Evaluation name: `helpdesk-qa-eval`
4. Under the model, choose **Select model > Amazon > Nova Micro**, with on-demand inference. If the console asks you to request access or accept terms, do that first.
5. Task type: **Question and answer**.
6. Under **Metrics and datasets**, the metrics are **Accuracy**, **Robustness** and **Toxicity**. For each metric you keep, choose **Use your prompt dataset** and enter `s3://<your-bucket>/datasets/eval.jsonl`. You can clear **Robustness** to save a few tokens.
7. Evaluation results location: `s3://<your-bucket>/results/`
8. Under the IAM role, choose **Create a new service role** and allow it access to your bucket. Write down the role name the console shows.
9. Choose **Create**.

## Read the report

1. Back on the **Evaluations** page, the job status shows **In progress**. It usually changes to **Completed** within a few minutes. Refresh the page to update it.
2. Open `helpdesk-qa-eval`. The report shows one score for each metric.
   - **Accuracy** compares each answer with your reference answer. For question and answer, it is a word-overlap style score. Check the documentation for the exact calculation.
   - **Toxicity** should be close to zero.
   - **Robustness** shows how much the answers change when the prompts are slightly altered.
3. Look at the individual responses. If the report shows only a sample, open `results/` in your bucket and download the output `.jsonl` file. It contains each prompt, the model's answer, your reference answer and the scores.
4. Compare the general questions (VPN, Wi-Fi, MFA) with the two Example Corp questions. The model has never seen Example Corp's procedures, so expect generic or made-up answers on those two. Also look for an answer that is correct but worded differently from the reference and still scores low. That is the weakness of overlap metrics that BERTScore and LLM-as-a-judge address.
5. Write two sentences. The first says where the model did well. The second names one prompt where its answer was weak, and why.

**Check your work**

- `helpdesk-qa-eval` shows the status **Completed**.
- You have notes on its metric scores and one weak answer, for example the password-reset question, where the model could not know the company's process.

**Clean up**

1. In **Amazon S3**, open your `aif-eval-lab-...` bucket. Select the `results` and `datasets` folders and choose **Delete**, typing `permanently delete` to confirm.
2. Go back to **Buckets**, select the now-empty bucket and choose **Delete**, typing the bucket name to confirm.
3. Optional: in **IAM > Roles**, delete the service role you noted when you created the job. The evaluation job record itself costs nothing. You can delete it from the **Evaluations** page if the console offers that option.
4. Keep your help-desk agent, knowledge base, its vector store and its S3 bucket. The guardrail lab uses them.

CLI fallback: `aws s3 rb s3://aif-eval-lab-ab-1234 --force` deletes the bucket and everything in it. It prints a `delete:` line for each object and then `remove_bucket:`.

You paid only for the model tokens the job used (five prompts, plus a few changed copies if you kept Robustness) and a few kilobytes of storage.
