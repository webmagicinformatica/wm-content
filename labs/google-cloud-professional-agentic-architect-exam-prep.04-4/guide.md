# Lab: Use Agents CLI to scaffold, evaluate and deploy an agent, with its skills in your coding agent

**Goal:** Take an agent through its whole life with Agents CLI: scaffold it, run it, evaluate it and deploy it. You do some steps yourself (human mode) and hand one step to a coding agent that uses the Agents CLI skills (agent mode). At the end you deploy to Cloud Run, call the agent once and delete it.

**Where and cost:** Cloud Shell in your lab project, with Gemini CLI, which comes installed in Cloud Shell. Allow about 30 minutes. Installing the CLI and its skills is free. Running and evaluating the agent makes a few dozen small Gemini calls. The deploy uses a short Cloud Build run, a container image in Artifact Registry and a Cloud Run service that scales to zero, so it costs nothing while idle and you delete it at the end. Free tiers and trial credits usually cover all of this. Check the Cloud Run, Cloud Build, Artifact Registry and Agent Platform pricing pages. Gemini CLI uses Agent Platform in your project, so its model calls bill to the project too. Its free sign-in with a personal Google account ended on 18 June 2026.

## Before you start

- Read the lesson "Agents CLI: skills, plugins, and agent mode vs human mode".
- You need the lab project from the first lab, with the Vertex AI API enabled and a budget alert set.
- You built the support-desk agent by hand in the earlier ADK labs. This lab builds a similar agent the Agents CLI way, in a separate folder, so your `~/agent-lab` folder is not changed.
- Agents CLI is new and changes quickly. If a command or flag below is refused, run the command with `--help` and check the Agents CLI documentation at `google.github.io/agents-cli`.

## Step 1: Install Agents CLI and its skills

1. Open Cloud Shell and check the project:

   ```bash
   gcloud config get-value project
   export PROJECT_ID=$(gcloud config get-value project)
   ```

   The output is your lab project ID.

2. Create a separate virtual environment for the CLI and install it. Agents CLI uses `uv` to manage project dependencies, so install that too:

   ```bash
   python3 -m venv ~/agents-cli-venv
   source ~/agents-cli-venv/bin/activate
   pip install --upgrade pip
   pip install uv google-agents-cli
   agents-cli --version
   ```

   The last command prints a version number.

3. `agents-cli setup` installs the bundled skills into the coding agents it finds on the machine. Look at what it plans to do first:

   ```bash
   agents-cli setup --dry-run
   ```

   The output lists the commands it would run, including a step that installs the `google-agents-cli-*` skills. Reading a tool's plan before you let it change your machine is a good habit, especially for tools that coding agents will use.

4. Run it for real:

   ```bash
   agents-cli setup
   ```

   The output reports that the CLI is installed, that the skills were installed, and that it found your Google Cloud sign-in. Its last line points to a `SKILL.md` file for the workflow skill.

   **Fallback:** if `setup` cannot install the skills, run `agents-cli update`, which reinstalls them.

5. Look at the command list. Find `create`, `playground`, `run`, `eval` and `deploy`:

   ```bash
   agents-cli --help
   agents-cli create --help
   ```

   In the `create` help, find `-i` (`--interactive`) and `--auto-approve` (`--yes`, `-y`). A person at the keyboard can use `-i` to be asked for each choice. A coding agent passes every value as a flag and adds `-y`, so the CLI never stops to wait.

## Step 2: Scaffold a prototype and run it (human mode)

1. Create a minimal project in your home folder. You type this yourself, so this is human mode. You pass the choices as flags here so that your result matches the guide:

   ```bash
   cd ~
   agents-cli create support-desk-cli --agent adk_python --prototype --yes
   cd ~/support-desk-cli
   ls
   ```

   The listing includes `app`, `tests` (with a starter eval dataset in `tests/eval/datasets`), `pyproject.toml`, `.env`, `agents-cli-manifest.yaml` and a `GEMINI.md` file with guidance for coding agents. `--prototype` leaves out CI/CD and deployment set-up, which you add later.

2. Open the agent code and find the agent object and its model:

   ```bash
   grep -n -E "^MODEL|root_agent = " app/agent.py
   ```

   You see a `MODEL = "..."` line near the top and the line that creates `root_agent`. The template picks its own default model. For this course, set `MODEL` to the model ID you used in the earlier labs, for example `gemini-3.8-flash`:

   ```bash
   sed -i -E 's/^MODEL = .*/MODEL = "gemini-3.8-flash"/' app/agent.py
   grep -n "^MODEL" app/agent.py
   ```

   Use **Open Editor** in Cloud Shell if you prefer a visual editor.

3. Point the project at your lab project, with model calls going to the `global` location, and no API key:

   ```bash
   sed -i -E "s/^#?\s*GOOGLE_CLOUD_PROJECT=.*/GOOGLE_CLOUD_PROJECT=${PROJECT_ID}/" .env
   sed -i -E "s/^#?\s*GOOGLE_CLOUD_LOCATION=.*/GOOGLE_CLOUD_LOCATION=global/" .env
   sed -i -E "s/^#\s*(GOOGLE_GENAI_USE_[A-Z]+=)/\1/" .env
   sed -i -E "s/^(GEMINI_API_KEY=)/# \1/" .env
   cat .env
   ```

   The output shows `GOOGLE_CLOUD_PROJECT` set to your project, `GOOGLE_CLOUD_LOCATION=global` and a `GOOGLE_GENAI_USE_ENTERPRISE=true` line (older templates call it `GOOGLE_GENAI_USE_VERTEXAI`), all without a `#` in front. Any `GEMINI_API_KEY` line is commented out. Cloud Shell's Application Default Credentials do the authentication, so you never need a key.

4. Install the project's dependencies and start the playground:

   ```bash
   agents-cli install
   agents-cli playground --port 8080
   ```

   The install ends without errors. The playground prints a URL that starts with `http://127.0.0.1:8080/`.

5. Click **Web preview > Preview on port 8080**. If you land on a blank page, add `/dev-ui/` to the end of the address. Select the agent at the top left and ask: `Hello, what can you help me with?` The agent answers.

6. Stop the playground with **Ctrl+C**.

**Fallback:** if the preview does not load, send one message from the terminal instead:

```bash
agents-cli run "Hello, what can you help me with?"
```

## Step 3: Let a coding agent add a tool (agent mode)

Now a coding agent does the work. It reads the Agents CLI skills, edits the code and runs the CLI with flags.

1. From the project folder, start Gemini CLI:

   ```bash
   export GOOGLE_GENAI_USE_VERTEXAI=true
   export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   export GOOGLE_CLOUD_LOCATION=global
   cd ~/support-desk-cli
   gemini -m gemini-3.8-flash
   ```

   If Gemini CLI asks how to sign in, choose **Vertex AI**. If it asks whether to trust this folder, answer yes for `support-desk-cli` only.

2. At the Gemini CLI prompt, list the skills it can load:

   ```
   /skills list
   ```

   You should see entries that start with `google-agents-cli-`, such as `google-agents-cli-workflow`, `google-agents-cli-scaffold`, `google-agents-cli-adk-code`, `google-agents-cli-eval` and `google-agents-cli-deploy`. If they are missing, type `/quit`, run `agents-cli update`, start `gemini` again and run `/skills reload`.

3. Paste this request:

   ```
   Use the Agents CLI skills. In app/agent.py, add a function tool named
   get_ticket_status backed by a small dictionary: T-1001 is "open",
   T-1002 is "waiting on customer", T-1003 is "resolved". Unknown ids must
   return an error message, never a guessed status. Update the agent's
   instruction so it always calls the tool for ticket questions. Then add two
   cases to the eval dataset in tests/eval (create it if it is missing): one
   asks about T-1001 and expects "open", one asks about T-9999 and expects a
   not-found answer. Run agents-cli lint. Do not deploy anything.
   ```

4. Watch what it does:
   - It asks to activate one or more `google-agents-cli-*` skills. Approve.
   - Before each file edit or shell command, it shows you the change or the command and asks for approval. Read each one before you approve it. You stay accountable for what it changes.
   - The commands it runs are `agents-cli` commands with every value passed as a flag. That is agent mode.

5. When it reports that it is finished, type `/quit`. Check the result yourself:

   ```bash
   grep -n "get_ticket_status" app/agent.py
   ls tests/eval tests/eval/datasets 2>/dev/null
   agents-cli run "What is the status of ticket T-1002?"
   ```

   The `grep` shows the new function and its place in the agent's tool list. The dataset folder lists a JSON file. The last command answers that T-1002 is waiting on the customer.

## Step 4: Evaluate the agent (human mode)

1. Run the evaluation yourself:

   ```bash
   agents-cli eval run
   ```

   The command runs the agent over the dataset, then grades the answers with an LLM judge. Allow a minute. The console shows a score for each metric and ends with a summary line, such as `RESULT: PASS`. The pass mark comes from the `thresholds` section of `tests/eval/eval_config.yaml`, which the template leaves commented out until you know the bar your agent must meet. When a threshold is set and missed, the command prints `RESULT: FAIL` and exits with code 1, which is what lets a CI pipeline stop a bad release.

2. Look at the files it wrote:

   ```bash
   ls artifacts/grade_results/
   ```

   You see a `results_<timestamp>.json` file and an `.html` report. Open the HTML file from the Cloud Shell Editor to read each case and its score.

3. If a case fails, read why in the report. Then decide who fixes it: you, by editing the instruction, or the coding agent, by asking it to run the eval skill's fix loop. Either way, run `agents-cli eval run` again afterwards.

## Step 5: Deploy to Cloud Run, call it, then delete it

1. Create a service account for the deployed agent with one role, permission to call Gemini models:

   ```bash
   gcloud iam service-accounts create agents-cli-demo --display-name="Agents CLI demo agent"
   gcloud projects add-iam-policy-binding "$PROJECT_ID" \
     --member="serviceAccount:agents-cli-demo@${PROJECT_ID}.iam.gserviceaccount.com" \
     --role="roles/aiplatform.user" --condition=None
   ```

   The first command reports that the account was created. The second prints the updated policy.

2. Add a Cloud Run deployment target to the prototype. The identity flag makes the service run as an ordinary service account, which works in every project, including ones with no organization:

   ```bash
   agents-cli scaffold enhance . --deployment-target cloud_run \
     --cloud-run-identity-default service_account --region us-central1 --yes
   ```

   The output reports the files it added, such as a `Dockerfile` and deployment settings.

3. Preview the deploy without running it. `--dry-run` prints the full `gcloud` command:

   ```bash
   agents-cli deploy --project "$PROJECT_ID" --region us-central1 \
     --deployment-target cloud_run --service-name support-desk-cli \
     --service-account "agents-cli-demo@${PROJECT_ID}.iam.gserviceaccount.com" \
     --min-instances 0 --max-instances 1 \
     --update-env-vars GOOGLE_CLOUD_LOCATION=global \
     --dry-run
   ```

   Read the printed command. Check that it includes `--no-allow-unauthenticated` (Agents CLI always deploys privately), `--min-instances` set to `0`, your service account, and `GOOGLE_CLOUD_LOCATION=global`. `--region` is where the service runs. The environment variable sends the model calls to `global`, where current Gemini Flash models are offered.

4. Run the same command without `--dry-run`. If it asks you to confirm the project or to enable APIs such as Cloud Run, Cloud Build or Artifact Registry, answer `y`. The build takes a few minutes and ends with a service URL that ends in `run.app`.

   If the dry run did not show `GOOGLE_CLOUD_LOCATION=global`, set it after the deploy:

   ```bash
   gcloud run services update support-desk-cli --region us-central1 \
     --update-env-vars GOOGLE_CLOUD_LOCATION=global
   ```

5. Call the deployed agent. `agents-cli run` adds your identity token for you:

   ```bash
   SERVICE_URL=$(gcloud run services describe support-desk-cli --region us-central1 --format='value(status.url)')
   agents-cli run "What is the status of ticket T-1003?" --url "$SERVICE_URL" --mode adk
   ```

   The answer says T-1003 is resolved.

6. Prove that the service is private. Without a token, Cloud Run refuses the request:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" "$SERVICE_URL"
   ```

   The command prints `403` (or `401`).

7. Delete the service now, as described in Clean up.

## Check your work

- `agents-cli --version` prints a version, and `/skills list` in Gemini CLI showed the `google-agents-cli-*` skills.
- The playground or `agents-cli run` answered from your scaffolded agent.
- `app/agent.py` contains `get_ticket_status`, added by the coding agent after you approved each change.
- `agents-cli eval run` printed metric scores and a result line, and wrote files to `artifacts/grade_results/`.
- The deployed agent answered for T-1003, an unauthenticated request got `403` or `401`, and the service is now deleted.

## Clean up

1. Delete the Cloud Run service:

   ```bash
   gcloud run services delete support-desk-cli --region us-central1 --quiet
   ```

2. Find and delete the container image. List the repositories, then the images in the one the deploy used (often `cloud-run-source-deploy`):

   ```bash
   gcloud artifacts repositories list --location us-central1
   gcloud artifacts docker images list "us-central1-docker.pkg.dev/${PROJECT_ID}/cloud-run-source-deploy"
   ```

   Delete the `support-desk-cli` image, replacing the path if your repository has a different name:

   ```bash
   gcloud artifacts docker images delete \
     "us-central1-docker.pkg.dev/${PROJECT_ID}/cloud-run-source-deploy/support-desk-cli" \
     --delete-tags --quiet
   ```

3. Delete the service account:

   ```bash
   gcloud iam service-accounts delete "agents-cli-demo@${PROJECT_ID}.iam.gserviceaccount.com" --quiet
   ```

4. Delete the project folder: `rm -rf ~/support-desk-cli`.
5. You can keep `~/agents-cli-venv` and the installed skills. They cost nothing. Run `deactivate` to leave the virtual environment.

## Troubleshooting

- **`agents-cli: command not found`.** The virtual environment is not active. Run `source ~/agents-cli-venv/bin/activate`. In a new Cloud Shell tab you must activate it again.
- **The skills do not appear in `/skills list`.** Run `agents-cli update` to reinstall them, then `/skills reload` in Gemini CLI. Gemini CLI reads user skills from `~/.gemini/skills` and `~/.agents/skills`.
- **A flag is refused, for example `No such option`.** Agents CLI changes quickly. Run the command with `--help` to see the current flags, and check the CLI reference at `google.github.io/agents-cli/cli/`.
- **`NOT_FOUND` or "model not found" when the agent runs.** Check the `model=` value in `app/agent.py` and make sure `GOOGLE_CLOUD_LOCATION=global` is set in `.env` locally, and on the Cloud Run service after the deploy.
- **The deploy fails with a permission error.** Read the message. Your user needs to be an Owner of the lab project. If the error names the service account, check that `agents-cli-demo` exists and that you passed its full email.
