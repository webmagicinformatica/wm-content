# Lab: Run the evalset on every commit with Cloud Build and fail below a threshold

**Goal:** Turn the evalset from the earlier evaluation lab into an automatic gate. A Cloud Build build installs ADK, runs `adk eval` with your criteria file and fails when any case misses its threshold. You break the agent on purpose, watch the build fail, then fix it and watch it pass.

**Where and cost:** Cloud Shell and the console in your lab project. Allow about 25 minutes, because each build takes a few minutes. Cloud Build gives each billing account 2,500 free build-minutes a month on the default `e2-standard-2` machines, and this lab uses about 15. After the free minutes, the default machine costs a fraction of a cent per build-minute. Each build also makes a few small Gemini calls, and the uploaded source is a tiny Cloud Storage object. Check the current Cloud Build pricing page and the Agent Platform pricing page. Your budget alert from the first lab still applies.

**Before you start:**

- Watch the lesson "Continuous evaluation pipelines for tool execution" first. This lab builds the CI loop from that lesson.
- You need the support-desk agent in `~/agent-lab/support_desk`, with the evalset and criteria file from the evalset lab: `support_desk_evalset.evalset.json` and `test_config.json`. `adk eval` passed for all three cases at the end of that lab.
- Your virtual environment is `~/adk-venv`. If your folder or file names differ, use your own names in every command.
- Your user account is an Owner of the lab project.

## Step 1: Make a clean copy that stands in for your repository

In a real team, the pipeline runs on your Git repository. Here, a clean folder plays that part, so you don't upload your other lab folders.

1. Open Cloud Shell, activate the virtual environment and set two variables:

   ```bash
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   echo "$PROJECT_ID $REGION"
   ```

   The last command prints your project id and `us-central1`.

2. Copy the agent folder into a new folder and remove local run files:

   ```bash
   mkdir -p ~/agent-ci
   cp -r ~/agent-lab/support_desk ~/agent-ci/
   rm -rf ~/agent-ci/support_desk/.adk ~/agent-ci/support_desk/__pycache__ ~/agent-ci/support_desk/approvals.json
   cd ~/agent-ci
   ls -a support_desk
   ```

   You should see `__init__.py`, `agent.py`, `.env`, `support_desk_evalset.evalset.json` and `test_config.json`, plus any other files your agent uses. The `.env` file holds your project id, the location and the model id. It holds no secrets, so it can travel with the code.

3. Make sure the build installs the libraries your tools import. The BigQuery retrieval tool needs `google-cloud-bigquery`. Create `requirements.txt` if it is missing, then check it:

   ```bash
   test -f support_desk/requirements.txt || echo "google-cloud-bigquery" > support_desk/requirements.txt
   cat support_desk/requirements.txt
   ```

   The output lists at least `google-cloud-bigquery`. Add any other library your `agent.py` imports, one per line.

## Step 2: Create a service account for the builds

The build should run as its own identity with only the roles it needs. It calls Gemini, writes its log and reads the uploaded source.

1. Enable Cloud Build and create the service account:

   ```bash
   gcloud services enable cloudbuild.googleapis.com
   gcloud iam service-accounts create eval-runner \
     --display-name="Evalset gate in Cloud Build"
   export EVAL_SA=eval-runner@${PROJECT_ID}.iam.gserviceaccount.com
   ```

   The second command prints `Created service account [eval-runner].`

2. Grant the three roles:

   ```bash
   for ROLE in roles/aiplatform.user roles/logging.logWriter roles/storage.objectViewer; do
     gcloud projects add-iam-policy-binding "$PROJECT_ID" \
       --member="serviceAccount:${EVAL_SA}" --role="$ROLE" --condition=None --quiet > /dev/null
     echo "Granted $ROLE"
   done
   ```

   You should see three `Granted` lines. **Vertex AI User** lets the eval run call Gemini models. **Logs Writer** lets the build write its log. **Storage Object Viewer** lets the build download your uploaded source.

   **UI alternative:** open **IAM & Admin > Service accounts > Create service account**, name it `eval-runner`, then grant the same three roles on **IAM & Admin > IAM > Grant access**.

   The three eval cases only call `get_ticket_status`, which reads a dictionary, so the build needs no BigQuery roles. If you add cases that use the retrieval tool, grant the same BigQuery roles you gave `support-agent` in the identity lab.

## Step 3: Write the build file

1. Create `cloudbuild.yaml` in `~/agent-ci`. The heredoc fills in your project id now, so the file holds the real service account name:

   ```bash
   cat > cloudbuild.yaml <<EOF
   # Evalset gate: fails the build if any eval case misses its threshold.
   serviceAccount: projects/${PROJECT_ID}/serviceAccounts/${EVAL_SA}
   options:
     logging: CLOUD_LOGGING_ONLY
   timeout: 1200s
   steps:
   - id: evalset-gate
     name: python:3.12-slim
     entrypoint: bash
     env:
     - GOOGLE_GENAI_USE_VERTEXAI=TRUE
     - GOOGLE_CLOUD_PROJECT=${PROJECT_ID}
     - GOOGLE_CLOUD_LOCATION=global
     args:
     - -c
     - |
       set -euo pipefail
       pip install --quiet "google-adk[eval]"
       if [ -f support_desk/requirements.txt ]; then pip install --quiet -r support_desk/requirements.txt; fi
       adk eval support_desk support_desk/support_desk_evalset.evalset.json \
         --config_file_path support_desk/test_config.json \
         --print_detailed_results | tee eval.log
       grep -q "Tests failed: 0" eval.log
   EOF
   cat cloudbuild.yaml
   ```

   The printed file shows your project id in two places. Here is what each part does:

   - `serviceAccount` runs the build as `eval-runner`. A build with its own service account must say where its log goes, so `logging: CLOUD_LOGGING_ONLY` sends it to Cloud Logging.
   - `GOOGLE_CLOUD_LOCATION=global` keeps the Gemini calls at `global`, where current Flash models are offered. Variables set here win over the same names in `.env`.
   - `adk eval` uses the thresholds in `test_config.json`: `tool_trajectory_avg_score` at `1.0` and `response_match_score` at the value you chose in the evalset lab. Current ADK versions exit with an error when any case fails, which fails the build.
   - The final `grep` is a second check. It fails the build unless the summary says `Tests failed: 0`, so the gate also works with ADK versions that always exit with success.

2. Keep local run files out of the upload:

   ```bash
   cat > .gcloudignore <<'EOF'
   .gcloudignore
   .adk/
   __pycache__/
   *.pyc
   eval.log
   EOF
   ```

   No output means it worked.

## Step 4: Run the gate on a good commit

1. Submit the build from `~/agent-ci`:

   ```bash
   gcloud builds submit --config=cloudbuild.yaml --region=$REGION .
   ```

   gcloud uploads the folder, starts the build and waits for it. The first build takes a few minutes, mostly for `pip install`. The log ends with the eval summary and the build status:

   ```
   Eval Run Summary
   support_desk_evalset:
     Tests passed: 3
     Tests failed: 0
   ```

   Then gcloud prints a one-row table for the build, with `SUCCESS` in its `STATUS` column.

   If your terminal shows a link instead of the log, open it. It opens the build in the console, where you can read the same log.

2. Open **Cloud Build > History** in the console and select region `us-central1`. The build has a green check. Click it and expand the `evalset-gate` step to see the detailed results for each case.

   **CLI alternative:**

   ```bash
   gcloud builds list --region=$REGION --limit=3
   ```

   The newest row shows `SUCCESS`.

If the out-of-scope case fails only on `response_match_score`, the model worded its refusal differently from your saved reply. This is the same effect you saw in the evalset lab. Use the same fix as there, in `~/agent-ci/support_desk`, and submit again.

## Step 5: Break the agent on purpose and watch the gate fail

Imagine a teammate refactors `agent.py` and accidentally drops the agent's tools. The agent still answers, but it can no longer look up tickets.

1. Add one line to the end of the copy's `agent.py`:

   ```bash
   echo 'root_agent.tools = []  # BROKEN ON PURPOSE' >> support_desk/agent.py
   tail -n 2 support_desk/agent.py
   ```

   The last line printed is the one you added.

2. Submit again:

   ```bash
   gcloud builds submit --config=cloudbuild.yaml --region=$REGION .
   ```

   This time the summary shows failed cases, and the command ends with an error:

   ```
   Eval Run Summary
   support_desk_evalset:
     Tests passed: 1
     Tests failed: 2
   ...
   ERROR: (gcloud.builds.submit) build ... completed with status "FAILURE"
   ```

   The two ticket cases fail, because the agent made no `get_ticket_status` call, so `tool_trajectory_avg_score` is `0` instead of `1.0`. The out-of-scope case still passes, because its expected trajectory is no tool call at all.

3. In **Cloud Build > History**, open the failed build. Find the detailed result for one ticket case. It shows the expected tool call and an empty actual trajectory. This is how a regression looks in CI: the check names the case and the metric that dropped below its threshold.

## Step 6: Fix the agent and run the gate again

1. Remove the broken line and submit once more:

   ```bash
   sed -i '/BROKEN ON PURPOSE/d' support_desk/agent.py
   tail -n 2 support_desk/agent.py
   gcloud builds submit --config=cloudbuild.yaml --region=$REGION .
   ```

   The `tail` output no longer shows the broken line. The build ends with `Tests failed: 0`, and the table shows `SUCCESS`.

   You fixed the agent, not the test. Lowering a threshold or deleting a case to make a red build green only hides the regression.

2. Optional: run the gate on every commit. Cloud Source Repositories is not open to new customers, so use GitHub. In the console, open **Cloud Build > Repositories**, connect your GitHub account and link a repository that holds this folder. Then open **Cloud Build > Triggers > Create trigger**:
   - **Event:** Pull request
   - **Configuration:** Cloud Build configuration file, `cloudbuild.yaml`
   - **Service account:** `eval-runner`

   In GitHub, make the trigger's check required in a branch rule, so a failing evalset blocks the merge. Screen names change, so follow the current Cloud Build documentation on GitHub triggers. You don't need this to finish the lab.

## Check your work

- One build shows `Tests failed: 0` and the status `SUCCESS`.
- The build with `root_agent.tools = []` ended with status `FAILURE`, and you can name the metric that failed: `tool_trajectory_avg_score`.
- The build after the fix shows `SUCCESS` again.
- `gcloud builds list --region=us-central1 --limit=3` shows `SUCCESS`, `FAILURE`, `SUCCESS` from newest to oldest.

## Clean up

1. Delete the source archives that `gcloud builds submit` uploaded. Find the bucket first:

   ```bash
   gcloud storage buckets list --format="value(name)" | grep cloudbuild
   ```

   Then delete it, using the name the command printed, for example:

   ```bash
   gcloud storage rm -r "gs://${PROJECT_ID}_cloudbuild"
   ```

   Only delete buckets that hold this lab's uploads. If you created a GitHub trigger, delete it under **Cloud Build > Triggers**.

2. Delete the build service account and its role bindings:

   ```bash
   for ROLE in roles/aiplatform.user roles/logging.logWriter roles/storage.objectViewer; do
     gcloud projects remove-iam-policy-binding "$PROJECT_ID" \
       --member="serviceAccount:${EVAL_SA}" --role="$ROLE" --condition=None --quiet > /dev/null
   done
   gcloud iam service-accounts delete "$EVAL_SA" --quiet
   ```

   The last command prints `deleted service account`.

3. Build history and build logs cost nothing to keep. Keep `~/agent-lab` for the next labs. You can delete `~/agent-ci` with `rm -rf ~/agent-ci`.

## Troubleshooting

- **The build fails at once with an error that names the logs bucket or logging options.** A build with its own service account needs `options: logging: CLOUD_LOGGING_ONLY`. Check that those two lines are in `cloudbuild.yaml` with the indentation shown.
- **`PERMISSION_DENIED` on `aiplatform.endpoints.predict`, or a 403 from the Gemini call.** `eval-runner` is missing **Vertex AI User**. Run the grant in step 2 again and wait a minute before you resubmit.
- **The build cannot fetch the source, with a 403 from Cloud Storage.** `eval-runner` is missing **Storage Object Viewer**. Grant it and submit again.
- **`Eval module is not installed`, or `ModuleNotFoundError` for one of your tools.** Keep the `[eval]` extra in the `pip install` line, and add the missing library to `support_desk/requirements.txt`.
- **`NOT_FOUND` or "model not found".** Check the model id in `support_desk/.env` and that `GOOGLE_CLOUD_LOCATION=global` is in the build step's `env`.
