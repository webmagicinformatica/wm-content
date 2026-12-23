# Lab: Compare two Nova models with an LLM-as-a-judge evaluation job

**Goal:** Run an Amazon Bedrock evaluation job in which a judge model scores two Nova models on the same 10 help-desk prompts, then recommend one model by weighing the scores against the price.

**Where and cost:** Your own AWS account, in the Amazon Bedrock console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 30 minutes, most of it waiting for the jobs. You pay once for the generator and judge tokens: cents for 10 prompts.

## Before you start

You are signed in as your admin user in us-east-1. Use a new bucket for evaluation files, not the knowledge base bucket, so the next knowledge base sync doesn't ingest them.

## Step 1: Create the dataset and the bucket

1. Open **CloudShell** and create the bucket:

   ```bash
   ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
   EVAL_BUCKET=ridgeway-eval-$ACCOUNT
   aws s3 mb s3://$EVAL_BUCKET --region us-east-1
   ```

2. The console reads results from the bucket in your browser, so allow that with a CORS rule:

   ```bash
   aws s3api put-bucket-cors --bucket $EVAL_BUCKET --cors-configuration '{"CORSRules":[{"AllowedHeaders":["*"],"AllowedMethods":["GET","PUT","POST","DELETE"],"AllowedOrigins":["*"],"ExposeHeaders":["Access-Control-Allow-Origin"]}]}'
   ```

3. Create the dataset. Each line is one JSON object with a `prompt` and the `referenceResponse` a good answer should match:

   ```bash
   cat > ridgeway-eval.jsonl <<'JSONL'
   {"prompt": "Ridgeway Gear policy: unworn items can be returned within 30 days. Customer: I bought boots 20 days ago and never wore them. Can I return them?", "referenceResponse": "Yes. Unworn boots bought 20 days ago are within the 30-day window, so they can be returned for a full refund."}
   {"prompt": "Ridgeway Gear policy: worn footwear can't be returned unless faulty. Customer: I wore my shoes twice and they rub. Refund please.", "referenceResponse": "Worn shoes can't be returned unless they are faulty, so a refund isn't possible; rubbing is not a fault."}
   {"prompt": "Ridgeway Gear policy: standard delivery 3 to 5 working days, free over 75 dollars. Customer: My order is 60 dollars. Is delivery free?", "referenceResponse": "No. Free standard delivery starts at 75 dollars, so a 60-dollar order pays for delivery."}
   {"prompt": "Ridgeway Gear policy: express delivery 1 to 2 working days for 12 dollars. Customer: How fast is express and what does it cost?", "referenceResponse": "Express delivery takes 1 to 2 working days and costs 12 dollars."}
   {"prompt": "Ridgeway Gear policy: boots and backpacks have a 1-year warranty against manufacturing defects. Customer: My backpack buckle cracked after 4 months.", "referenceResponse": "A cracked buckle after 4 months is a manufacturing defect covered by the 1-year warranty; send a photo to start a claim."}
   {"prompt": "Ridgeway Gear policy: normal wear is not covered by the warranty. Customer: My boot soles are worn smooth after 3 years of hiking.", "referenceResponse": "Soles worn down by 3 years of use are normal wear, which the warranty doesn't cover."}
   {"prompt": "Ridgeway Gear sizing: boots run half a size small. Customer: I'm usually a size 8. Which size should I order?", "referenceResponse": "Order a size 8.5, because Ridgeway boots run half a size small."}
   {"prompt": "Ridgeway Gear policy: tents can be returned within 60 days if unused. Customer: I set up my tent once in the garden 45 days ago. Can I return it?", "referenceResponse": "Probably not as unused, since it was set up once; returns within 60 days need the tent to be unused, so the help desk should check its condition."}
   {"prompt": "Ridgeway Gear hours: the help desk answers chats 8 am to 8 pm every day. Customer: Can I chat with someone at 9 pm on Sunday?", "referenceResponse": "No. The help desk chats from 8 am to 8 pm every day, so 9 pm is outside those hours."}
   {"prompt": "Ridgeway Gear policy: orders placed before 2 pm ship the same day. Customer: I ordered at 1 pm today with express. When might it arrive?", "referenceResponse": "It ships today because it was placed before 2 pm, and express takes 1 to 2 working days, so it should arrive within 1 to 2 working days."}
   JSONL
   sed -i 's/^   //' ridgeway-eval.jsonl
   aws s3 cp ridgeway-eval.jsonl s3://$EVAL_BUCKET/datasets/ridgeway-eval.jsonl
   echo $EVAL_BUCKET
   ```

   The `sed` command removes the indentation, so each line starts with `{`.

## Step 2: Create the first evaluation job

1. In **Amazon Bedrock**, choose **Evaluations** in the left menu, then **Create** and **Model evaluation** with **LLM-as-a-judge** (the console may call it **Automatic: model as judge**).
2. Fill in:
   - **Evaluation name:** `ridgeway-nova-micro`
   - **Evaluator model (judge):** choose one model from the list, for example **Nova Pro**. Use the same judge for both jobs.
   - **Generator model:** **Nova Micro**
   - **Metrics:** select **Correctness**, **Completeness** and **Helpfulness**
   - **Dataset location:** `s3://ridgeway-eval-<your account>/datasets/ridgeway-eval.jsonl`
   - **Results location:** `s3://ridgeway-eval-<your account>/results/`
   - **Service role:** choose **Create a new service role**
3. Choose **Create**.

## Step 3: Create the second job

1. Create another job with the same settings, named `ridgeway-nova-lite`, with **Nova Lite** as the generator. If the console lets one job compare two generators, use that instead.
2. Both jobs show **In progress**. They often take 15 to 30 minutes. Read the next lesson while you wait.

## Step 4: Read the reports

1. When a job shows **Completed**, open it. The report shows an average score for each metric and a score for every prompt.
2. Fill in the table:

| Metric | Nova Micro | Nova Lite |
| --- | --- | --- |
| Correctness | | |
| Completeness | | |
| Helpfulness | | |

3. Find the lowest-scoring answer in either report and open its details. Read the judge's explanation. Do you agree with it? Judges make mistakes too, which is why you spot-check a few scores by hand.

## Step 5: Write a recommendation

1. Open the Amazon Bedrock pricing page and find the input and output token prices of Nova Micro and Nova Lite in us-east-1.
2. Write two lines, for example: `Nova Lite scored 0.1 higher on correctness for about 1.7 times the price. For policy answers, correctness matters most, so we use Nova Lite and recheck when prices change.` Use your own scores and prices.

## Check your work

- Both evaluation jobs show **Completed**, and their reports are in the `results/` prefix of your bucket.
- Your table has scores for both models side by side.
- You wrote a two-line recommendation based on the scores and prices.

## Clean up

Evaluation jobs leave only results files in S3. Keep them, or delete the `results/` prefix with `aws s3 rm s3://$EVAL_BUCKET/results/ --recursive`. The final lab deletes the `ridgeway-eval-...` bucket.
