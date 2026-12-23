# Lab: Evaluate the classifier against a test set

**Goal:** Measure how well your Text Classifier sorts requests. You build a small test set in a data table, run an n8n evaluation over it in a copy of the workflow called `Triage eval`, read the score and the failed cases, then improve one category description and compare the two runs.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. About 15 minutes. Each run makes one model call per test case (10 calls), which fits a free-tier Gemini key if you don't run it many times in a row. Use only made-up messages.

## Before you start

- Continue from the error lab. `Request desk` has the Text Classifier with Billing, Technical, Sales and Other.
- Check that evaluations are available to you. At the time of writing, the documentation lists light evaluations on all n8n Cloud plans and on self-hosted Registered Community, Business and Enterprise (register your Community instance with your email to get the free licence key). Metric-based evaluations, which this lab uses, are on n8n Cloud Pro and Enterprise and self-hosted Enterprise, and for a single workflow on n8n Cloud Starter and self-hosted Registered Community. The Cloud trial includes Pro features, and this lab needs only one workflow. Check the current documentation if the Evaluations tab doesn't offer what this lab describes.

## Step 1: Create the test set

1. Open your project's **Data tables** tab and create a data table named `triage_tests`.
2. Add the columns `message` (string) and `expected_category` (string). Add a third column `category` (string) and leave it empty: the evaluation writes the classifier's answer there.
3. Add these 10 rows (message, then expected category):

| message | expected_category |
|---|---|
| I was charged twice for my March invoice. | Billing |
| Can you send me a GST invoice for last month's payment? | Billing |
| The app shows a blank screen after I log in. | Technical |
| Password reset emails never arrive. | Technical |
| Do you offer a discount for a team of 25 people? | Sales |
| I'd like a demo before we buy the annual plan. | Sales |
| Do you have an office in Pune? | Other |
| Please update my company's postal address. | Other |
| I can't log in to pay my overdue invoice. | Technical |
| The payment page crashed, but my card was still charged. Please refund it. | Billing |

The last two are deliberately tricky: they mix a technical problem with money.

## Step 2: Build Triage eval

1. Open `Request desk`, open the workflow's options menu (three dots) and select **Duplicate**. Name the copy `Triage eval`. A copy keeps the live workflow untouched.
2. In `Triage eval`, delete the form trigger and every node except the **Text Classifier** (with its chat model) and the four **Edit Fields** nodes that set `category`.
3. Add an **Evaluation Trigger**. **Source**: **Data table**, **Data table**: `triage_tests`. Connect it to the Text Classifier.
4. In the Text Classifier, set the text to classify to `{{ $json.message }}`.
5. Add an **Evaluation** node with the operation **Set Outputs**. **Source**: **Data table**, `triage_tests`. Add one output: Name `category`, Value `{{ $json.category }}`. Connect all four Edit Fields nodes to it.
6. After it, add a second **Evaluation** node with the operation **Set Metrics** and the metric **Categorization**. For the expected answer, drag `expected_category` from the Evaluation Trigger in the input panel. For the actual answer, use the `category` value. The metric scores 1 for an exact match and 0 otherwise.
7. To test the wiring, select **Execute node** on the Evaluation Trigger (one row only) and run the rest. Check that `category` fills in for that row.

## Step 3: Run the evaluation

1. Open the workflow's **Evaluations** tab and select **Run Test**. The cases run one after another.
2. When it finishes, read the summary score for Categorization, for example 0.8 for 8 of 10.
3. Select the run to see each test case. Open a failed one to see its execution, and look at the `category` column in `triage_tests` next to `expected_category`.
4. If cases fail with "too many requests", the free tier's rate limit was hit: turn on **Retry On Fail** on the Text Classifier (Settings tab) and run again.

## Step 4: Improve one description and compare

1. Pick the category with the most failures, often Billing for the tricky messages.
2. In `Triage eval`'s Text Classifier, improve its description, for example: "Billing: invoices, payments, charges and refunds, even when the customer also mentions a technical problem."
3. Run the test again from the **Evaluations** tab.
4. Compare the two runs: did the score go up, down or stay the same? Open both and find one case the change fixed, or one it broke.
5. If the new description is better, copy it into the Text Classifier in `Request desk` and publish `Request desk`.

## Check your work

- The **Evaluations** tab shows two runs, each with a score.
- You can name one test case that the description change fixed or broke.

## Clean up

- Keep `triage_tests` and `Triage eval`. Re-run it after any prompt or model change, and add real misclassified messages (personal details removed) as you find them.
- `Triage eval` doesn't need to be published: you run it from the Evaluations tab.
