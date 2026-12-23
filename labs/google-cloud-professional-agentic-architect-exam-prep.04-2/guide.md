# Lab: Add session state and memory to the support-desk agent

**Goal:** Give the support-desk agent a short-term notepad (session state) and a long-term memory. You will see that state lasts for one conversation only, while memory carries a fact into a new conversation.

**Where and cost:** Cloud Shell in your lab project, about 15 minutes. The main path uses ADK's built-in in-memory services, so the only cost is a few small Gemini calls. An optional step uses Agent Platform Memory Bank, which creates a managed resource that may cost money. Check the current pricing page before you try it.

**Before you start:** You need the agent folder from the previous lab. It contains `agent.py` with a `root_agent` and the `get_ticket_status` tool, and a `.env` file that points to Gemini on Agent Platform. Keep that `.env` file as it is.

## Write the customer's name into session state

1. Open Cloud Shell, go to the parent folder of your agent folder, and turn on the virtual environment from the previous lab. The commands below use the name `support_desk` for the agent folder. Use your own folder names if they are different.

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   ```

2. Open `support_desk/agent.py` in the Cloud Shell Editor and replace its contents with the code below. Set `MODEL` to the same model id you used in the previous lab.

   ```python
   from google.adk.agents import Agent
   from google.adk.tools import ToolContext

   MODEL = "gemini-3.8-flash"  # use the same model id as AGENT_MODEL in support_desk/.env

   TICKETS = {
       "T-1001": "open: waiting for an engineer",
       "T-1002": "resolved: password reset completed",
   }

   def get_ticket_status(ticket_id: str) -> dict:
       """Returns the current status of a support ticket, for example T-1001."""
       status = TICKETS.get(ticket_id.upper())
       if status is None:
           return {"error": f"No ticket found with id {ticket_id}"}
       return {"ticket_id": ticket_id.upper(), "status": status}

   def remember_customer_name(name: str, tool_context: ToolContext) -> dict:
       """Saves the customer's name for this conversation. Call it when the customer tells you their name."""
       tool_context.state["customer_name"] = name
       return {"saved": True, "customer_name": name}

   root_agent = Agent(
       name="support_desk",
       model=MODEL,
       instruction=(
           "You are a polite support-desk assistant. "
           "The customer's name, if known: {customer_name?}. "
           "If the name is known, greet the customer by name. "
           "When a customer tells you their name, call remember_customer_name. "
           "Use get_ticket_status to look up tickets."
       ),
       tools=[get_ticket_status, remember_customer_name],
   )
   ```

   The `{customer_name?}` placeholder reads the value from session state into the instruction. The `?` means "leave it empty if the value is not set yet". The key has no prefix, so the state belongs to this session only.

3. Start the web UI:

   ```bash
   adk web
   ```

4. In Cloud Shell, select **Web preview > Change port** (port `8000`, then **Change and Preview**). In the agent dropdown at the top left, select **support_desk**.

5. Type: `Hi, my name is Priya. What is the status of T-1001?`

6. In the left panel, open the **Events** tab and confirm there is a `remember_customer_name` call. Then open the **State** tab. You should see `customer_name: Priya`. The tab names can change between ADK versions.

7. Type: `Do you remember my name?` The agent should answer "Priya", because the name is now in its instruction.

## Show the name is gone in a new session

8. Select **New Session** (top right) and type: `What is my name?` The agent should say it does not know. The **State** tab for this session is empty, because session-scoped state does not carry over to a new session.

9. Stop the server in Cloud Shell with **Ctrl+C**.

## Add a memory service and save conversations to it

10. Edit `agent.py`. Change the import line, add a callback above `root_agent`, and update `root_agent`:

    ```python
    from google.adk.tools import ToolContext, load_memory

    async def save_to_memory(callback_context):
        """After each agent turn, copy this session into the memory service."""
        ctx = callback_context._invocation_context
        await ctx.memory_service.add_session_to_memory(ctx.session)

    root_agent = Agent(
        name="support_desk",
        model=MODEL,
        instruction=(
            "You are a polite support-desk assistant. "
            "The customer's name, if known: {customer_name?}. "
            "If the name is known, greet the customer by name. "
            "When a customer tells you their name, call remember_customer_name. "
            "Use get_ticket_status to look up tickets. "
            "If you need facts from earlier conversations, such as the customer's "
            "name or past tickets, call load_memory first."
        ),
        tools=[get_ticket_status, remember_customer_name, load_memory],
        after_agent_callback=save_to_memory,
    )
    ```

    `adk web` uses an in-memory memory service by default. The callback follows the pattern in the ADK memory documentation. It saves the session after every turn, which is fine for a lab. In production you would usually save once, when the conversation ends.

11. Run `adk web` again and reopen the preview on port 8000. Restarting clears all in-memory sessions and memory, so you start fresh.

12. In the first session, type: `Hi, I'm Priya. Please check T-1002.`

## Ask the agent what it remembers in a third session

13. Select **New Session** and type: `What is my name, and which ticket did I ask about last time?`

14. In the **Events** tab, confirm the agent called `load_memory`. The answer should mention Priya and T-1002. Session state is still empty in this session, so the answer came from memory, not from state.

### Optional: use Memory Bank instead (may cost money)

To use managed memory, create a standalone Memory Bank instance and point `adk web` at it. This uses the Agent Platform SDK, which is new and still changing, so check the current Memory Bank documentation if a call fails. You create the instance at the `global` location, the same location your `.env` file uses for model calls.

1. Stop `adk web` with **Ctrl+C**. Install the SDK and create the instance:

   ```bash
   pip install "google-cloud-agentplatform>=2.0.1"
   export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   python3 - <<'EOF'
   import os
   import agentplatform

   client = agentplatform.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"], location="global")
   memory_bank = client.memory_banks.create(config={"display_name": "support-desk-memory"})
   print(memory_bank.name)
   EOF
   ```

   Creating the instance can take a minute. The last line printed is the instance's full resource name, which starts with `projects/` and contains `locations/global`. Copy it somewhere: you need it to delete the instance. The instance ID is the number at the end of the name.

2. Start `adk web` with the instance as the memory service. Replace `REPLACE_WITH_ID` with the number from step 1:

   ```bash
   export GOOGLE_CLOUD_LOCATION=global
   export MEMORY_BANK_ID=REPLACE_WITH_ID
   adk web --memory_service_uri="agentengine://${MEMORY_BANK_ID}"
   ```

   ADK reads the project and location for the instance from these environment variables. A new instance can return a `403` error for the first few seconds after it is created; if your first message fails that way, wait 30 seconds and send it again.

3. Reopen the preview on port 8000 and repeat steps 12 to 14. Memory Bank extracts memories in the background, so allow a minute before you ask in the new session.

## Check your work

- In one session, the **State** tab showed `customer_name`, and the agent used the name.
- In a new session without memory, the name was gone.
- With the memory service, a third session called `load_memory` and returned the name and ticket from the earlier conversation.

## Clean up

- Stop `adk web` with **Ctrl+C**. The in-memory sessions and memories are discarded.
- Keep the agent folder and the new code. The next labs build on it.
- If you created a Memory Bank instance, delete it. Replace `MEMORY_BANK_NAME` with the full name printed when you created it:

  ```bash
  export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
  python3 - <<'EOF'
  import os
  import agentplatform

  client = agentplatform.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"], location="global")
  client.memory_banks.delete(name="MEMORY_BANK_NAME", force=True)
  EOF
  ```

  Then open the **Memory Bank** page in the console (search for `Memory Bank` in the top search bar) and confirm `support-desk-memory` is no longer listed. You can also delete it from that page: open the **more actions** menu for the instance and choose **Delete**.
