# Testing AI workflows: pinned data and evaluations

You change one line in the classifier's description, because "refund" messages kept landing in Technical. You test with that one message, and it now goes to Billing. Good. A week later you notice that "I can't log in to pay my invoice" now goes to Billing too, and used to go to Technical. Your fix for one case broke another, and nothing told you.

## Why testing AI is different

With rule-based steps, the same input always gives the same output. You test once and you're done. AI steps are different:

- The **same input can give a different output** from one run to the next.
- A **prompt or model change** can fix one case and quietly break another.
- "It worked when I tried it" means it worked **for that one message**.

So instead of trying one example, you keep a small set of known cases and run all of them after every change.

## Quick checks while you build

While building, n8n's everyday tools are enough:

- **Pinned data**: pin a node's output so later nodes always get the same input, without submitting the form again.
- **Run a step again**: run just the AI node a few times with the same pinned input and see how much the answer varies.
- **Compare outputs** side by side before and after you edit the prompt.

These checks are fast, but they cover only the few examples in front of you.

## A test set

A **test set** (n8n calls it a dataset) is a table of examples with the answer you expect. For a classifier, two columns are enough: `message` and `expected_category`.

A good test set:

- has **10 to 20 real examples** to start, with personal details removed
- covers **every category**, at least two each
- includes the **hard ones**: vague messages, two topics in one, messages that use the "wrong" words
- **grows**: each time production gets something wrong, add that message with the right answer

Keep it in an n8n **data table** or a **Google Sheet**. Evaluations can read either.

## n8n evaluations

An evaluation runs your workflow once for each row of the test set and records the results. The pieces:

1. **Evaluation Trigger**: reads the test set and sends one row at a time through the workflow.
2. Your AI steps, for example the Text Classifier, using the row's `message`.
3. **Evaluation** node, **Set Outputs** operation: writes the actual answer back to the test set, next to the expected one.
4. **Evaluation** node, **Set Metrics** operation: records a score for each case.

Built-in metrics include:

| Metric | What it checks | Score |
|---|---|---|
| Categorization | Is the answer an exact match with the expected one? | 1 or 0 |
| Correctness (AI-based) | Does the answer mean the same as a reference answer? | 1 to 5 |
| Helpfulness (AI-based) | Does the response answer the question? | 1 to 5 |
| String Similarity | How close the text is, character by character | 0 to 1 |
| Tools Used | Did the execution use tools? | 0 to 1 |

You can also calculate your own custom metrics. Metrics are always numbers.

You start a scored run from the workflow's **Evaluations** tab with **Run Test**. When it finishes, you see a summary score for each metric, and you can open each test case to see its execution. A workflow can have only one evaluation (one Evaluation Trigger), so keep it in its own copy or sub-workflow.

Availability depends on your edition. At the time of writing, the documentation lists light evaluations (no metrics) on all n8n Cloud plans and on self-hosted Registered Community (the free licence you get by registering), Business and Enterprise. Metric-based evaluations are on Cloud Pro and Enterprise and self-hosted Enterprise, and on Cloud Starter and Registered Community for a single workflow. Check the current documentation.

## Compare runs

The real value is the comparison. Run the evaluation, change one thing (the prompt, a category description, or the model), and run again. The Evaluations tab lists the runs, so you can see whether the score went up or down, and which cases changed. If a change fixes two cases and breaks one, you know before your customers do.

Because AI answers vary, a score can move a little between two runs of the same workflow. Look at which cases changed, not only the number.

## What evaluations can't do

An evaluation checks the cases you wrote, nothing more. A perfect score on ten easy messages tells you little. Choose cases that cover the hard ones, and keep adding real failures.

## Worked example

Your test set has 12 support requests with expected categories. The first run scores 10 of 12: two refund requests were classified as Technical. You add to the Billing description: "includes refunds and charges, even when the customer mentions a technical problem". The second run scores 12 of 12, and no case that passed before now fails. You publish the new description.

## Try it

1. Open your classifier workflow and pin the trigger's output with one test message.
2. Run only the Text Classifier three times and note whether the category changes.
3. Edit one category description, run it again, and compare.
4. Write down five tricky messages and the category you expect for each: the start of your test set.
5. Clean up: unpin the data if you pinned it only for this test.

## Common mistakes

- **Testing with one example** and calling it done.
- **Only easy cases** in the test set, so every run scores perfectly.
- **Changing two things at once**, so you can't tell which one helped.
- **Real personal data** in a test set, especially on a free model tier.
- **Never adding production failures** to the test set.

## Key terms

- **Pinned data**: a node output saved for reuse while you build.
- **Test set (dataset)**: example inputs with expected outputs.
- **Evaluation**: running a workflow on every test case and recording the results.
- **Evaluation Trigger**: sends test cases through the workflow one by one.
- **Evaluation node**: writes outputs (Set Outputs) and scores (Set Metrics).
- **Metric**: a number that scores each case, such as Categorization.
