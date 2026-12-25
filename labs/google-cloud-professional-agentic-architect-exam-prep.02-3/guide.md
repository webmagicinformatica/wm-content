# Lab: Build a state-based flow in CX Agent Studio: pages, routes and event handlers

**Goal:** Build a tiny support flow as a state machine. A customer says they want to check a ticket. The agent moves to a page that collects the ticket number, and then to a page that gives the status. You will add no-match and no-input handlers, turn on a generative fallback for off-topic questions, and test every path in the simulator.

**Where and cost:** Your lab project, in the Conversational Agents console, with Cloud Shell for one command. Allow about 25 minutes.

- In CX Agent Studio, deterministic pages and routes live in **flow-based agents**. You build them in the Conversational Agents console (called the Dialogflow CX console in older material). A CX Agent Studio app can then import the flow as a flow-based agent. This lab builds the flow, which is the part the exam asks about.
- Chat requests to a flow cost a fraction of a cent each. A turn that uses generative fallback is billed at the higher Playbooks rate. New users get free trial credit for Conversational Agents that starts on first use. This lab sends about 20 to 30 test messages, so it costs very little, and the trial credit should cover it. Check the current Conversational Agents (Dialogflow CX) pricing page for rates and trial terms.
- The clean-up step deletes the agent.

**Before you start**

- You have your `agent-lab-<your initials>` project with its budget alert from the first lab.
- You have read the lesson "State-based conversations in CX Agent Studio: pages, routes and event handlers".
- Console labels in this product change often. If a button below has a slightly different name, look for the closest match. The current Conversational Agents (Dialogflow CX) documentation has the exact names.

## Step 1: Enable the API and create a flow-based agent

1. Open Cloud Shell and enable the Dialogflow API. Conversational Agents and flow-based agents use this API.

   ```bash
   gcloud config get-value project
   gcloud services enable dialogflow.googleapis.com
   ```

   The first command prints your lab project ID. The second ends with a line saying the operation finished successfully.

2. Open the Conversational Agents console at `conversational-agents.cloud.google.com`. Select your lab project.
3. Click **Create agent**, then **Build your own**.
4. Fill in the form:
   - **Agent name:** `ticket-desk`
   - **Location:** `global`. This is the same location you use for Gemini model calls. Generative features are offered there.
   - **Time zone** and **Default language:** your own time zone, and `English`.
   - **Conversation start:** choose **Flow**. The other choice, **Playbook**, starts with a generative agent instead.
5. Click **Create**. The agent opens on the **Build** tab with the **Default Start Flow** and its **Start Page**.

   **Fallback:** if your console opens the older Dialogflow CX console instead (`dialogflow.cloud.google.com/cx/projects`), click **Create agent > Build your own** there. The rest of the steps are the same.

## Step 2: Add an intent and the two pages

1. Create the intent. Open the **Manage** tab, then **Intents**, and click **Create**.
   - **Display name:** `check.ticket`
   - **Description:** `The customer wants to know the status of a support ticket.`
   - **Training phrases:** add these five, pressing Enter after each:
     - `check my ticket`
     - `what is the status of my ticket`
     - `any update on my support request`
     - `I want to track my ticket`
     - `ticket status`

   Click **Save**. An intent is what the customer means. The training phrases teach the agent to recognise it.

2. Give the flow a description. Go back to the **Build** tab. Hover over **Default Start Flow**, open its menu (⋮) and choose **Flow settings**. Set **Description** to `Help customers check the status of a support ticket.` Click **Save**. The generative fallback in Step 4 reads this text.

3. Add the first page. In the **Pages** section, click **+** (add), type `Collect ticket` and press Enter.
4. Click the `Collect ticket` page. Next to **Parameters**, click **+** and fill in:
   - **Display name:** `ticket_number`
   - **Entity type:** `@sys.number-integer`
   - **Required:** ticked
   - **Initial prompt fulfillment > Agent responses:** `What is your ticket number? It is the number in your confirmation email, for example 1001.`

   Click **Save** and close the panel. The page now keeps asking until `ticket_number` is filled.

5. Add the second page, named `Ticket status`. Click it, find **Entry fulfillment**, click **Edit fulfillment** and add this agent response:

   ```text
   Thanks. Ticket $session.params.ticket_number is open, and an engineer will reply within one working day.
   ```

   Click **Save**. `$session.params.ticket_number` inserts the value the customer gave. A real agent would look the status up with a webhook. A fixed reply keeps this lab small.

You now have three pages: **Start Page**, **Collect ticket** and **Ticket status**. Nothing joins them yet.

## Step 3: Add the transition routes

1. **Start Page → Collect ticket (intent route).** Click **Start Page**. Next to **Routes**, click **+**.
   - **Intent:** `check.ticket`
   - **Fulfillment > Agent responses:** `Sure, I can check that for you.`
   - **Transition > Page:** `Collect ticket`

   Click **Save**.

2. **Collect ticket → Ticket status (condition route).** Click **Collect ticket**. Next to **Routes**, click **+**.
   - **Condition:** choose **Customize expression** and enter `$page.params.status = "FINAL"`
   - **Transition > Page:** `Ticket status`

   Click **Save**. This condition is true once every required parameter on the page is filled.

3. **Ticket status → End Session (condition route).** Click **Ticket status**. Add a route with **Condition** `true` and **Transition > Page** set to `End Session`. Click **Save**. A `true` condition fires straight after the entry message, so the conversation ends cleanly.

Look at the graph on the **Build** tab. You should see arrows from **Start Page** to **Collect ticket**, from **Collect ticket** to **Ticket status**, and from **Ticket status** to **End Session**. These arrows are your transition routes.

## Step 4: Add event handlers and a generative fallback

While the agent is filling a parameter, it checks that parameter's own handlers (called reprompt handlers) for no-match and no-input events. So the handlers go on `ticket_number`.

1. Click **Collect ticket**, then click the `ticket_number` parameter. Scroll to **Reprompt event handlers** and click **Add event handler**.
   - **Event:** `No-match default` (`sys.no-match-default`)
   - **Agent responses:** `Sorry, that doesn't look like a ticket number. Please type just the number, for example 1001.`

   Click **Save**.

2. Add a second reprompt handler:
   - **Event:** `No-input default` (`sys.no-input-default`)
   - **Agent responses:** `Are you still there? Type your ticket number when you are ready, or say "talk to a person".`

   Click **Save**. No-input mostly happens on voice calls, when the customer says nothing.

3. Turn on generative fallback for off-topic input on the Start Page. Click **Start Page**. Under **Event handlers**, click `sys.no-match-default`. Under **Agent responses**, tick **Enable generative fallback**. Keep the static response that is already there; it is used if the generative reply is blocked. Click **Save**.

4. Write the prompt template. This works like a system instruction for the fallback. Open **Agent settings** (top right), then the **Generative AI** tab, then the **Generative Fallback** sub-tab. In **Template**, choose **+ new template**.
   - **Template name:** `ticket-desk-fallback`
   - **Text prompt:**

   ```text
   You are the support assistant for Example Ltd's ticket desk.
   Topic of this conversation: $flow-description
   What the customer can ask for here: $route-descriptions

   Rules:
   - Reply in one or two short, polite sentences.
   - You can only check the status of support tickets. If the customer asks about anything else,
     say so kindly and invite them to say "check my ticket".
   - Never invent ticket numbers, statuses or policies.

   Conversation so far:
   $conversation
   Customer's last message: $last-user-utterance
   Your reply:
   ```

   Select the new template so it is the active one, then click **Save**. The `$...` placeholders are filled in by the agent at run time.

## Step 5: Test every path in the simulator

Click **Test Agent** (top right). Choose the draft environment and the **Default Start Flow** if asked. To the left of the chat, the simulator shows the current page, the parameters and the route that fired on each turn. Click the reset icon between tests.

1. **Happy path.** Send these, one per turn:
   - `hi`
   - `I want to check my ticket`
   - `1001`

   Expected: the agent replies `Sure, I can check that for you.` and asks for the ticket number. The current page changes to **Collect ticket**. After `1001`, it replies `Thanks. Ticket 1001 is open, ...` The page changes to **Ticket status** and then to **End Session**. The parameter panel shows `ticket_number: 1001`.

2. **Unclear answer (no-match).** Reset. Send `check my ticket`, then `my cat is called Max`. Expected: `Sorry, that doesn't look like a ticket number. ...` The page stays on **Collect ticket**. Then send `1002` and the flow carries on to **Ticket status**.

3. **Silent turn (no-input).** Reset. Send `ticket status`. Then, in the input-type selector next to the message box, choose **Event**, enter `sys.no-input-default` and send it. Expected: `Are you still there? ...` If your simulator has no **Event** option, skip this test; the handler is still in place for voice channels.

4. **Off-topic question (generative fallback).** Reset. Send `Can you recommend a good pizza place?` Expected: a short, polite reply, written by the model, that says it can only help with tickets and suggests saying "check my ticket". It is not your fixed no-match text word for word.

## Check your work

- The happy path visits **Start Page → Collect ticket → Ticket status → End Session**, and the status message includes the number you typed.
- An unclear answer gets your no-match reply and the page stays on **Collect ticket**.
- The no-input event gets your no-input reply (if your simulator can send events).
- The off-topic question gets a generated reply that follows your template rules and invents no ticket details.

**Optional: where this fits in CX Agent Studio.** In a CX Agent Studio app, you can add this flow to an agent with **Import flow-based agent**, choose this project and `ticket-desk`, and give a description that tells the parent agent when to hand over. This needs a CX Agent Studio app, and the app must be in a matching region. See "Flow-based agents" in the CX Agent Studio documentation. You don't need it to finish this lab.

## Clean up

Delete the agent, so no test or stray request can bill.

1. In the Conversational Agents console, open the agent list (click the agent name at the top, then **View all agents**, or go back to the start page of the console).
2. Open the menu (⋮) for `ticket-desk`, choose **Delete**, and confirm.

**Fallback (Cloud Shell):** list your agents, copy the ID at the end of the `name` field for `ticket-desk`, and delete it.

```bash
PROJECT_ID=$(gcloud config get-value project)
curl -s -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  "https://dialogflow.googleapis.com/v3/projects/${PROJECT_ID}/locations/global/agents" \
  | jq -r '.agents[] | "\(.displayName)  \(.name)"'

AGENT_ID="PASTE_THE_ID_AFTER_agents/"
curl -s -X DELETE -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  "https://dialogflow.googleapis.com/v3/projects/${PROJECT_ID}/locations/global/agents/${AGENT_ID}"
```

The delete returns `{}`. Run the list command again and `ticket-desk` is gone. You can leave the Dialogflow API enabled; an enabled API costs nothing.

## Troubleshooting

- **The flow never leaves Collect ticket.** Check that `ticket_number` is marked **Required** and that the route condition is exactly `$page.params.status = "FINAL"`, with straight double quotes.
- **`1001` is treated as no-match.** Check that the parameter's entity type is `@sys.number-integer`. If you typed a ticket like `T-1001`, the integer entity does not match it; type the number only.
- **The off-topic question gets your fixed no-match text, not a generated reply.** Check that **Enable generative fallback** is ticked on the Start Page's `sys.no-match-default` handler, that your new template is selected and saved in **Agent settings**, and that the agent location is `global`. A generated reply can also be blocked by safety filters, in which case the static text is used.
- **`I want to check my ticket` gets the no-match reply.** Open the `check.ticket` intent and add a training phrase closer to what you typed, then click **Save** and wait a few seconds for training to finish before testing again.
- **`PERMISSION_DENIED` or "API not enabled" when you create the agent.** Run `gcloud services enable dialogflow.googleapis.com` again, and check that the project picker shows your lab project.
