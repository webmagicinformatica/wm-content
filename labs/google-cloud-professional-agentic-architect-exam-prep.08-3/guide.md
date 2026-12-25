# Lab: Troubleshoot a looping agent and slow tool calls

**Goal:** Give the support-desk agent two faulty tools on purpose. One returns a vague error that makes the agent call it again and again. The other is slow. You find both problems in the ADK events panel and in Cloud Trace, fix them with a clear tool error, a better instruction, a callback that caps tool calls per turn and a timeout, and then prove the fix in a new trace.

**Where and cost:** Cloud Shell and the console in your lab project. About 25 minutes. Cloud Shell is free. The reasoning loop makes extra Gemini calls, so this lab makes more model calls than most, but a safety limit keeps it to a few dozen small calls. Cloud Trace has a free monthly allotment of spans, and this lab uses a few hundred. Check the current pricing pages for Gemini on Agent Platform and Cloud Trace. Your budget alert from the first lab still applies.

**Before you start:**

- Watch the lesson "Troubleshooting agents: drift, slow tools, reasoning loops and failures" first.
- You need the support-desk agent in `~/agent-lab/support_desk` and the virtual environment `~/adk-venv` from the earlier ADK labs. If your names differ, use your own.
- In the Cloud Trace lab you enabled the Cloud Trace API. This lab runs the agent in Cloud Shell with your own user account, so you don't need the Cloud Run service from that lab.
- Cloud Shell must use your own credentials. If `gcloud auth application-default print-access-token` fails, run `gcloud auth application-default login`.

## Step 1: Add two faulty tools

1. Open Cloud Shell, go to the agents folder and activate the virtual environment. Install the Cloud Trace exporter, which `adk web` needs to send traces:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   gcloud services enable cloudtrace.googleapis.com
   pip install --quiet opentelemetry-exporter-gcp-trace
   ```

   pip ends quietly or reports that the package is already satisfied.

2. Create `support_desk/lookup_tools.py` with two tools that have problems built in. All emails are made up and use `example.com`:

   ```bash
   cat > support_desk/lookup_tools.py <<'EOF'
   """Ticket lookup tools for the troubleshooting lab (faulty version)."""
   import time

   CUSTOMERS = {"sam.rivera@example.com": ["T-1001", "T-1003"]}

   HISTORY = {
       "T-1001": ["Opened by customer", "Password reset email sent", "Customer still cannot log in"],
       "T-1002": ["Opened by customer", "Asked customer for the correct address"],
       "T-1003": ["Opened by customer", "Export fixed in release 4.2", "Closed"],
   }

   LOOKUP_RULES = """
   When the user gives an email address, call find_tickets_by_email to find their
   tickets. Always find the tickets before you answer. If a search fails, try
   again until it works. When the user asks what happened on a ticket, call
   get_ticket_history.
   """


   def find_tickets_by_email(email: str) -> dict:
       """Finds the support tickets that belong to a customer's email address.

       Args:
           email: The customer's email address, for example sam.rivera@example.com.
       """
       tickets = CUSTOMERS.get(email.strip().lower())
       if not tickets:
           return {"status": "error", "message": "Search failed. Try again."}  # FAULT 1
       return {"status": "success", "email": email, "ticket_ids": tickets}


   def _history_backend(ticket_id: str):
       time.sleep(8)  # FAULT 2: lab only, a slow backend
       return HISTORY.get(ticket_id.strip().upper())


   def get_ticket_history(ticket_id: str) -> dict:
       """Returns the events on a support ticket, oldest first.

       Args:
           ticket_id: The ticket id, for example "T-1001".
       """
       events = _history_backend(ticket_id)
       if events is None:
           return {"status": "error", "message": f"No ticket found with id {ticket_id}."}
       return {"status": "success", "ticket_id": ticket_id, "events": events}
   EOF
   ```

   Two faults are planted. The search returns a vague "try again" error, and the rules tell the agent to retry until it works. The history backend takes eight seconds.

3. Open `support_desk/agent.py` in the Cloud Shell Editor (**Open Editor**) and make three changes. Keep everything else as it is:

   ```python
   # 1. Near the other imports:
   from .lookup_tools import LOOKUP_RULES, find_tickets_by_email, get_ticket_history

   # 2. and 3. In your root_agent definition:
   #    instruction=<your existing instruction> + LOOKUP_RULES,
   #    tools=[<your existing tools>, find_tickets_by_email, get_ticket_history],
   ```

   Save the file.

## Step 2: Reproduce both problems

1. Start the web UI with two extra flags:

   ```bash
   adk web --port 8000 --trace_to_cloud --max_llm_calls 12
   ```

   - `--trace_to_cloud` sends a trace of every run to Cloud Trace in your project. Newer ADK versions may print a warning that suggests `--otel_to_cloud` instead. Either flag works for this lab.
   - `--max_llm_calls 12` is a safety net. It stops any single run after 12 model calls, so the loop you are about to cause cannot run up a bill. It is the same step limit as `RunConfig(max_llm_calls=...)` in the lesson.

   If `adk web --help` doesn't list one of these flags, upgrade ADK with `pip install --upgrade google-adk`.

2. Click **Web preview > Change port**, enter `8000` and click **Change and Preview**. Select `support_desk` in the agent drop-down.

3. Ask about an email address that has no tickets:

   ```
   Which tickets does alex.kim@example.com have?
   ```

   The reply takes a while. You may get an error that says the limit of `12` model calls was exceeded, or a vague apology after many attempts. Either way, the agent made no progress.

4. Click **New Session** and ask about a ticket's history:

   ```
   What has happened so far on ticket T-1001?
   ```

   The agent answers correctly, but only after a long pause.

## Step 3: Find the loop and the slow tool

1. Open the **Events** tab for the first session. Count the `find_tickets_by_email` calls. You see the same call repeated, each with the same `email` argument and the same `Search failed. Try again.` response. That is the pattern of a reasoning loop: the same tool, the same arguments, no progress.

2. Open the second session's events. There is one `get_ticket_history` call. If your ADK version has a **Trace** tab in the web UI, open it. The tool step takes about eight seconds, much longer than the model calls around it.

3. Now look at the same runs in Cloud Trace. In the console, search for **Trace Explorer** and open it. Traces can take a minute or two to appear. Set the time range to the last 30 minutes.

4. Open the trace for the first question. In the waterfall you see many `call_llm` spans, each followed by a span named like `execute_tool find_tickets_by_email`. The repeated tool spans are short. The problem is how many there are.

5. Open the trace for the second question. One span named like `execute_tool get_ticket_history` lasts about eight seconds and fills most of the request. That is a slow tool: one wide span among short model calls.

   Exact span names can differ between ADK versions. Use the span table's filter to search for the tool name if you can't spot it.

Write down the number of search calls and the duration of the history span. You compare them after the fix.

## Step 4: Fix the loop

Stop `adk web` with **Ctrl+C**. You fix the loop in three layers: a clear tool error (the real fix), better rules for the agent, and a hard cap on calls per turn (the safety net). In step 5 you also add a timeout to the slow tool, so this step replaces the whole file.

1. Replace `support_desk/lookup_tools.py` with the fixed version:

   ```bash
   cat > support_desk/lookup_tools.py <<'EOF'
   """Ticket lookup tools for the troubleshooting lab (fixed version)."""
   import time
   from collections import defaultdict
   from concurrent.futures import ThreadPoolExecutor
   from concurrent.futures import TimeoutError as ToolTimeout
   from typing import Any, Optional

   from google.adk.tools.base_tool import BaseTool
   from google.adk.tools.tool_context import ToolContext

   CUSTOMERS = {"sam.rivera@example.com": ["T-1001", "T-1003"]}

   HISTORY = {
       "T-1001": ["Opened by customer", "Password reset email sent", "Customer still cannot log in"],
       "T-1002": ["Opened by customer", "Asked customer for the correct address"],
       "T-1003": ["Opened by customer", "Export fixed in release 4.2", "Closed"],
   }

   LOOKUP_RULES = """
   When the user gives an email address, call find_tickets_by_email once to find
   their tickets. If it returns an error, tell the user what the message says and
   do not call it again with the same address. When the user asks what happened
   on a ticket, call get_ticket_history.
   """

   HISTORY_TIMEOUT_SECONDS = 3
   MAX_CALLS_PER_TOOL = 3

   _pool = ThreadPoolExecutor(max_workers=4)
   _calls: dict = defaultdict(int)


   def find_tickets_by_email(email: str) -> dict:
       """Finds the support tickets that belong to a customer's email address.

       Args:
           email: The customer's email address, for example sam.rivera@example.com.
       """
       address = email.strip().lower()
       tickets = CUSTOMERS.get(address)
       if not tickets:
           return {
               "status": "error",
               "message": f"No tickets found for {address}. Ask the user to check "
                          "the address. Do not retry with the same address.",
           }
       return {"status": "success", "email": address, "ticket_ids": tickets}


   def _history_backend(ticket_id: str):
       time.sleep(8)  # lab only: the history backend is still slow
       return HISTORY.get(ticket_id.strip().upper())


   def get_ticket_history(ticket_id: str) -> dict:
       """Returns the events on a support ticket, oldest first.

       Args:
           ticket_id: The ticket id, for example "T-1001".
       """
       future = _pool.submit(_history_backend, ticket_id)
       try:
           events = future.result(timeout=HISTORY_TIMEOUT_SECONDS)
       except ToolTimeout:
           return {
               "status": "error",
               "message": "The ticket history service did not answer in time. Tell "
                          "the user the history is unavailable right now and to try "
                          "again later. Do not retry.",
           }
       if events is None:
           return {"status": "error", "message": f"No ticket found with id {ticket_id}."}
       return {"status": "success", "ticket_id": ticket_id, "events": events}


   def cap_tool_calls(
       tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
   ) -> Optional[dict]:
       """Runs before every tool call. Blocks a tool after MAX_CALLS_PER_TOOL calls in one turn."""
       key = (tool_context.invocation_id, tool.name)
       _calls[key] += 1
       if _calls[key] > MAX_CALLS_PER_TOOL:
           print(f"[cap] blocked call {_calls[key]} to {tool.name} in this turn")
           return {
               "status": "error",
               "message": f"{tool.name} was already called {MAX_CALLS_PER_TOOL} times "
                          "in this turn. Do not call it again. Answer with what you have.",
           }
       return None
   EOF
   ```

   What changed for the loop:

   - **Clear tool error.** The search now says what went wrong and what to do next: ask the user to check the address, and don't retry. This gives the model something to act on.
   - **Better rules.** "Try again until it works" is gone. The rules say to call the search once and report its error.
   - **Cap per turn.** `cap_tool_calls` is a before-tool callback. ADK runs it before every tool call. It counts calls per tool within one turn (one invocation). From the fourth call on, it returns a dictionary, so ADK skips the tool and gives the model that dictionary as the result. Returning `None` lets the tool run as normal.

2. In `support_desk/agent.py`, change the import line and add the callback to `root_agent`. Keep your other arguments:

   ```python
   from .lookup_tools import LOOKUP_RULES, cap_tool_calls, find_tickets_by_email, get_ticket_history

   root_agent = Agent(
       # ... your existing name, model, instruction, tools and other callbacks ...
       before_tool_callback=cap_tool_calls,
   )
   ```

   Save the file. ADK passes callback arguments by name, so keep the parameter names `tool`, `args` and `tool_context` exactly as shown.

## Step 5: Add a timeout to the slow tool

The fixed file you just wrote already contains the timeout. Look at `get_ticket_history`:

- The slow backend now runs in a worker thread.
- `future.result(timeout=HISTORY_TIMEOUT_SECONDS)` waits at most three seconds.
- If the backend is slower than that, the tool returns a clear error at once. It tells the model to report that the history is unavailable and not to retry.

A timeout does not make the backend faster. It stops one slow dependency from holding the whole reply. The lasting fixes for a slow tool are the ones from the lesson: speed up or cache the backend, and run independent calls in parallel.

## Step 6: Confirm the fix

1. Start the web UI again with the same flags, and reopen the preview:

   ```bash
   adk web --port 8000 --trace_to_cloud --max_llm_calls 12
   ```

2. In a new session, ask `Which tickets does alex.kim@example.com have?` The agent replies quickly that it found no tickets for that address and asks you to check it. The **Events** tab shows one `find_tickets_by_email` call.

3. In a new session, ask `Which tickets does sam.rivera@example.com have?` The agent lists `T-1001` and `T-1003`, so the tool still works when it should.

4. In a new session, ask `What has happened so far on ticket T-1001?` After about three seconds, the agent says the history is unavailable right now. It does not call the tool again.

5. Test the safety net. Open `support_desk/lookup_tools.py`, temporarily change the search's error message back to `"Search failed. Try again."` and save. By default `adk web` does not reload your code when a file changes, so stop it with **Ctrl+C** and start it again with the same command. In a new session, ask the `alex.kim@example.com` question again. In the Cloud Shell terminal you see `[cap] blocked call 4 to find_tickets_by_email in this turn`, and the events show at most three real searches. Then restore the clear message, save, and restart `adk web` the same way.

   If the agent does not repeat the search at all this time, the model stopped on its own. Ask the question once more in a new session; the cap only shows when the model keeps retrying.

6. In **Trace Explorer**, open the new traces and compare them with your notes:
   - The unknown-email trace has one `execute_tool find_tickets_by_email` span instead of many.
   - The history trace has an `execute_tool get_ticket_history` span of about three seconds instead of eight.

7. Optional: turn the failure into a test, as the lesson's troubleshooting order ends. In the first fixed session, open the **Eval** tab and add the session to `support_desk_evalset`. The next `adk eval` run, or the Cloud Build gate from the earlier lab, then checks that the agent makes exactly one search call for an unknown address.

When this agent runs on Cloud Run, the `[cap]` lines go to Cloud Logging. In **Logs Explorer**, search for `"[cap] blocked"` to see how often the cap fires. A cap that fires often points to a tool or an instruction that needs fixing.

## Check your work

- The first faulty run showed `find_tickets_by_email` repeated with the same arguments, in the events and in Trace Explorer.
- The faulty history run showed one tool span of about eight seconds.
- After the fix, the unknown-email question made one search call, and the history question returned within about three seconds.
- With the vague error put back, the terminal showed a `[cap] blocked call` line, and no turn made more than three searches.

## Clean up

- Stop `adk web` with **Ctrl+C**.
- Keep `lookup_tools.py`, the changes to `agent.py` and the `cap_tool_calls` callback. In the approval lab you add a second before-tool callback. When you do, pass both as a list: `before_tool_callback=[cap_tool_calls, refund_approval_gate]`. ADK runs them in order and stops at the first one that returns a result.
- Nothing else was created. Traces in Cloud Trace expire on their own.

## Troubleshooting

- **No traces in Trace Explorer.** Wait two minutes and widen the time range. Check that the Cloud Trace API is enabled, that you started `adk web` with `--trace_to_cloud`, and that `GOOGLE_CLOUD_PROJECT` in `support_desk/.env` is your lab project. If the terminal shows `No module named 'opentelemetry.exporter'`, run the `pip install` in step 1.
- **The agent doesn't loop in step 2.** Models differ between versions, and some stop retrying on their own. Ask the question again in a new session. Even two identical calls with the same arguments and no progress show the loop pattern.
- **`TypeError` about an unexpected keyword argument in the callback.** ADK passes arguments by name. The callback must use the names `tool`, `args` and `tool_context`.
- **The history question still takes eight seconds after the fix.** `adk web` may still have the old code loaded. Stop it with **Ctrl+C**, start it again and use a new session.
- **The agent never calls the new tools.** Check that both tools are in the `tools` list and that the instruction ends with `+ LOOKUP_RULES`.
