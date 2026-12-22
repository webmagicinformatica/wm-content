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

   MODEL = "gemini-2.5-flash"  # replace with the model id from the previous lab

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

To use managed memory, create an Agent Runtime instance and point `adk web` at it. The API below may change, so check the current Memory Bank documentation before you run it. Use your own project id and your own region.

```python
import vertexai
client = vertexai.Client(project="agent-lab-xy", location="us-central1")
engine = client.agent_engines.create()
print(engine.api_resource.name)  # projects/.../reasoningEngines/ENGINE_ID
```

Then run `adk web --memory_service_uri="agentengine://ENGINE_ID"` and repeat steps 12 to 14. Memory Bank extracts memories in the background, so allow a little time before you ask in the new session.

## Check your work

- In one session, the **State** tab showed `customer_name`, and the agent used the name.
- In a new session without memory, the name was gone.
- With the memory service, a third session called `load_memory` and returned the name and ticket from the earlier conversation.

## Clean up

- Stop `adk web` with **Ctrl+C**. The in-memory sessions and memories are discarded.
- Keep the agent folder and the new code. The next labs build on it.
- If you created a Memory Bank instance, delete it:

  ```python
  import vertexai
  client = vertexai.Client(project="agent-lab-xy", location="us-central1")  # your project id
  client.agent_engines.delete(name="projects/.../reasoningEngines/ENGINE_ID", force=True)
  ```

  Then confirm it no longer appears in the console under Agent Platform. The menu location may change, so check the current documentation.
