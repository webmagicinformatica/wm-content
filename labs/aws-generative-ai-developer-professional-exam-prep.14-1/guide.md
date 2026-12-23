# Lab: Run an LLM-as-a-judge evaluation in Amazon Bedrock

**Goal**: evaluate a low-cost generator model on five questions with reference answers, using an LLM-as-a-judge job in Amazon Bedrock, and read the correctness, completeness and faithfulness scores with the judge's explanations.

**Where and cost**: your own AWS account: the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes, most of it waiting for the job. Five prompts answered by a small model and scored by a judge cost a few cents; check the current Amazon Bedrock pricing page for your models. You delete everything at the end.

## Before you start

1. Sign in with a user or role that can use Amazon Bedrock, Amazon S3 and create IAM roles, and select **US East (N. Virginia)**.
2. Choose two models that Bedrock evaluations support. Open the model evaluation page of the Amazon Bedrock documentation, or simply look at the model lists in the job form in step 2 below:
   - **Generator**: a low-cost text model, for example an Amazon Nova (first generation) Micro or Lite model, or a Claude Haiku model. Do not use Amazon Nova 2 Lite: it does not support model evaluation.
   - **Judge**: one of the models the form offers as an evaluator, for example a Claude Sonnet or Claude Haiku model, or Amazon Nova Pro.
3. If you pick an Anthropic model for the first time, submit the one-time use case form when the console asks.

## 1. Create the bucket and the dataset

1. Open **AWS CloudShell** from the console toolbar and check that the Region is us-east-1.
2. Create a bucket with a unique name:

```bash
export BUCKET="genai-eval-lab-$(aws sts get-caller-identity --query Account --output text)"
aws s3 mb "s3://$BUCKET" --region us-east-1
```

   Expect `make_bucket: genai-eval-lab-...`.

3. Bedrock evaluation jobs created in the console need a CORS rule on the bucket so the console can read the results. Add it:

```bash
aws s3api put-bucket-cors --bucket "$BUCKET" --cors-configuration '{
  "CORSRules": [{"AllowedHeaders": ["*"], "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
                 "AllowedOrigins": ["*"], "ExposeHeaders": ["Access-Control-Allow-Origin"]}]}'
```

   The command prints nothing when it succeeds. Check the current Amazon Bedrock documentation if the console reports a CORS problem.

4. Write five prompts with reference answers, one JSON object per line, and upload them:

```bash
cat > dataset.jsonl <<'EOF2'
{"prompt": "Which AWS service stores objects in buckets?", "referenceResponse": "Amazon S3 stores objects in buckets.", "category": "storage"}
{"prompt": "What does AWS Lambda let you do?", "referenceResponse": "AWS Lambda runs your code in response to events without you managing servers.", "category": "compute"}
{"prompt": "Which service records API calls made in an AWS account?", "referenceResponse": "AWS CloudTrail records API calls made in an AWS account.", "category": "governance"}
{"prompt": "What is Amazon DynamoDB?", "referenceResponse": "Amazon DynamoDB is a fully managed NoSQL key-value and document database.", "category": "database"}
{"prompt": "What is an Amazon VPC?", "referenceResponse": "An Amazon VPC is a logically isolated virtual network in the AWS Cloud where you launch your resources.", "category": "networking"}
EOF2
aws s3 cp dataset.jsonl "s3://$BUCKET/datasets/dataset.jsonl"
echo "s3://$BUCKET/datasets/dataset.jsonl"
echo "s3://$BUCKET/results/"
```

   Keep the two S3 URIs printed at the end; you paste them into the job form.

UI alternative: in **Amazon S3 > Buckets > Create bucket**, create the bucket with default settings, add the CORS rule under **Permissions > Cross-origin resource sharing (CORS) > Edit**, and upload `dataset.jsonl` into a `datasets/` folder.

## 2. Create the evaluation job

1. Open **Amazon Bedrock**. In the left menu, under **Inference and Assessment**, choose **Evaluations**.
2. On the **Models** tab, choose **Create**, then **Automatic: LLM-as-a-judge** (the console wording can vary slightly).
3. **Evaluation name**: `lab-judge-eval`.
4. **Evaluator model**: choose your judge model.
5. **Inference source**: **Bedrock models**, then choose your generator model.
6. **Metrics**: select **Correctness**, **Completeness** and **Faithfulness**. Leave the others cleared.
7. **Datasets**: choose your own dataset and paste the dataset URI, `s3://genai-eval-lab-.../datasets/dataset.jsonl`.
8. **Evaluation results**: paste the results URI, `s3://genai-eval-lab-.../results/`.
9. **Permissions**: choose **Create and use a new service role**. The console creates a role that can read the dataset, write results and call both models. Note its name for clean-up.
10. Choose **Create**.

## 3. Wait for the job

The job appears in the list with status **In progress**. It can take 10 minutes or more, even for five prompts. Refresh the page now and then. You can also check from CloudShell:

```bash
aws bedrock list-evaluation-jobs --region us-east-1 \
  --query "jobSummaries[?jobName=='lab-judge-eval'].status" --output text
```

Wait until the status is **Completed**. If it is **Failed**, open the job to read the error; the usual causes are a dataset line that is not valid JSON or a model that is not supported for the chosen role.

## 4. Read the report

1. Choose `lab-judge-eval` to open the report.
2. In the summary, note the average score for each of the three metrics. Scores run from 0 to 1.
3. Open the per-prompt details for the Lambda question. For each metric, read the score and the judge's **explanation** of why it gave that score: for example, completeness may lose points if the answer leaves out "without managing servers".
4. Compare the explanation with the reference answer you wrote. This is how you check whether the judge is applying the metric the way you expect.

The full results are also in your bucket under `results/`.

## 5. Predict the effect of a wrong reference

1. Change one reference answer to be wrong on purpose, for example in a copy of the file:

```bash
sed 's/Amazon S3 stores objects in buckets./Amazon EBS stores objects in buckets./' dataset.jsonl > dataset-wrong.jsonl
head -1 dataset-wrong.jsonl
```

2. Without running a second job, write down what you expect: the generator will still answer "Amazon S3", so the judge will find the answer disagrees with the reference and the **correctness** score for that prompt should drop sharply, while **faithfulness** should change little. The lesson: an LLM judge is only as good as the references in your golden dataset, so have them reviewed.

Optional: run a second job with `dataset-wrong.jsonl` to confirm, at a similar small cost.

## Check your work

- The job `lab-judge-eval` has status **Completed**.
- The report shows scores for correctness, completeness and faithfulness on all five prompts, with the judge's explanations.

## Clean up

1. Empty and delete the bucket:

```bash
aws s3 rb "s3://$BUCKET" --force
```

2. **IAM > Roles**: search for the service role name you noted in step 2, open it, check that it trusts `bedrock.amazonaws.com`, and choose **Delete**. If the console also created a policy for the role, delete it under **IAM > Policies**.
3. The evaluation job record stays in the list and costs nothing; you can leave it.
