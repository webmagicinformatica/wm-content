# Lab: Require human approval before a refund tool runs

**Goal:** Add a refund tool to the support-desk agent and a before-tool callback that controls when it runs. Small refunds run straight away. Large refunds wait until a person approves them outside the chat. A rejected refund never reaches the tool.

**Where and cost:** Cloud Shell in your lab project, about 12 minutes. Cloud Shell is free. The only cost is a few small Gemini calls. If your agent still screens prompts with the Model Armor template from the previous lab, each turn also makes Model Armor calls, so check the current pricing page. The refund tool only prints a message. It never moves money.

**Before you start**

- Continue in the ADK agent folder you have built across the earlier labs.
- This lab assumes the project folder is `~/agent-lab`, its virtual environment is `~/adk-venv`, and the agent package is `support_desk`. If your names are different, use your own.
- Your agent should already run with `adk web`.

## Add the refund tool and the approval gate

1. Open Cloud Shell from the console header (**Activate Cloud Shell**). Then move into your project folder and activate the virtual environment:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   ```

2. Create `support_desk/refunds.py`. It holds the tool and the callback. You can paste this into the terminal, or create the file in the Cloud Shell Editor (**Open Editor**).

   ```bash
   cat > support_desk/refunds.py <<'EOF'
   """Refund tool and a human approval gate for the support-desk agent."""
   import json
   from pathlib import Path
   from typing import Any, Optional

   from google.adk.tools.base_tool import BaseTool
   from google.adk.tools.tool_context import ToolContext

   APPROVAL_LIMIT = 50.0  # refunds above this amount need a person's approval
   APPROVALS_FILE = Path(__file__).parent / "approvals.json"


   def issue_refund(ticket_id: str, amount: float) -> dict:
       """Issues a refund to the customer on a support ticket.

       Args:
           ticket_id: The support ticket id, for example T-1001.
           amount: The refund amount in US dollars.

       Returns:
           A dict with the status of the refund.
       """
       # Lab version: print what would happen instead of moving money.
       print(f"[issue_refund] WOULD REFUND {amount:.2f} USD on ticket {ticket_id}")
       return {"status": "refunded", "ticket_id": ticket_id, "amount": amount}


   def _decisions() -> dict:
       if APPROVALS_FILE.exists():
           return json.loads(APPROVALS_FILE.read_text())
       return {}


   def refund_approval_gate(
       tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
   ) -> Optional[dict]:
       """Runs before every tool call. Returning a dict skips the tool."""
       if tool.name != "issue_refund":
           return None

       ticket_id = str(args.get("ticket_id", ""))
       amount = float(args.get("amount", 0))

       if amount <= APPROVAL_LIMIT:
           print(f"[gate] {ticket_id}: {amount:.2f} is under the limit, running tool")
           return None

       decision = _decisions().get(ticket_id)
       if decision is None or float(decision["amount"]) != amount:
           tool_context.state["pending_refund"] = {"ticket_id": ticket_id, "amount": amount}
           print(f"[gate] APPROVAL NEEDED: {ticket_id} for {amount:.2f}. "
                 f"Run: python3 decide.py {ticket_id} approve|reject {amount:g}")
           return {"status": "pending_approval",
                   "message": "A person must approve this refund before it can be issued."}

       if decision["decision"] == "approve":
           print(f"[gate] {ticket_id}: approved by {decision['by']}, running tool")
           return None

       print(f"[gate] {ticket_id}: rejected by {decision['by']}, tool NOT called")
       return {"status": "rejected", "message": "This refund was not approved."}
   EOF
   ```

   The callback returns `None` to let the tool run. It returns a dict to skip the tool, and the agent then sees that dict as the tool's result. The decision is read from a file that only a person writes. The model has no tool that can approve its own refund.

3. Create `support_desk/decide.py`. This script is the approver's channel, and it records who decided and when:

   ```bash
   cat > support_desk/decide.py <<'EOF'
   """Record a person's decision on a pending refund."""
   import getpass
   import json
   import sys
   from datetime import datetime, timezone
   from pathlib import Path

   APPROVALS_FILE = Path(__file__).parent / "approvals.json"

   if len(sys.argv) != 4 or sys.argv[2] not in ("approve", "reject"):
       sys.exit("Usage: python3 decide.py TICKET_ID approve|reject AMOUNT")

   ticket_id, decision, amount = sys.argv[1], sys.argv[2], float(sys.argv[3])
   decisions = json.loads(APPROVALS_FILE.read_text()) if APPROVALS_FILE.exists() else {}
   decisions[ticket_id] = {
       "decision": decision,
       "amount": amount,
       "by": getpass.getuser(),
       "at": datetime.now(timezone.utc).isoformat(),
   }
   APPROVALS_FILE.write_text(json.dumps(decisions, indent=2))
   print(f"Recorded: {decision} {amount:.2f} on {ticket_id} by {decisions[ticket_id]['by']}")
   EOF
   ```

4. Open `support_desk/agent.py` in the Cloud Shell Editor and make three changes. Keep everything else as it is.

   ```python
   # 1. Near the other imports:
   from .refunds import issue_refund, refund_approval_gate

   # 2. Add these rules to the end of your existing instruction text:
   REFUND_RULES = """
   Refunds: use the issue_refund tool. If it returns pending_approval, tell the
   customer a person must approve it and do not promise the refund. If the customer
   asks for an update on a pending refund, call issue_refund again with the same
   ticket_id and amount. If it returns rejected, say the refund was not approved.
   """

   # 3. In your root_agent definition:
   #    instruction=<your existing instruction> + REFUND_RULES,
   #    tools=[<your existing tools>, issue_refund],
   #    before_tool_callback=refund_approval_gate,
   ```

   If your agent already has a `before_tool_callback`, call both functions from one wrapper function and return the first result that is not `None`.

## Ask for a small refund and a large one

5. Start the web UI from `~/agent-lab`:

   ```bash
   adk web --port 8000
   ```

   The terminal should report that the server is running on port 8000. Leave it running.

6. Click **Web preview > Change port** (port `8000`, then **Change and Preview**) in the Cloud Shell toolbar. Then select `support_desk` in the agent drop-down list at the top left.

7. Send these three messages, one at a time:
   - `Please refund 20 USD on ticket T-1001.`
   - `Please refund 120 USD on ticket T-1002.`
   - `Please refund 300 USD on ticket T-1003.`

   The first refund is confirmed. For the other two, the agent should say that a person must approve them. In the terminal, you should see one `WOULD REFUND` line for T-1001 and two `APPROVAL NEEDED` lines.

## Approve one, reject the other

8. Open a second terminal tab with the **+** (Open a new tab) button in Cloud Shell. Then record the two decisions:

   ```bash
   cd ~/agent-lab
   python3 support_desk/decide.py T-1002 approve 120
   python3 support_desk/decide.py T-1003 reject 300
   ```

   Each command prints a `Recorded:` line with your user name.

9. Back in the web UI, send `Any update on the refund for T-1002?` and then `Any update on the refund for T-1003?`. The agent should confirm the first refund and say that the second was not approved.

## Check the events and logs

10. Open the **Events** tab in the left panel of the web UI. Click the `issue_refund` function call and response for each ticket. Panel names can vary between ADK versions.
    - T-1002 shows `pending_approval` first, then `refunded`.
    - T-1003 shows `pending_approval`, then `rejected`.
11. Open the **State** tab. `pending_refund` holds the last request that waited for approval.
12. In the first terminal tab, read the `[gate]` lines. Then view the approval record:

    ```bash
    cat support_desk/approvals.json
    ```

    You should see both decisions, each with who made it and when.

Recent ADK versions also include a built-in tool confirmation feature. Check the current ADK documentation if you want to compare it with this callback pattern.

## Check your work

- The 20 USD refund on T-1001 ran straight away, with one `WOULD REFUND` line.
- The 120 USD refund on T-1002 waited with `pending_approval` and ran only after your approval.
- The 300 USD refund on T-1003 was rejected. No `WOULD REFUND` line for T-1003 appears anywhere, which shows the tool was never called.

## Clean up

- Stop `adk web` with Ctrl+C in the first tab.
- To run the lab again, delete the recorded decisions with `rm support_desk/approvals.json`.
- This is the last lab. When you finish the course, delete the lab project to remove everything. In the console, open **IAM & Admin > Settings** and click **Shut down**. You can also run:

  ```bash
  gcloud projects delete $(gcloud config get-value project)
  ```

  Confirm with `Y`. The project is scheduled for deletion and can be restored for a limited time. Check the current documentation for the details.
