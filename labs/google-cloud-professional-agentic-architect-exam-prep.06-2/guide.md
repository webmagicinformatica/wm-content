# Lab: Expose an agent over A2A and call it from a coordinator

**Goal:** Publish your support-desk agent as an Agent2Agent (A2A) server and read its agent card. Then build a coordinator agent that hands ticket questions to it over A2A. Finally, see what happens when the remote agent is down.

**Where and cost:** Cloud Shell in your lab project, about 15 minutes. Cloud Shell is free. The only cost is a few small Gemini model calls, billed to your lab project. You create no cloud resources in this lab.

## Before you start

- You need the support-desk agent from the earlier ADK labs, with its `get_ticket_status` tool.
- This lab assumes the agents live in `~/agent-lab`, with the support-desk agent in `~/agent-lab/support_desk/`. If your folder names are different, use your own names in every command.
- ADK's A2A support is still changing. Treat the import paths and the agent card path below as correct when written, and check the current ADK documentation if one of them fails.

## Expose the support-desk agent over A2A

1. Open Cloud Shell from the console toolbar (the **Activate Cloud Shell** icon). Then go to your folder and activate the virtual environment:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   pip install "google-adk[a2a]"
   ```

   The install should finish with a "Successfully installed" line, or report that the requirements are already satisfied.

2. Check that the support-desk agent has its settings file:

   ```bash
   cat support_desk/.env
   ```

   You should see `GOOGLE_GENAI_USE_VERTEXAI=TRUE`, `GOOGLE_CLOUD_PROJECT=...` and `GOOGLE_CLOUD_LOCATION=global`, plus the `AGENT_MODEL=...` line from the first ADK lab.

   If the file is missing, create it. Keep `global` as the location, because current Gemini Flash models are offered there:

   ```bash
   echo "GOOGLE_GENAI_USE_VERTEXAI=TRUE" > support_desk/.env
   echo "GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)" >> support_desk/.env
   echo "GOOGLE_CLOUD_LOCATION=global" >> support_desk/.env
   ```

3. Create a small server file next to the agent folder:

   ```bash
   cat > a2a_server.py <<'EOF'
   from dotenv import load_dotenv

   load_dotenv("support_desk/.env")

   from google.adk.a2a.utils.agent_to_a2a import to_a2a
   from support_desk.agent import root_agent

   # Wraps the ADK agent in an A2A server and builds its agent card.
   a2a_app = to_a2a(root_agent, port=8001)
   EOF
   ```

4. Start the server on port 8001. This terminal tab is now busy, so leave it running.

   ```bash
   python -m uvicorn a2a_server:a2a_app --host localhost --port 8001
   ```

   Expect a line similar to `Uvicorn running on http://localhost:8001`.

5. Open a second terminal tab. Click the **+** (Open a new tab) icon at the top of the Cloud Shell terminal, then run:

   ```bash
   cd ~/agent-lab && source ~/adk-venv/bin/activate
   curl -s http://localhost:8001/.well-known/agent-card.json | python3 -m json.tool
   ```

   You should see JSON with the agent's `name`, `description`, a `url` of `http://localhost:8001` and a `skills` list built from the agent and its tool. If you get a "Not Found" error, try the older path `/.well-known/agent.json` instead.

## Build the coordinator

6. In the second tab, create the coordinator folder and copy the settings file into it:

   ```bash
   mkdir -p coordinator
   cp support_desk/.env coordinator/.env
   echo "from . import agent" > coordinator/__init__.py
   ```

7. Open `support_desk/agent.py` and note the model id it uses (the `MODEL` value, for example `gemini-3.8-flash`). Add that id to the coordinator's settings, replacing `your-model-id` with the real value. If `coordinator/.env` already has an `AGENT_MODEL=` line with that id, you can skip this step:

   ```bash
   echo "AGENT_MODEL=your-model-id" >> coordinator/.env
   ```

8. Create the coordinator agent:

   ```bash
   cat > coordinator/agent.py <<'EOF'
   import os

   from google.adk.agents import Agent
   from google.adk.agents.remote_a2a_agent import (
       AGENT_CARD_WELL_KNOWN_PATH,
       RemoteA2aAgent,
   )

   support_desk_remote = RemoteA2aAgent(
       name="support_desk_remote",
       description="Remote support-desk agent. Looks up the status of a support ticket by its ticket id.",
       agent_card=f"http://localhost:8001{AGENT_CARD_WELL_KNOWN_PATH}",
   )

   root_agent = Agent(
       name="coordinator",
       model=os.environ["AGENT_MODEL"],
       instruction=(
           "You are the front desk for customer support. "
           "For any question about a ticket, transfer to support_desk_remote. "
           "Never guess or invent a ticket status yourself. "
           "If the support desk is unavailable, say so plainly."
       ),
       sub_agents=[support_desk_remote],
   )
   EOF
   ```

   The coordinator has no ticket data of its own. Every status it reports has to come from the remote agent.

## Ask the coordinator a ticket question

9. In the second tab, start the ADK web UI on port 8000:

   ```bash
   adk web --port 8000
   ```

10. On the Cloud Shell toolbar, click **Web Preview > Change port**. Enter **Port number:** `8000`, then click **Change and Preview**. The ADK web UI opens in a new browser tab.

11. In the agent selector at the top left, choose **coordinator**.

12. Ask about a ticket that exists in your `get_ticket_status` dictionary. Replace the id with one of yours:

    `What is the status of ticket T-1001?`

13. Confirm that the coordinator delegated the question over A2A:
    - In the **Events** tab, you should see a `transfer_to_agent` call to `support_desk_remote`, followed by events from that agent.
    - In the first terminal tab, uvicorn should have logged one or more `POST` requests with `200 OK`.
    - The status in the answer should match your dictionary.

## Stop the remote agent

14. In the first terminal tab, press **Ctrl+C** to stop the A2A server.

15. In the ADK web UI, click **New Session**. A new session matters here: after a transfer, later messages in the same session stay with the remote agent. Ask the same ticket question again.

16. Read the result. You should see an error that says the remote agent could not be reached, either as an error event in the **Events** tab or in the log in the second terminal tab. You should not see an invented ticket status.

    If the coordinator answers with a status anyway, look at its instruction. That is exactly the failure the "never guess" rule is there to prevent.

## Check your work

- The coordinator's answer comes from the remote agent. The Events tab shows the transfer to `support_desk_remote`, and the A2A server's log shows the matching requests.
- With the remote agent stopped, the coordinator produces a clear error rather than a made-up answer.

## Clean up

- Press **Ctrl+C** in both terminal tabs to stop `adk web` and the A2A server, if it is still running.
- Nothing in the project was created.
- Keep `~/agent-lab`, including `support_desk/`, `coordinator/` and `a2a_server.py`. The evaluation labs continue in this folder.
