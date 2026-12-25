# Lab: Deploy the support-desk agent to Agent Runtime with managed sessions and Memory Bank

**Goal:** Run the support-desk agent on Agent Runtime (formerly Agent Engine), Google Cloud's managed hosting for agents. On Agent Runtime, conversations are stored as managed sessions, and long-term facts go to Memory Bank, with no database for you to run. You tell the agent a preference in one session and see it remembered in a brand-new session. Then you delete the deployment.

**Where and cost:** Cloud Shell in your lab project and the console. Allow about 30 minutes, of which the deploy takes several. Agent Runtime bills for the compute your agent uses while it runs, and sessions and Memory Bank bill by use. Memory Bank also uses a model to extract memories. A short lab like this is small, and part of it may fall in Agent Runtime's no-cost tier, but a deployment left running can keep costing money. Delete it at the end. Check the Agent Runtime pricing page (part of Agent Platform pricing) for current rates.

## Before you start

- Read the lesson "Running multi-agent systems on Google Cloud: Agent Runtime, Agent Registry and agent policies".
- Do the session state and memory lab first. There you used in-memory services and an optional standalone Memory Bank. Here the managed services come with the deployment.
- You need `~/adk-venv` and `~/agent-lab/support_desk/.env` from the earlier ADK labs.
- Agent Runtime and its SDK are changing quickly, and some names still use the older name, Agent Engine (for example `adk deploy agent_engine`). If a command fails, check the ADK page "Deploy to Agent Runtime" and the Agent Runtime documentation.

## Step 1: Prepare the environment

1. Open Cloud Shell, go to your agent folder and activate the virtual environment:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   ```

2. Upgrade ADK with its Google Cloud extras, which include the Agent Platform SDK (`google-cloud-agentplatform`) that the deploy and your test script use:

   ```bash
   pip install --upgrade "google-adk[gcp]"
   python -c "import agentplatform; print('Agent Platform SDK ready')"
   adk deploy agent_engine --help | head -5
   ```

   The second command prints `Agent Platform SDK ready`. The third shows the start of the help text for `adk deploy agent_engine`.

3. Enable the APIs that Agent Runtime needs:

   ```bash
   gcloud services enable aiplatform.googleapis.com cloudresourcemanager.googleapis.com
   ```

## Step 2: Create an agent that uses memory

1. Create a new agent folder and copy your connection settings:

   ```bash
   mkdir -p support_desk_cloud
   cp support_desk/.env support_desk_cloud/.env
   grep AGENT_MODEL support_desk_cloud/.env || echo "AGENT_MODEL=gemini-3.8-flash" >> support_desk_cloud/.env
   echo 'from . import agent' > support_desk_cloud/__init__.py
   cat support_desk_cloud/.env
   ```

   The output shows `GOOGLE_GENAI_USE_VERTEXAI=TRUE`, your project, `GOOGLE_CLOUD_LOCATION=global` and an `AGENT_MODEL=` line with your model ID. Change the model ID if the line was just added and yours is different.

   The `.env` file matters for the deploy. Its variables are sent to the deployed agent. Agent Runtime would otherwise set `GOOGLE_CLOUD_LOCATION` to the deployment region, `us-central1`, where current Gemini Flash models are not offered. Agent Runtime lets you override that variable, so the model calls still go to `global`.

2. Create `support_desk_cloud/agent.py`:

   ```bash
   cat > support_desk_cloud/agent.py <<'EOF'
   import os

   from google.adk.agents import Agent
   from google.adk.agents.callback_context import CallbackContext
   from google.adk.tools.preload_memory_tool import PreloadMemoryTool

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
       """
       key = ticket_id.strip().upper()
       ticket = TICKETS.get(key)
       if ticket is None:
           return {"status": "error", "error_message": f"No ticket found with id {key}."}
       return {"status": "success", "ticket_id": key, "state": ticket["state"], "summary": ticket["summary"]}


   async def save_turn_to_memory(callback_context: CallbackContext) -> None:
       """After each reply, send the latest events to the memory service.

       On Agent Runtime the memory service is Memory Bank, which extracts the facts
       worth keeping. wait_for_completion makes the lab easier to follow: the turn
       finishes only when the memories are ready. In production you would not wait.
       """
       await callback_context.add_events_to_memory(
           events=callback_context.session.events[-5:],
           custom_metadata={"wait_for_completion": True},
       )


   root_agent = Agent(
       name="support_desk_cloud",
       model=os.environ["AGENT_MODEL"],
       description="Answers questions about support tickets and remembers customer preferences.",
       instruction=(
           "You are a support-desk assistant. When the user asks about a ticket, call "
           "get_ticket_status and answer from its result. Never guess a ticket's status. "
           "You may be given memories from earlier conversations with this user. Use them, "
           "especially how the user prefers to be contacted, and say so when you do. "
           "Never store or repeat passwords or payment details. Keep answers short."
       ),
       tools=[get_ticket_status, PreloadMemoryTool()],
       after_agent_callback=save_turn_to_memory,
   )
   EOF
   ```

   How memory works in this agent:
   - **Writing:** after every reply, `save_turn_to_memory` sends the last few events to the memory service.
   - **Reading:** `PreloadMemoryTool` searches memory at the start of every turn and adds what it finds to the model's context. Memories are scoped to the app and the user ID, so one customer never sees another's.

3. Optional quick check before you deploy: run `adk run support_desk_cloud`, ask `What is the status of T-1001?`, and type `exit`. Locally ADK uses in-memory services, so this only proves the code runs. The real memory test happens in the cloud.

## Step 3: Deploy to Agent Runtime

1. Deploy from the folder that contains `support_desk_cloud`:

   ```bash
   cd ~/agent-lab
   adk deploy agent_engine \
     --project="$PROJECT_ID" \
     --region="$REGION" \
     --display_name="support-desk-cloud" \
     --description="Support-desk agent with managed sessions and Memory Bank" \
     support_desk_cloud
   ```

   What you see, in order:
   - `Reading environment variables from support_desk_cloud/.env`.
   - Two yellow lines saying it ignores `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` from `.env` because you passed `--project` and `--region`. Those lines are about **where the agent is deployed**. The variables in `.env` are still sent to the running agent, which is how its model calls reach `global`.
   - `Created a new instance: projects/<number>/locations/us-central1/reasoningEngines/<id>`.
   - After several minutes, `Deployed to Agent Platform: projects/.../reasoningEngines/<id>`, and a console link to view the agent.

2. Copy the full resource name from the last lines into a variable:

   ```bash
   export RUNTIME_NAME="projects/REPLACE/locations/us-central1/reasoningEngines/REPLACE"
   echo "$RUNTIME_NAME"
   ```

   Replace the value with the name the deploy printed. You need it to query and to delete the agent.

3. In the console, open **Agent Platform > Deployments** (search for `Agent Runtime` or `Deployments` in the top bar if you can't find it). You see `support-desk-cloud` in `us-central1`. A deployment includes its own managed sessions and Memory Bank: you did not create a database or a memory instance.

## Step 4: Remember a preference across two sessions

1. Create a small script that talks to the deployed agent through the Agent Platform SDK:

   ```bash
   cat > talk_to_cloud_agent.py <<'EOF'
   import asyncio
   import os
   import sys

   import agentplatform

   USER_ID = "customer-priya"
   client = agentplatform.Client(project=os.environ["PROJECT_ID"], location="us-central1")
   remote = client.runtimes.get(name=os.environ["RUNTIME_NAME"])


   def session_id_of(session):
       return session.get("id") if isinstance(session, dict) else session.id


   def show(event):
       content = event.get("content") or {}
       for part in content.get("parts") or []:
           call = part.get("function_call") or part.get("functionCall")
           if call:
               print(f"  [tool call] {call.get('name')} {call.get('args')}")
           if part.get("text"):
               print(f"  agent: {part['text'].strip()}")


   async def ask(session_id, text):
       print(f"\nyou: {text}")
       async for event in remote.async_stream_query(user_id=USER_ID, session_id=session_id, message=text):
           show(event)


   async def main(step):
       if step == "first":
           session = await remote.async_create_session(user_id=USER_ID)
           print("session:", session_id_of(session))
           await ask(session_id_of(session),
                     "Hi, I'm Priya. Please always contact me by email, never by phone. "
                     "What is the status of T-1002?")
       elif step == "second":
           session = await remote.async_create_session(user_id=USER_ID)
           print("session:", session_id_of(session))
           await ask(session_id_of(session),
                     "How should your team contact me about ticket T-1001?")
       elif step == "memories":
           print(await remote.async_search_memory(user_id=USER_ID, query="How does the user want to be contacted?"))
       elif step == "sessions":
           print(await remote.async_list_sessions(user_id=USER_ID))


   asyncio.run(main(sys.argv[1]))
   EOF
   ```

2. Session one: state the preference and ask about a ticket:

   ```bash
   python talk_to_cloud_agent.py first
   ```

   Expected output: a `session:` line with a new session ID, a `[tool call] get_ticket_status {'ticket_id': 'T-1002'}` line, and an answer that T-1002 is waiting on the customer. The reply may take longer than usual, because the callback waits for Memory Bank to finish extracting memories. The first request after a deploy can also be slow while an instance starts.

3. Check what Memory Bank stored:

   ```bash
   python talk_to_cloud_agent.py memories
   ```

   The output includes a memory with a fact such as "prefers to be contacted by email, not by phone". The wording is Memory Bank's own, because it extracts and rewrites facts rather than storing the chat word for word. If you see no memories yet, wait a minute and run it again.

4. Session two: a new conversation with no history. Ask how you should be contacted:

   ```bash
   python talk_to_cloud_agent.py second
   ```

   Expected output: a different session ID, and an answer that the team will contact you by email. The new session has no events from session one, so the preference came from Memory Bank through `PreloadMemoryTool`.

5. List the managed sessions for this user:

   ```bash
   python talk_to_cloud_agent.py sessions
   ```

   The output lists two sessions for `customer-priya`. They are stored by Agent Runtime and survive restarts and scaling. You never ran a session database.

6. In the console, open the `support-desk-cloud` deployment. Look for its **Sessions** and **Memories** views (the labels can differ) and find the two sessions and the stored preference.

## Check your work

- The deploy printed `Deployed to Agent Platform` with a `reasoningEngines` resource name.
- Session one called `get_ticket_status` for T-1002 and answered correctly.
- The memory search showed the email-only preference.
- Session two, a new session, answered "by email" without being told again.
- Two sessions are listed for `customer-priya`.

## Clean up

A deployed agent can keep costing money, so delete it now. `force=True` also deletes its sessions and Memory Bank memories.

1. Delete the deployment:

   ```bash
   python3 - <<'EOF'
   import os

   import agentplatform

   client = agentplatform.Client(project=os.environ["PROJECT_ID"], location="us-central1")
   client.runtimes.delete(name=os.environ["RUNTIME_NAME"], force=True)
   print("Deleted", os.environ["RUNTIME_NAME"])
   EOF
   ```

   The script prints `Deleted` and the resource name. If it fails with `FAILED_PRECONDITION` right after a conversation, Memory Bank is still finishing; wait a minute and run it again.

   **UI alternative:** on the **Deployments** page, open the **more actions** menu for `support-desk-cloud`, click **Delete**, then **Delete agent**.

   **REST alternative:**

   ```bash
   curl -s -X DELETE -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     "https://us-central1-aiplatform.googleapis.com/v1/${RUNTIME_NAME}?force=true"
   ```

2. Refresh the **Deployments** page and confirm `support-desk-cloud` is gone.
3. Keep the `support_desk_cloud` folder and the script if you like. They cost nothing. The later labs use your original `support_desk` agent.

## Troubleshooting

- **The deployed agent fails with `NOT_FOUND` or "model not found".** Its model calls are not going to `global`. Check that `support_desk_cloud/.env` contains `GOOGLE_CLOUD_LOCATION=global` and an `AGENT_MODEL=` line, then redeploy into the same instance by adding `--agent_engine_id=<id>` (the number at the end of `RUNTIME_NAME`) to the deploy command. In the console, the deployment's details show its environment variables.
- **The deploy fails while building or starting the container.** Open the logs link the deploy printed. An import error usually means a typo in `agent.py`: run `adk run support_desk_cloud` locally to find it. A missing package goes in a `requirements.txt` file inside the agent folder.
- **Session two does not know the preference.** Run the `memories` step. If it is empty, wait a minute and try again. Check that you used the same `USER_ID` in both sessions, because memories are scoped to the user. Also check that `PreloadMemoryTool()` and `after_agent_callback` are in `agent.py`.
- **`AttributeError` on `client.runtimes` or `async_stream_query`.** Your Agent Platform SDK is too old. Run `pip install --upgrade "google-adk[gcp]"`, which needs `google-cloud-agentplatform` 2.2 or later.
- **`403` or "permission denied" when you query or delete.** Make sure `gcloud config get-value project` shows your lab project and that you are an Owner of it. If the agent itself reports a permission error calling Gemini or Memory Bank, check the Agent Runtime setup page for the roles its service agent needs.
