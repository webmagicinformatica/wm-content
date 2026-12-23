# Lab: Build a triage pipeline with sequential and parallel agents

**Goal:** Build a `triage` agent with the Agent Development Kit (ADK). Two classifier agents run in parallel. One rates a ticket's urgency and the other picks its product area. A third agent then drafts a reply from both results. You will see the order of the steps in the ADK web UI.

**Where and cost:** Cloud Shell in your lab project, about 15 minutes. Each ticket makes three small Gemini calls, so nine calls in total. Free trial credit normally covers this. Gemini calls are billed per token, so check the current Agent Platform pricing page if you are not on a trial.

**Before you start:**
- You have the lab project, the Python virtual environment and the support-desk agent folder from the earlier ADK labs.
- `adk web` worked for you in those labs.

## Prepare the triage folder

1. Open Cloud Shell in your lab project (the **Activate Cloud Shell** button at the top right of the console).
2. Change to the folder you ran `adk web` from in the earlier labs. This is the parent folder of your support-desk agent folder. Then activate your virtual environment, for example:

   ```bash
   source ~/adk-venv/bin/activate
   ```

3. Create the new agent folder and copy the connection settings from your support-desk agent. Replace `support_desk` with your own folder name:

   ```bash
   mkdir triage
   cp support_desk/.env triage/.env
   ```

   No output means it worked. The `.env` file tells ADK to use Gemini on Agent Platform with your project, at the `global` location.

4. Open `support_desk/agent.py` and find the model id your agent uses (the `MODEL` value, for example `gemini-3.8-flash`). Add that same model id to the triage settings. Put the id in place of `<model-id>`:

   ```bash
   echo 'TRIAGE_MODEL=<model-id>' >> triage/.env
   ```

   For example, if your agent file has `MODEL = "gemini-3.8-flash"`, the line in `.env` should read `TRIAGE_MODEL=gemini-3.8-flash`. Using the model from your earlier lab means you reuse one that you already know works in your project.

If you did not use a `.env` file earlier, create one in `triage/` with these lines. Use your own project id and the model id. Keep `global` as the location, because current Gemini Flash models are offered there:

```bash
cat > triage/.env <<'EOF'
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=agent-lab-xx
GOOGLE_CLOUD_LOCATION=global
TRIAGE_MODEL=<model-id>
EOF
```

## Build the parallel classifiers and the sequential pipeline

5. Create the package file so ADK can load the agent:

   ```bash
   echo 'from . import agent' > triage/__init__.py
   ```

6. Create `triage/agent.py`. You can use **Open Editor** in Cloud Shell and choose **File > New File**, or paste this whole block into the terminal:

   ```bash
   cat > triage/agent.py <<'EOF'
   import os

   from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent

   MODEL = os.environ["TRIAGE_MODEL"]

   urgency_classifier = LlmAgent(
       name="urgency_classifier",
       model=MODEL,
       description="Rates how urgent a support ticket is.",
       instruction=(
           "You classify support tickets. Read the customer's ticket and reply "
           "with exactly one word: high, medium or low. High means many users "
           "are blocked or money is at risk. Low means a question with no deadline."
       ),
       output_key="urgency",
   )

   area_classifier = LlmAgent(
       name="area_classifier",
       model=MODEL,
       description="Picks the product area of a support ticket.",
       instruction=(
           "You classify support tickets. Read the customer's ticket and reply "
           "with exactly one word: billing, login, shipping or other."
       ),
       output_key="product_area",
   )

   classify_ticket = ParallelAgent(
       name="classify_ticket",
       description="Runs both classifiers at the same time.",
       sub_agents=[urgency_classifier, area_classifier],
   )

   reply_drafter = LlmAgent(
       name="reply_drafter",
       model=MODEL,
       description="Drafts a reply to the customer.",
       instruction=(
           "You draft replies for a support desk. The ticket's urgency is "
           "{urgency} and its product area is {product_area}. Start with one line: "
           "Urgency: <urgency> | Area: <product area>. Then write a short, polite "
           "reply to the customer's ticket. Do not promise refunds or dates."
       ),
   )

   root_agent = SequentialAgent(
       name="triage_pipeline",
       description="Classifies a ticket, then drafts a reply.",
       sub_agents=[classify_ticket, reply_drafter],
   )
   EOF
   ```

   Here is how the pieces fit together:
   - Each classifier saves its final answer in session state under its `output_key` (`urgency` or `product_area`).
   - The `ParallelAgent` runs the two classifiers at the same time, because neither one needs the other's result.
   - The `SequentialAgent` makes the drafter wait until both classifiers have finished.
   - The `{urgency}` and `{product_area}` placeholders in the drafter's instruction are filled in from state.

## Run three tickets in adk web

7. Start the web UI the same way you did in the earlier labs, from the parent folder:

   ```bash
   adk web --port 8000
   ```

   The terminal shows that the server is running on port 8000.

8. In Cloud Shell, click **Web preview > Change port** (port `8000`, then **Change and Preview**).
9. In the agent drop-down at the top left, select **triage**.
10. Send each of these tickets. Start a new session before each one, so that earlier tickets do not affect the result:
    - `I was charged twice for my last invoice and need the second charge reversed.`
    - `Since this morning nobody on our team can sign in. Every attempt says invalid session.`
    - `How do I change the delivery address for an order that has not shipped yet?`

    The chat shows the two one-word classifications, then the drafted reply. The reply starts with a line such as `Urgency: high | Area: login`.

11. Open the **Events** tab in the left panel.
    - You should see one event from `urgency_classifier` and one from `area_classifier`, then one from `reply_drafter`.
    - The two classifier events can appear in either order, because they run in parallel. Both always come before the drafter.

12. Open the **State** tab and check that `urgency` and `product_area` hold the classifier answers.

**Terminal fallback:** if the web preview does not load, stop the server and run `adk run triage` from the same folder. Type a ticket at the prompt. Each response is printed with its author in square brackets, for example `[urgency_classifier]: high`, so you can read the order directly. Type `exit` to quit.

## Check your work

- Each of the three tickets gets an urgency, a product area and a draft reply.
- In the **Events** tab, both classifiers appear before `reply_drafter` for every ticket.
- If the drafter's first line shows a placeholder such as `{urgency}` instead of a value, check that the `output_key` names in `agent.py` match the placeholder names exactly.

## Clean up

- Stop `adk web` with **Ctrl+C** in Cloud Shell.
- Keep the `triage` folder and your support-desk agent folder. The next lab exposes the support-desk agent over A2A and calls it from a coordinator.
- No cloud resources were created, so there is nothing else to delete.
