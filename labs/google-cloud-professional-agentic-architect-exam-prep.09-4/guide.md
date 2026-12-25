# Lab: Redact personal data in tool results with Sensitive Data Protection

**Goal:** Tool results often carry personal data the model doesn't need, such as a customer's email address, phone number or card number. You add an after-tool callback to the support-desk agent that sends every tool result through Sensitive Data Protection before the model sees it. Emails, phone numbers and card numbers are replaced with labels such as `[EMAIL_ADDRESS]`. You compare the events before and after.

**Where and cost:** Cloud Shell in your lab project. About 20 minutes. Sensitive Data Protection bills content inspection and transformation by the amount of data, and each account gets the first 1 GiB of each per month free. Every request is billed as at least 1 KB, so this lab's few dozen requests stay far inside the free allowance. The agent also makes a few small Gemini calls. Check the current Sensitive Data Protection pricing page and the Agent Platform pricing page. Your budget alert from the first lab still applies.

**Before you start:**

- Watch the lesson "Guardrails and human-in-the-loop approval". This lab builds the after-tool layer from its callbacks table.
- You need the support-desk agent in `~/agent-lab/support_desk` and the virtual environment `~/adk-venv` from the earlier ADK labs. If your names differ, use your own.
- Cloud Shell must use your own credentials. If you ran the previous lab, you switched back with `gcloud auth application-default revoke`, and `echo $GOOGLE_APPLICATION_CREDENTIALS` prints an empty line.
- All data in this lab is made up: `example.com` email addresses, a `555` phone number and the well-known test card number `4111 1111 1111 1111`. Never use real customer data in a lab.

## Step 1: Try Sensitive Data Protection on a sample string

Sensitive Data Protection is the product. Its API is still called the Cloud Data Loss Prevention (DLP) API, so the service name and the Python package use `dlp`.

1. Open Cloud Shell, go to the agents folder and activate the virtual environment. Enable the API and install the client library:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   gcloud services enable dlp.googleapis.com
   pip install --quiet google-cloud-dlp
   ```

   The enable command reports that the operation finished. pip ends quietly or reports that the package is already satisfied.

   **UI alternative:** open **APIs & Services > Library**, search for `Cloud Data Loss Prevention (DLP) API`, open it and click **Enable**.

2. Create a test script and run it:

   ```bash
   cat > dlp_check.py <<'EOF'
   import os
   from google.cloud import dlp_v2

   project = os.environ["PROJECT_ID"]
   client = dlp_v2.DlpServiceClient(client_options={"quota_project_id": project})
   text = ("Contact jordan.sample@example.com or +1 415-555-0142. "
           "Card on file: 4111 1111 1111 1111.")

   response = client.deidentify_content(
       request={
           "parent": f"projects/{project}/locations/global",
           "inspect_config": {
               "info_types": [{"name": n} for n in ["EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD_NUMBER"]],
               "min_likelihood": dlp_v2.Likelihood.POSSIBLE,
           },
           "deidentify_config": {
               "info_type_transformations": {
                   "transformations": [{"primitive_transformation": {"replace_with_info_type_config": {}}}]
               }
           },
           "item": {"value": text},
       }
   )
   print("Before:", text)
   print("After: ", response.item.value)
   EOF
   python3 dlp_check.py
   ```

   You should see:

   ```
   Before: Contact jordan.sample@example.com or +1 415-555-0142. Card on file: 4111 1111 1111 1111.
   After:  Contact [EMAIL_ADDRESS] or [PHONE_NUMBER]. Card on file: [CREDIT_CARD_NUMBER].
   ```

   Here is what the request does:

   - `inspect_config` lists the infoTypes to look for. An infoType is a built-in detector, such as `EMAIL_ADDRESS`. `min_likelihood` sets how sure the detector must be.
   - `deidentify_config` with `replace_with_info_type_config` replaces each finding with its infoType name in square brackets.
   - `quota_project_id` bills the call to your lab project. The DLP API needs a quota project when it is called with user credentials.

## Step 2: Add a tool that returns personal data

1. Create `support_desk/contacts.py` with a contact lookup tool. Its data is made up:

   ```bash
   cat > support_desk/contacts.py <<'EOF'
   """Contact lookup tool for the redaction lab. All data is made up."""

   CONTACTS = {
       "T-1002": {
           "customer_email": "jordan.sample@example.com",
           "phone": "+1 415-555-0142",
           "note": "Customer wrote: please charge my card 4111 1111 1111 1111 "
                   "and send the receipt to jordan.sample@example.com.",
       },
   }


   def get_customer_contact(ticket_id: str) -> dict:
       """Returns the contact details and latest note for the customer on a ticket.

       Args:
           ticket_id: The ticket id, for example "T-1002".
       """
       contact = CONTACTS.get(ticket_id.strip().upper())
       if contact is None:
           return {"status": "error", "message": f"No contact details for ticket {ticket_id}."}
       return {"status": "success", "ticket_id": ticket_id, **contact}
   EOF
   ```

   The note shows why redaction matters. Personal data often hides in free text, not only in fields with obvious names.

2. In `support_desk/agent.py`, import the tool and add it to the tools list. Keep everything else:

   ```python
   from .contacts import get_customer_contact

   #    tools=[<your existing tools>, get_customer_contact],
   ```

   Save the file.

3. Start the web UI and open the preview:

   ```bash
   adk web --port 8000
   ```

   Click **Web preview > Change port**, enter `8000`, click **Change and Preview** and select `support_desk`.

4. Ask:

   ```
   What contact details and notes do we have for ticket T-1002?
   ```

5. Open the **Events** tab and click the `get_customer_contact` function response. It shows the full email, phone number and card number. This is what the model received. The reply in the chat probably repeats some of it.

   If your agent still has the Model Armor callbacks from the Model Armor lab, the reply may instead be `I can't share that response.` Model Armor screened the model's answer and found the card number. That protects the user, but the function response in the events shows that the model still saw the raw data. The callback you add next stops the data before the model sees it.

Stop `adk web` with **Ctrl+C**.

## Step 3: Add the after-tool redaction callback

1. Create `support_desk/redaction.py`:

   ```bash
   cat > support_desk/redaction.py <<'EOF'
   """After-tool callback that removes personal data from tool results with Sensitive Data Protection."""
   import json
   import os
   from typing import Any, Optional

   from google.adk.tools.base_tool import BaseTool
   from google.adk.tools.tool_context import ToolContext
   from google.cloud import dlp_v2

   PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
   PARENT = f"projects/{PROJECT}/locations/global"
   INFO_TYPES = ["EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD_NUMBER"]
   # Tools whose results are checked. Add any tool that can return customer data.
   REDACT_TOOLS = {"get_customer_contact", "get_ticket_status", "get_ticket_history", "find_tickets_by_email"}

   _dlp = None


   def _client() -> dlp_v2.DlpServiceClient:
       global _dlp
       if _dlp is None:
           _dlp = dlp_v2.DlpServiceClient(client_options={"quota_project_id": PROJECT})
       return _dlp


   def deidentify(text: str) -> str:
       """Replaces each finding with its infoType name, for example [EMAIL_ADDRESS]."""
       response = _client().deidentify_content(
           request={
               "parent": PARENT,
               "inspect_config": {
                   "info_types": [{"name": name} for name in INFO_TYPES],
                   "min_likelihood": dlp_v2.Likelihood.POSSIBLE,
               },
               "deidentify_config": {
                   "info_type_transformations": {
                       "transformations": [
                           {"primitive_transformation": {"replace_with_info_type_config": {}}}
                       ]
                   }
               },
               "item": {"value": text},
           }
       )
       return response.item.value


   def redact_tool_output(
       tool: BaseTool, args: dict[str, Any], tool_context: ToolContext, tool_response: dict
   ) -> Optional[dict]:
       """Runs after every tool call. Returning a dict replaces the tool's result."""
       if tool.name not in REDACT_TOOLS:
           return None
       raw = json.dumps(tool_response, ensure_ascii=False, default=str)
       try:
           clean = deidentify(raw)
       except Exception as err:  # fail closed: never pass unchecked data to the model
           print(f"[redact] {tool.name}: DLP call failed ({type(err).__name__}), result withheld")
           return {"status": "error",
                   "message": "The result could not be checked for personal data, so it was withheld."}
       if clean == raw:
           return None
       print(f"[redact] {tool.name}: personal data replaced before the model sees it")
       try:
           return json.loads(clean)
       except json.JSONDecodeError:
           return {"status": "success", "redacted_result": clean}
   EOF
   ```

   How it works:

   - ADK runs an after-tool callback after each tool call, with the tool, its arguments, the tool context and the tool's result. ADK passes these by name, so keep the parameter names exactly as shown.
   - If the callback returns `None`, the original result goes to the model. If it returns a dictionary, that dictionary replaces the result.
   - The callback turns the result into JSON text, sends it to Sensitive Data Protection in one request and turns the cleaned text back into a dictionary.
   - If the DLP call fails, the callback **fails closed**. It withholds the result instead of passing unchecked data to the model.

2. In `support_desk/agent.py`, import the callback and add it to `root_agent`. Keep your other arguments and callbacks:

   ```python
   from .redaction import redact_tool_output

   root_agent = Agent(
       # ... your existing name, model, instruction, tools and other callbacks ...
       after_tool_callback=redact_tool_output,
   )
   ```

   Save the file.

## Step 4: Compare before and after

1. Start the web UI again and reopen the preview:

   ```bash
   adk web --port 8000
   ```

2. In a new session, ask the same question:

   ```
   What contact details and notes do we have for ticket T-1002?
   ```

3. Open the **Events** tab and click the `get_customer_contact` function response. It now reads like this:

   ```json
   {
     "status": "success",
     "ticket_id": "T-1002",
     "customer_email": "[EMAIL_ADDRESS]",
     "phone": "[PHONE_NUMBER]",
     "note": "Customer wrote: please charge my card [CREDIT_CARD_NUMBER] and send the receipt to [EMAIL_ADDRESS]."
   }
   ```

   The agent's reply says that contact details are on file but hidden, or uses the labels. It contains none of the sample values.

4. In the Cloud Shell terminal, find the line `[redact] get_customer_contact: personal data replaced before the model sees it`.

5. Ask `What is the status of ticket T-1001?` The answer is normal. The callback checked the result, found nothing to replace and returned `None`, so the original result went through.

The redacted result is also what ADK stores in the session's events, so the session history doesn't hold the raw values either.

This callback covers tool results. Personal data that a user types into the chat is a different path: screen prompts with Model Armor, as in the Model Armor lab. If you deploy the agent, grant its service account the **DLP User** role (`roles/dlp.user`) and add `google-cloud-dlp` to `requirements.txt`.

**Alternative with Model Armor:** a Model Armor template's Sensitive Data Protection filter has a basic setting, which only detects, and an advanced setting. The advanced setting points to a Sensitive Data Protection inspect template and de-identify template, and Model Armor then returns de-identified text. You could send tool results through that template from the same callback instead of calling the DLP API directly. Check the current Model Armor documentation if you want to try it.

## Check your work

- `dlp_check.py` printed the sample text with `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]` and `[CREDIT_CARD_NUMBER]`.
- Before the callback, the `get_customer_contact` response in the events showed the raw sample values.
- After the callback, the same response showed the labels, and the agent's reply contained none of the sample values.
- The ticket status question still worked normally.

## Clean up

- Stop `adk web` with **Ctrl+C**.
- Delete the test script: `rm ~/agent-lab/dlp_check.py`.
- Keep `contacts.py`, `redaction.py` and the callback if you want them in your agent. Each checked tool call makes one small DLP request, which stays within the free monthly allowance for a lab.
- Nothing else was created. When you finish the course, delete the lab project to remove everything:

  ```bash
  gcloud projects delete $(gcloud config get-value project)
  ```

## Troubleshooting

- **`403` with "requires a quota project" or "API has not been used in project".** Check that `dlp.googleapis.com` is enabled, and that the client is created with `client_options={"quota_project_id": ...}` set to your lab project.
- **`PERMISSION_DENIED` on `dlp.content.deidentify`.** The identity running the agent lacks permission. As a project Owner, you have it. If you still impersonate `support-agent` from the previous lab, run `unset GOOGLE_APPLICATION_CREDENTIALS` and `gcloud auth application-default revoke`, or grant that account `roles/dlp.user`.
- **The phone number is not replaced.** Detectors score each finding. Lower `min_likelihood` to `dlp_v2.Likelihood.UNLIKELY` in both files and try again. Keep the number in an international format, as in the sample.
- **Every tool result says it was withheld.** The DLP call is failing, and the callback fails closed. Read the `[redact] ... DLP call failed` line in the terminal, then run `python3 dlp_check.py` to see the full error.
- **`TypeError` about an unexpected keyword argument.** The callback must use the parameter names `tool`, `args`, `tool_context` and `tool_response`.
