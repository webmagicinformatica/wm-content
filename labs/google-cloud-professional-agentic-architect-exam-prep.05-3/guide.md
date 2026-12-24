# Lab: Write a custom MCP server over Firestore and register it in Agent Registry

**Goal:** Put a real ticket store behind your support-desk agent, the way the lesson on connecting agents to databases recommends: through a small MCP server with named, read-only tools instead of free-form queries. You store tickets in Firestore, write an MCP server with two tools, connect it to the agent with ADK's `McpToolset`, deploy the server privately to Cloud Run and register it in Agent Registry so other teams can find it.

**Where and cost:** Cloud Shell in your lab project and the console. Allow about 30 minutes. Firestore has a free daily quota and 1 GiB of free storage for one database per project, and five small documents stay well inside it. The Cloud Run service scales to zero, so it costs nothing while idle. You pay for a short Cloud Build run, a small container image in Artifact Registry and a few Gemini calls, which free tiers and trial credits usually cover. Registering servers in Agent Registry has no charge. Check the Firestore, Cloud Run and Agent Platform pricing pages, and the Agent Registry pricing page.

## Before you start

- Read the lessons "Connecting agents to databases and APIs: Google Cloud MCP servers and custom integrations" and "Agent Registry and Skill Registry: discovering and reusing capabilities".
- You need the ADK set-up from the earlier labs: `~/adk-venv`, and `~/agent-lab/support_desk` with its `.env` file.
- This lab builds a copy of the support-desk agent called `ticket_desk`. Your original `support_desk` agent and its `get_ticket_status` tool stay as they are, because the evaluation labs use them.
- If your project already has a Firestore database called `(default)` in Native mode, you can use it and skip creating one in Step 1.

## Step 1: Create Firestore and add some tickets

1. Open Cloud Shell, go to your agent folder and activate the virtual environment:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   ```

2. Enable the APIs this lab uses:

   ```bash
   gcloud services enable firestore.googleapis.com run.googleapis.com \
     cloudbuild.googleapis.com artifactregistry.googleapis.com agentregistry.googleapis.com
   ```

   The command ends with a line saying the operation finished successfully.

3. Check for an existing database, then create one in Native mode if there is none:

   ```bash
   gcloud firestore databases list
   gcloud firestore databases create --location=us-central1 --type=firestore-native
   ```

   The create command prints the new database, with `name` ending in `databases/(default)` and `type: FIRESTORE_NATIVE`. If the list already showed a `(default)` database in Native mode, skip the create command.

   **UI alternative:** open **Firestore** in the console, click **Create a Firestore database**, keep the ID `(default)`, choose **Native mode**, choose the region `us-central1`, and click **Create**.

4. Install the Firestore client and the MCP SDK. Version 2 of the official `mcp` package calls its high-level server class `MCPServer` (in version 1 it was called `FastMCP`):

   ```bash
   pip install --upgrade "google-adk[mcp]" "mcp>=2,<3" google-cloud-firestore
   python -c "from mcp.server import MCPServer; print('MCP SDK ready')"
   ```

   The last line prints `MCP SDK ready`.

5. Add five tickets with a small script:

   ```bash
   mkdir -p ticket_mcp
   cat > ticket_mcp/seed_tickets.py <<'EOF'
   import os

   from google.cloud import firestore

   TICKETS = {
       "T-1001": {"state": "open", "summary": "Cannot log in after a password reset", "customer": "C-1042"},
       "T-1002": {"state": "waiting on customer", "summary": "Invoice shows the wrong address", "customer": "C-1042"},
       "T-1003": {"state": "resolved", "summary": "Export to CSV failed", "customer": "C-2077"},
       "T-1004": {"state": "open", "summary": "Two-step verification code never arrives", "customer": "C-3150"},
       "T-1005": {"state": "open", "summary": "Charged twice for one invoice", "customer": "C-2077"},
   }

   db = firestore.Client(project=os.environ["PROJECT_ID"])
   for ticket_id, fields in TICKETS.items():
       db.collection("tickets").document(ticket_id).set(fields)
       print("saved", ticket_id)
   EOF
   python ticket_mcp/seed_tickets.py
   ```

   The script prints `saved T-1001` through `saved T-1005`. In the console, **Firestore > Data** now shows a `tickets` collection with five documents.

## Step 2: Write the MCP server

1. Create `ticket_mcp/server.py`. Each tool is a fixed, read-only operation. The model can only pass a ticket ID or a number, and the server caps how many rows it returns.

   ```bash
   cat > ticket_mcp/server.py <<'EOF'
   import os

   from google.cloud import firestore
   from google.cloud.firestore_v1.base_query import FieldFilter
   from mcp.server import MCPServer
   from mcp.server.transport_security import TransportSecuritySettings

   mcp = MCPServer("support-tickets")
   _db = None


   def _client() -> firestore.Client:
       global _db
       if _db is None:
           # Locally the project comes from the environment; on Cloud Run it is detected.
           _db = firestore.Client(project=os.environ.get("GOOGLE_CLOUD_PROJECT"))
       return _db


   @mcp.tool()
   def get_ticket(ticket_id: str) -> dict:
       """Get one support ticket by its id, for example T-1001.

       Use this when the user asks about a specific ticket.
       """
       key = ticket_id.strip().upper()
       snapshot = _client().collection("tickets").document(key).get()
       if not snapshot.exists:
           return {"status": "error", "error": "ticket_not_found",
                   "hint": f"No ticket {key}. Ask the user to check the id."}
       return {"status": "success", "ticket_id": key, **snapshot.to_dict()}


   @mcp.tool()
   def list_open_tickets(limit: int = 5) -> dict:
       """List open support tickets, up to `limit` tickets (maximum 10).

       Use this when the user asks which tickets are still open.
       """
       limit = max(1, min(int(limit), 10))
       query = _client().collection("tickets").where(filter=FieldFilter("state", "==", "open")).limit(limit)
       tickets = [{"ticket_id": doc.id, **doc.to_dict()} for doc in query.stream()]
       return {"status": "success", "count": len(tickets), "tickets": tickets}


   if __name__ == "__main__":
       port = os.environ.get("PORT")
       if port:
           # On Cloud Run: serve Streamable HTTP on the port Cloud Run gives us.
           # Cloud Run's IAM check runs before any request reaches this code, and no
           # browser calls this server, so the localhost-only Host check is switched off.
           mcp.run(
               transport="streamable-http",
               host="0.0.0.0",
               port=int(port),
               transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
           )
       else:
           # Locally: stdio, so the agent can start the server as a child process.
           mcp.run()
   EOF
   ```

   Three design choices from the lesson are in this code:
   - **Named tools, not free-form queries.** The model cannot write its own Firestore query.
   - **A row limit.** `list_open_tickets` never returns more than 10 tickets.
   - **Errors the agent can act on.** A missing ticket returns a short error with a hint, not a stack trace.

## Step 3: Connect the server to the agent over stdio

1. Create the `ticket_desk` agent. It copies the support-desk connection settings and uses the MCP tools instead of the dictionary:

   ```bash
   mkdir -p ticket_desk
   cp support_desk/.env ticket_desk/.env
   grep AGENT_MODEL ticket_desk/.env || echo "AGENT_MODEL=gemini-3.8-flash" >> ticket_desk/.env
   echo 'from . import agent' > ticket_desk/__init__.py
   ```

   The `grep` prints your `AGENT_MODEL=...` line. If it printed nothing, the second half added one: change it to your own model ID if it differs.

2. Create `ticket_desk/agent.py`:

   ```bash
   cat > ticket_desk/agent.py <<'EOF'
   import os
   import sys

   from google.adk.agents import Agent
   from google.adk.tools.mcp_tool import McpToolset
   from google.adk.tools.mcp_tool.mcp_session_manager import (
       StdioConnectionParams,
       StreamableHTTPConnectionParams,
   )
   from mcp import StdioServerParameters

   SERVER_FILE = os.path.join(
       os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ticket_mcp", "server.py"
   )

   remote_url = os.environ.get("TICKET_MCP_URL")
   if remote_url:
       # A remote MCP server over Streamable HTTP (used in Step 4).
       connection = StreamableHTTPConnectionParams(url=remote_url, timeout=30)
   else:
       # A local MCP server: ADK starts server.py as a child process and talks over stdio.
       connection = StdioConnectionParams(
           server_params=StdioServerParameters(
               command=sys.executable, args=[SERVER_FILE], env=dict(os.environ)
           ),
           timeout=30,
       )

   ticket_tools = McpToolset(
       connection_params=connection,
       tool_filter=["get_ticket", "list_open_tickets"],
   )

   root_agent = Agent(
       name="ticket_desk",
       model=os.environ["AGENT_MODEL"],
       description="Answers questions about support tickets from the live ticket store.",
       instruction=(
           "You are a support-desk assistant. For a question about one ticket, call "
           "get_ticket. For questions about which tickets are open, call "
           "list_open_tickets. Answer only from the tool results and never guess a "
           "status. If a tool returns an error, follow its hint. Keep answers short."
       ),
       tools=[ticket_tools],
   )
   EOF
   ```

   `tool_filter` lists the tools the agent may use. That matters more for third-party servers that offer many tools, but it is a good habit here too.

3. Start the web UI from `~/agent-lab`:

   ```bash
   adk web --port 8000
   ```

4. Click **Web preview > Change port**, enter `8000`, click **Change and Preview**, and select `ticket_desk`.
5. Ask these two questions:
   - `What is the status of T-1004?` The answer says it is open and mentions the two-step verification code.
   - `Which tickets are still open?` The answer lists T-1001, T-1004 and T-1005.
6. In the **Events** panel, confirm you see calls to `get_ticket` and `list_open_tickets`, and that their responses contain the Firestore data.
7. Stop the server with **Ctrl+C**.

**Fallback:** run `adk run ticket_desk` and type the questions at the prompt. Type `exit` to quit.

## Step 4: Deploy the MCP server to Cloud Run

A stdio server only works on your own machine. To share it, and to register it, the server needs an address. You deploy it privately, with its own read-only identity.

1. Create a service account that can only read Firestore:

   ```bash
   gcloud iam service-accounts create ticket-mcp --display-name="Ticket MCP server"
   gcloud projects add-iam-policy-binding "$PROJECT_ID" \
     --member="serviceAccount:ticket-mcp@${PROJECT_ID}.iam.gserviceaccount.com" \
     --role="roles/datastore.viewer" --condition=None
   ```

   **Cloud Datastore Viewer** gives read-only access to Firestore data. The server cannot change or delete tickets.

2. Add the files Cloud Run needs to build the server from source:

   ```bash
   cat > ticket_mcp/requirements.txt <<'EOF'
   mcp>=2,<3
   google-cloud-firestore
   EOF
   echo 'web: python server.py' > ticket_mcp/Procfile
   ```

3. Deploy. `--no-allow-unauthenticated` keeps it private, and `--min-instances 0` lets it scale to zero:

   ```bash
   cd ~/agent-lab/ticket_mcp
   gcloud run deploy ticket-mcp --source . --region us-central1 \
     --no-allow-unauthenticated \
     --service-account "ticket-mcp@${PROJECT_ID}.iam.gserviceaccount.com" \
     --min-instances 0 --max-instances 1
   cd ~/agent-lab
   ```

   If asked to create an Artifact Registry repository, answer `y`. The build takes a few minutes and ends with a **Service URL** that ends in `run.app`.

4. Open a second Cloud Shell tab (the **+** icon). Start the Cloud Run proxy there. It forwards local requests to the private service and adds your identity to each one:

   ```bash
   gcloud run services proxy ticket-mcp --region us-central1 --port 3000
   ```

   If it asks to install a component, answer `Y`. It then reports that it is proxying to the service on `http://127.0.0.1:3000`. Leave it running.

5. Back in the first tab, start the agent against the remote server. The MCP endpoint lives at the path `/mcp`:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   TICKET_MCP_URL=http://localhost:3000/mcp adk web --port 8000
   ```

6. Open the preview again, select `ticket_desk` and ask `What is the status of T-1005?` The answer says it is open (charged twice). The proxy tab logs the requests, and the events show the `get_ticket` call.
7. Stop `adk web` with **Ctrl+C**. Leave the proxy running for now if you like, or stop it with **Ctrl+C**.

8. Check that the service refuses callers without a token:

   ```bash
   SERVICE_URL=$(gcloud run services describe ticket-mcp --region us-central1 --format='value(status.url)')
   curl -s -o /dev/null -w "%{http_code}\n" -X POST "$SERVICE_URL/mcp"
   ```

   The command prints `403` (or `401`).

## Step 5: Register the server in Agent Registry

Registering is how other teams and agents discover the server, its owner and its tools, instead of copying the code.

1. Describe the tools in a tool specification file. The annotations tell readers, and policy tools such as Agent Gateway, that both tools only read data:

   ```bash
   cat > ticket_mcp/toolspec.json <<'EOF'
   {
     "tools": [
       {
         "name": "get_ticket",
         "description": "Get one support ticket by its id, for example T-1001.",
         "annotations": {"title": "Get ticket", "readOnlyHint": true, "idempotentHint": true}
       },
       {
         "name": "list_open_tickets",
         "description": "List open support tickets, up to a limit of 10.",
         "annotations": {"title": "List open tickets", "readOnlyHint": true, "idempotentHint": true}
       }
     ]
   }
   EOF
   ```

2. Register the server with its endpoint URL and tool specification:

   ```bash
   gcloud agent-registry services create support-tickets-mcp \
     --project="$PROJECT_ID" \
     --location=us-central1 \
     --display-name="Support tickets MCP" \
     --mcp-server-spec-type=tool-spec \
     --mcp-server-spec-content=ticket_mcp/toolspec.json \
     --interfaces=url=${SERVICE_URL}/mcp,protocolBinding=jsonrpc
   ```

   The command reports that the service was created.

3. List the MCP servers in the registry:

   ```bash
   gcloud agent-registry mcp-servers list --project="$PROJECT_ID" --location=us-central1 \
     --filter="displayName='Support tickets MCP'"
   ```

   You see one entry for `Support tickets MCP`.

4. In the console, open **Agent Registry** (search for it in the top bar) and select the **MCP servers** tab. Open `Support tickets MCP` and check that it shows the endpoint URL and the two tools, both marked read-only.

   **UI alternative for step 2:** on the **MCP servers** tab, click **Add MCP server**. Enter the display name, a description and the region `us-central1`. Under **Tool specification**, enter the endpoint URL (your service URL followed by `/mcp`) and paste the contents of `toolspec.json`. Don't use **Import tools**: it only works for public servers, and yours is private. Click **Next**, select both tools and click **Save**.

   A registry entry is a catalogue listing, not a permission. A caller still needs the Cloud Run Invoker role to reach the server, and the server still reads Firestore only as `ticket-mcp`.

   You may also see entries you did not create. Google Cloud's own remote MCP servers are registered automatically in the `global` location when their APIs are enabled. Another option for your own servers is `gcloud beta run deploy` with `--functional-type=mcp-server`, which registers a Cloud Run service automatically. This lab registers manually so you can see every field.

## Check your work

- **Firestore > Data** shows the `tickets` collection with five documents.
- Locally over stdio, `ticket_desk` answered from Firestore, and the events showed `get_ticket` and `list_open_tickets` calls.
- Through the proxy, the agent answered from the Cloud Run server, and a request without a token got `403` or `401`.
- Agent Registry lists `Support tickets MCP` with its URL and two read-only tools.

## Clean up

Stop `adk web` and the proxy with **Ctrl+C**. Then delete everything that could cost money or that you no longer need:

1. Remove the registry entry:

   ```bash
   gcloud agent-registry services delete support-tickets-mcp --project="$PROJECT_ID" --location=us-central1
   ```

2. Delete the Cloud Run service and its image:

   ```bash
   gcloud run services delete ticket-mcp --region us-central1 --quiet
   gcloud artifacts docker images list "us-central1-docker.pkg.dev/${PROJECT_ID}/cloud-run-source-deploy"
   gcloud artifacts docker images delete \
     "us-central1-docker.pkg.dev/${PROJECT_ID}/cloud-run-source-deploy/ticket-mcp" --delete-tags --quiet
   ```

   If the list shows the image in a different repository, use that path instead.

3. Delete the service account:

   ```bash
   gcloud iam service-accounts delete "ticket-mcp@${PROJECT_ID}.iam.gserviceaccount.com" --quiet
   ```

4. Delete the Firestore database if you created it for this lab and use Firestore for nothing else:

   ```bash
   gcloud firestore databases delete --database="(default)"
   ```

   Confirm when asked. If you want to keep the database, delete only the tickets instead: in **Firestore > Data**, open the `tickets` collection's menu and choose **Delete collection**.

5. Keep the `~/agent-lab/ticket_mcp` and `ticket_desk` folders if you like. They cost nothing.

## Troubleshooting

- **The agent hangs or reports a timeout when it starts the MCP tools.** Run `python ticket_mcp/server.py` by itself. It should wait silently (it is waiting for a client on stdin); press **Ctrl+C** to stop it. If it prints an import error instead, run the `pip install` command from Step 1 again with the virtual environment active.
- **`ModuleNotFoundError: No module named 'mcp.server.fastmcp'` or `cannot import name 'MCPServer'`.** You are mixing MCP SDK versions. This lab uses version 2, where the class is `MCPServer`. Run `pip install "mcp>=2,<3"`. Older tutorials that import `FastMCP` were written for version 1.
- **`PermissionDenied` or `403` from Firestore on Cloud Run.** The service is not running as `ticket-mcp`, or the role has not taken effect yet. Run `gcloud run services describe ticket-mcp --region us-central1 --format='value(spec.template.spec.serviceAccountName)'` and wait a minute after granting the role.
- **`421 Misdirected Request` or "Invalid Host header" from the Cloud Run server.** The server's Host check is still on. Make sure the `transport_security` argument in `server.py` is present, then redeploy.
- **`gcloud agent-registry` is not recognised, or a flag is refused.** Cloud Shell may not have the newest gcloud release yet. Use the console steps in Step 5 instead, and check the Agent Registry documentation page "Register MCP servers" for the current command.
