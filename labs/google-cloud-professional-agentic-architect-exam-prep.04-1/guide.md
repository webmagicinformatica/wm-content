# Lab: Build a support-desk agent with ADK and a function tool

**Goal:** Build a small support-desk agent with the Agent Development Kit (ADK). The agent uses a Gemini model on Agent Platform and one function tool, `get_ticket_status`, to look up tickets. You run it in the ADK web UI and watch each tool call in the events panel.

**Where and cost:** Cloud Shell in your lab project, plus the Cloud Shell web preview. Allow about 15 minutes. Cloud Shell is free. The agent makes a few small Gemini calls, which bill to your project or free trial credits. Check the current Agent Platform pricing page for rates.

## Before you start

- You need the lab project from the start of the course. The Vertex AI API (`aiplatform.googleapis.com`) must be enabled, and a budget alert must be set.
- Open the console and select your lab project in the project picker.
- Click **Activate Cloud Shell** (the terminal icon in the top bar) and wait for the prompt.

## Step 1: Create a virtual environment and install ADK

1. Check that Cloud Shell points at your lab project:

   ```bash
   gcloud config get-value project
   ```

   The output should be your lab project id. If it isn't, run `gcloud config set project YOUR_PROJECT_ID` with your own id.

2. Create a virtual environment outside the agent folder, activate it and install ADK:

   ```bash
   python3 -m venv ~/adk-venv
   source ~/adk-venv/bin/activate
   pip install --upgrade pip
   pip install google-adk
   ```

   The prompt now starts with `(adk-venv)`. The install ends with a "Successfully installed" line that lists `google-adk` and its dependencies.

3. Check that the `adk` command is available:

   ```bash
   adk --version
   ```

   You should see a version number. If you reopen Cloud Shell later, run `source ~/adk-venv/bin/activate` again.

## Step 2: Create the agent folder and `agent.py`

1. Choose the Gemini model id. In the console, go to **Agent Platform (Vertex AI) > Model Garden**. Open the current Gemini Flash model card and copy its model id. The exact menu labels can change, so check the current documentation if you can't find the page. Then set the id in Cloud Shell:

   ```bash
   export AGENT_MODEL_ID="gemini-3.8-flash"   # replace if Model Garden shows a newer Flash model id
   ```

2. Create the folder layout. ADK expects one folder per agent inside an "agents" folder:

   ```bash
   mkdir -p ~/agent-lab/support_desk
   cd ~/agent-lab
   ```

3. Create `__init__.py` so that ADK can import the agent:

   ```bash
   cat > support_desk/__init__.py <<'EOF'
   from . import agent
   EOF
   ```

4. Create the `.env` file. It tells ADK to call Gemini through Agent Platform with Application Default Credentials, so you never need an API key. Cloud Shell already provides those credentials for your signed-in user.

   ```bash
   cat > support_desk/.env <<EOF
   GOOGLE_GENAI_USE_VERTEXAI=TRUE
   GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   GOOGLE_CLOUD_LOCATION=global
   AGENT_MODEL=${AGENT_MODEL_ID}
   EOF
   cat support_desk/.env
   ```

   The output shows your real project id and model id. `GOOGLE_CLOUD_LOCATION` is the location ADK sends model calls to. Current Gemini Flash models are offered at `global`, not in a single region such as `us-central1`, so keep `global`. Later labs copy this file, so they use the same setting.

5. Create `agent.py`. It contains the function tool, which is backed by a small dictionary, and the `root_agent`:

   ```bash
   cat > support_desk/agent.py <<'EOF'
   import os

   from google.adk.agents import Agent

   # A tiny in-memory "ticket system" for the lab.
   TICKETS = {
       "T-1001": {"state": "open", "summary": "Cannot log in after a password reset"},
       "T-1002": {"state": "waiting on customer", "summary": "Invoice shows the wrong address"},
       "T-1003": {"state": "resolved", "summary": "Export to CSV failed"},
   }


   def get_ticket_status(ticket_id: str) -> dict:
       """Look up the current status of a support ticket.

       Use this whenever the user asks about a specific ticket.

       Args:
           ticket_id: The ticket id, for example "T-1001".

       Returns:
           A dict with "status" set to "success" and the ticket's state and summary,
           or "status" set to "error" and an error_message if the ticket does not exist.
       """
       key = ticket_id.strip().upper()
       ticket = TICKETS.get(key)
       if ticket is None:
           return {"status": "error", "error_message": f"No ticket found with id {key}."}
       return {"status": "success", "ticket_id": key, "state": ticket["state"], "summary": ticket["summary"]}


   root_agent = Agent(
       name="support_desk",
       model=os.environ["AGENT_MODEL"],
       description="Answers questions about support tickets.",
       instruction=(
           "You are a support-desk assistant. When the user asks about a ticket, "
           "call get_ticket_status with the ticket id and answer from its result. "
           "Never guess a ticket's status. If the tool returns an error, say so and "
           "ask the user to check the id. Keep answers to one or two sentences."
       ),
       tools=[get_ticket_status],
   )
   EOF
   ```

   If you prefer a visual editor, click **Open Editor** in the Cloud Shell toolbar and look at the three files under `agent-lab/support_desk`.

## Step 3: Run `adk web` and open the preview

1. From the agents folder (the folder above `support_desk`), start the web UI:

   ```bash
   cd ~/agent-lab
   adk web --port 8000
   ```

   The log ends with a line saying that the server is running on `http://127.0.0.1:8000`. Leave this tab running.

2. In the Cloud Shell toolbar, click **Web preview > Change port**. Set **Port number:** `8000`, then click **Change and Preview**. The ADK web UI opens in a new browser tab.

3. In the agent selector at the top left, choose `support_desk`.

If the preview page doesn't load, stop the server with Ctrl+C and talk to the agent in the terminal instead. Run `adk run support_desk` and type your questions at the prompt. The tool calls appear in the terminal log.

## Step 4: Ask about two tickets and inspect the events

1. In the chat box, type: `What is the status of ticket T-1001?`
   The agent should reply that the ticket is open.

2. Type: `Can you check T-1003 for me?`
   The agent should reply that the ticket is resolved.

3. Open the **Events** panel on the left. Each turn shows a sequence of events:
   - a function call to `get_ticket_status` with `ticket_id` set to the id you asked about
   - the function response with `"status": "success"` and the ticket's state
   - the model's final text answer

   Click an event to see its details. The labels can differ slightly between ADK versions.

4. Optional: ask about `T-9999`. The events show the tool returning `"status": "error"`, and the agent asks you to check the id instead of inventing a status.

## Check your work

- The agent answers "open" for T-1001 and "resolved" for T-1003.
- The events panel shows a `get_ticket_status` call for each ticket, with the correct `ticket_id`.

If the agent answers without calling the tool, check that `tools=[get_ticket_status]` is in `agent.py` and that the docstring is present. The model decides whether to call a tool from its name and description.

If you see an authentication or permission error, run `gcloud auth application-default login`. Also check that `GOOGLE_CLOUD_PROJECT` in `.env` is your lab project and that the Vertex AI API is enabled there.

If you see `NOT_FOUND` or "model not found", check the model id, and check on the model's page that it is offered at the location in `GOOGLE_CLOUD_LOCATION` (`global`).

## Clean up

- In the Cloud Shell tab running `adk web`, press Ctrl+C to stop the server.
- Keep `~/agent-lab/support_desk` and `~/adk-venv`. The next lab adds session state and memory to this same agent.
- Nothing else was created in your project.
