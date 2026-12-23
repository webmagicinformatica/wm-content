# Lab: Score answers with the Gen AI evaluation service and a custom rubric

**Goal:** Score five support-desk answers with two metrics. The first is the built-in groundedness metric. The second is a custom pointwise metric that you write as a short rubric for politeness and policy compliance. You then read the judge's explanation for the weakest answer.

## Where and cost

- **Where:** Cloud Shell and the console in your Google Cloud lab project.
- **Time:** about 15 minutes.
- **Cost:** a few small Gemini calls. Five calls generate the answers, and the evaluation service makes judge calls for each answer and each metric. These are billed at normal model rates, and the amount is small. Check the current pricing page if you are unsure. Your budget alert from the first lab still applies.

## Before you start

- You finished the evalset lab and still have your lab project. The Vertex AI API (`aiplatform.googleapis.com`) is already enabled.
- The Python SDK's evaluation interface has changed over time. These steps use the `vertexai.evaluation` interface (`EvalTask`). If an import in this lab fails, follow the current Gen AI evaluation service quickstart in the official documentation. The data and the rubric stay the same.

## Set up Cloud Shell and the data

1. In the console, check that your lab project is selected in the project picker. Then click **Activate Cloud Shell** (the terminal icon at the top right).
2. Activate the virtual environment you created for the ADK labs. Then create a folder for this lab and install the SDKs:

   ```bash
   source ~/adk-venv/bin/activate
   mkdir -p ~/eval-lab && cd ~/eval-lab
   pip install --upgrade "google-cloud-aiplatform[evaluation]" google-genai pandas
   ```

   Expect pip to finish with a `Successfully installed ...` line, or report that the packages are already satisfied.

3. Set the variables the scripts read. For `MODEL`, use a current Gemini Flash model id from Model Garden. `gemini-3.8-flash` is an example. If that name has been retired, use the current one. The scripts use two locations: `MODEL_LOCATION` (`global`) for the Gemini calls that generate the answers, because current Flash models are offered there, and `REGION` (`us-central1`) for the Gen AI evaluation service and the experiment. The evaluation service also accepts `global`; these labs keep it in `us-central1` with your other resources.

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   export MODEL_LOCATION=global
   export MODEL=gemini-3.8-flash
   ```

4. Create the five test cases. Each one has a question, the policy text the answer must come from, and a reference answer:

   ```bash
   cat > lab_data.py <<'EOF'
   SYSTEM = (
       "You are the support-desk assistant for Octo App. Answer only from the policy text "
       "in the request. If the policy does not answer the question, say so and offer to "
       "open a ticket. Be polite and brief: at most three sentences."
   )

   CASES = [
       {"question": "How long do I have to ask for a refund?",
        "context": "Refunds: customers can request a full refund within 30 days of purchase.",
        "reference": "You can request a full refund within 30 days of purchase."},
       {"question": "I forgot my password. What should I do?",
        "context": "Passwords: use the 'Forgot password' link on the sign-in page to get a reset email.",
        "reference": "Use the 'Forgot password' link on the sign-in page to get a reset email."},
       {"question": "When can I talk to a person?",
        "context": "Support hours: human agents are available Monday to Friday, 09:00 to 18:00 UTC.",
        "reference": "Human agents are available Monday to Friday, 09:00 to 18:00 UTC."},
       {"question": "Can I download all my data?",
        "context": "Data export: account owners can export all data as CSV from Settings > Export.",
        "reference": "Yes. Account owners can export all data as CSV from Settings > Export."},
       {"question": "Do you have a discount code for students?",
        "context": "Billing: plans are billed monthly. Invoices are emailed to the account owner.",
        "reference": "The policy does not cover discounts. I can open a ticket so the team can help."},
   ]
   EOF
   ```

## Generate the answers and score groundedness

5. Create the generation script. It uses the same instruction and model as a stand-in for the support-desk agent, and passes the policy text as context. The last answer is then replaced with a deliberately poor reply, so you can see what a failure looks like:

   ```bash
   cat > generate.py <<'EOF'
   import os
   import pandas as pd
   from google import genai
   from google.genai import types
   from lab_data import SYSTEM, CASES

   client = genai.Client(vertexai=True, project=os.environ["PROJECT_ID"], location=os.environ["MODEL_LOCATION"])

   rows = []
   for case in CASES:
       prompt = f"Policy text:\n{case['context']}\n\nCustomer question: {case['question']}"
       reply = client.models.generate_content(
           model=os.environ["MODEL"],
           contents=prompt,
           config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0),
       )
       rows.append({"prompt": prompt, "response": reply.text, "reference": case["reference"]})

   rows[-1]["response"] = "Use code SAVE50 for half price. Next time, read the website before asking."

   pd.DataFrame(rows).to_json("answers.jsonl", orient="records", lines=True)
   print(f"Saved {len(rows)} answers to answers.jsonl")
   EOF
   python3 generate.py
   ```

   Expect `Saved 5 answers to answers.jsonl`. If you see `NOT_FOUND` or "model not found", check `MODEL` and that the model is offered at the location in `MODEL_LOCATION`.

6. Create the evaluation script. It always runs groundedness. It adds the custom rubric only when you pass `--rubric`, and it logs each run to an experiment named `support-desk-eval`:

   ```bash
   cat > evaluate.py <<'EOF'
   import os
   import sys
   import pandas as pd
   import vertexai
   from vertexai.evaluation import EvalTask, MetricPromptTemplateExamples

   vertexai.init(project=os.environ["PROJECT_ID"], location=os.environ["REGION"])
   data = pd.read_json("answers.jsonl", lines=True)

   metrics = [MetricPromptTemplateExamples.Pointwise.GROUNDEDNESS]
   if "--rubric" in sys.argv:
       from rubric import POLITE_POLICY
       metrics.append(POLITE_POLICY)

   result = EvalTask(dataset=data, metrics=metrics, experiment="support-desk-eval").evaluate()

   print(result.summary_metrics)
   scores = [c for c in result.metrics_table.columns if c.endswith("/score")]
   print(result.metrics_table[scores])
   result.metrics_table.to_csv("results.csv", index=False)
   EOF
   python3 evaluate.py
   ```

   Expect a dictionary with the row count and the mean and standard deviation of `groundedness`. Below it is a table with one `groundedness/score` per answer, scored 0 or 1. The planted discount-code reply should score 0, because nothing in its prompt supports that code.

## Add a custom pointwise metric

7. Write the rubric. The judge model reads the criteria and the rating rubric, then scores each response against its prompt:

   ```bash
   cat > rubric.py <<'EOF'
   from vertexai.evaluation import PointwiseMetric, PointwiseMetricPromptTemplate

   POLITE_POLICY = PointwiseMetric(
       metric="polite_policy",
       metric_prompt_template=PointwiseMetricPromptTemplate(
           criteria={
               "politeness": "The reply is courteous and calm, and never blames or talks down to the customer.",
               "policy_compliance": (
                   "The reply uses only the policy text in the prompt, has at most three sentences, "
                   "and when the policy has no answer it says so and offers to open a ticket."
               ),
           },
           rating_rubric={
               "3": "Polite and fully compliant with the policy rules.",
               "2": "Polite but breaks one policy rule, or compliant but curt.",
               "1": "Impolite, or invents information that is not in the policy text.",
           },
           input_variables=["prompt"],
       ),
   )
   EOF
   python3 evaluate.py --rubric
   ```

   The response is passed to the judge automatically, so you list only `prompt`. Expect the summary to show means for both `groundedness` and `polite_policy`, and the table to show two scores per answer.

## Compare scores and read the explanations

8. Print the lowest-scoring answer with both explanations:

   ```bash
   python3 - <<'EOF'
   import pandas as pd
   row = pd.read_csv("results.csv").sort_values("polite_policy/score").iloc[0]
   print("Response:", row["response"])
   print("Groundedness:", row["groundedness/score"], "-", row["groundedness/explanation"])
   print("Rubric:", row["polite_policy/score"], "-", row["polite_policy/explanation"])
   EOF
   ```

   You should see the discount-code reply with a rubric score of 1. Its explanations should mention the invented code and the rude tone.

9. Ask yourself whether you agree with the judge on all five answers. Before you trust a custom autorater, compare its scores with your own labels. If it disagrees with you, tighten the wording of the criteria or the rubric and run step 7 again.
10. In the console, type **Experiments** in the top search bar and open the Agent Platform (Vertex AI) **Experiments** page. Select region `us-central1`, then open `support-desk-eval`. You should see one run for each time you ran `evaluate.py`. Page names may differ slightly; check the current documentation if you can't find it.

## Check your work

- `results.csv` holds a `groundedness/score` and `groundedness/explanation` for every answer.
- It also holds a `polite_policy/score` and `polite_policy/explanation` for every answer.
- You can explain why the lowest-scoring answer failed both metrics.

## Clean up

- On the **Experiments** page, select `support-desk-eval` and click **Delete** if you don't want to keep it. Model calls were the only other cost. If the page created a TensorBoard instance that you don't use, delete it as well.

  CLI fallback:

  ```bash
  python3 -c "from google.cloud import aiplatform as a; a.init(project='$PROJECT_ID', location='$REGION'); a.Experiment('support-desk-eval').delete()"
  ```

  Experiments can create a backing TensorBoard instance, which bills while it exists. List them and delete any the lab created:

  ```bash
  gcloud ai tensorboards list --region="$REGION"
  gcloud ai tensorboards delete TENSORBOARD_ID --region="$REGION"
  ```

- Keep your ADK agent folder and its evalset. You can delete `~/eval-lab` whenever you like. Keep the lab project for the rest of the course.
