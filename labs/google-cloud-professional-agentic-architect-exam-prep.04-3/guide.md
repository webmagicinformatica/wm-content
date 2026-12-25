# Lab: Choose a model: Gemini versus an open model from Model Garden in the same ADK agent

**Goal:** Run the same support-desk agent on two models and compare them with numbers, not guesses. One is a Gemini Flash model. The other is an open model that Model Garden offers as a managed API, such as Gemma 4. You measure latency, whether each model calls `get_ticket_status` correctly, and how many tokens each one uses. Then you turn the tokens into a cost estimate and decide.

**Where and cost:** Cloud Shell in your lab project and the Model Garden page in the console. Allow about 25 minutes. Both models are managed and serverless: you pay per token, and there is no endpoint or GPU to deploy, so nothing bills while you are idle. The lab sends about 20 short prompts to each model, which costs very little and is normally covered by trial credits. Prices differ by model. Check the Agent Platform (Vertex AI) generative AI pricing page, which lists Gemini models and the open models offered as managed APIs.

## Before you start

- Read the lesson "Choosing a model for an agent: LLM or SLM, self-hosted or managed, open or proprietary".
- You need the lab project from the first lab, with the Vertex AI API (`aiplatform.googleapis.com`) enabled and a budget alert set.
- You need the ADK set-up from the first ADK lab: the virtual environment `~/adk-venv` and the folder `~/agent-lab` with your `support_desk` agent and its `.env` file.
- Do not click **Deploy** on any Model Garden card in this lab. Deploying creates an endpoint on GPUs that bills every hour it runs. This lab only uses models marked **API Service**, which need no deployment.

## Step 1: Pick the two models in Model Garden

1. In the console, open **Model Garden** (under Agent Platform or Vertex AI in the navigation menu).
2. Search for `Gemini` and open the current **Flash** model. Copy its model ID, for example `gemini-3.8-flash`. If you already use one in `support_desk/.env` (the `AGENT_MODEL` line), use the same ID.
3. Search for `Gemma`. Look for a card whose name includes **API Service**. At the time of writing this is **Gemma 4 26B A4B IT** with the model ID `gemma-4-26b-a4b-it-maas`, offered at the `global` location. Open the card and check:
   - the model ID
   - the locations it lists
   - its licence (open-weight models have their own licence terms)
4. If the card shows an **Enable** button, click it. A managed model must be enabled before you can call it.

   If you cannot find a Gemma card marked API Service, use another open model with an API Service card, for example a Llama model. Its ID then starts with the publisher, such as `meta/`. Check its locations on the card.

5. In Cloud Shell, set the values. For a Google open model, the ID you send has the form `google/<model ID from the card>`:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   export GEMINI_MODEL_ID="gemini-3.8-flash"                      # your Flash model ID
   export OPEN_MODEL_ID="google/gemma-4-26b-a4b-it-maas"          # publisher/model ID from the card
   export OPEN_MODEL_LOCATION="global"                            # a location the card lists
   ```

6. Send the open model one test request. Managed open models answer on an OpenAI-compatible Chat Completions endpoint in Agent Platform. This is one small billable call:

   ```bash
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "Content-Type: application/json" \
     "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/${OPEN_MODEL_LOCATION}/endpoints/openapi/chat/completions" \
     -d '{"model":"'"${OPEN_MODEL_ID}"'","messages":[{"role":"user","content":"In one sentence, what is a support ticket?"}]}' \
     | jq '{text: .choices[0].message.content, usage: .usage}'
   ```

   Expected output: a JSON object with one sentence in `text`, and a `usage` object with `prompt_tokens`, `completion_tokens` and `total_tokens`. If you see an error instead, go to Troubleshooting before you continue.

## Step 2: Install the LiteLLM wrapper and create the agent

ADK calls Gemini directly. For other models it offers the `LiteLlm` wrapper, which speaks the OpenAI-compatible format. You point it at the same endpoint you just called.

1. Install ADK's optional extensions, which include a LiteLLM version that ADK supports:

   ```bash
   pip install --upgrade "google-adk[extensions]"
   python -c "import litellm; from google.adk.models.lite_llm import LiteLlm; print('LiteLlm ready')"
   ```

   The last line prints `LiteLlm ready`.

2. Create a new agent folder and copy your connection settings into it:

   ```bash
   mkdir -p model_choice
   cp support_desk/.env model_choice/.env
   echo 'from . import agent' > model_choice/__init__.py
   ```

3. Create `model_choice/agent.py`. It uses the same instruction and the same `get_ticket_status` tool as the support-desk agent. Only the model changes.

   ```bash
   cat > model_choice/agent.py <<'EOF'
   import os

   from google.adk.agents import Agent
   from google.adk.models.lite_llm import LiteLlm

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

       Returns:
           A dict with "status" set to "success" and the ticket's state and summary,
           or "status" set to "error" and an error_message if the ticket does not exist.
       """
       key = ticket_id.strip().upper()
       ticket = TICKETS.get(key)
       if ticket is None:
           return {"status": "error", "error_message": f"No ticket found with id {key}."}
       return {"status": "success", "ticket_id": key, "state": ticket["state"], "summary": ticket["summary"]}


   INSTRUCTION = (
       "You are a support-desk assistant. When the user asks about a ticket, "
       "call get_ticket_status with the ticket id and answer from its result. "
       "Never guess a ticket's status. If the tool returns an error, say so and "
       "ask the user to check the id. Keep answers to one or two sentences."
   )


   def build_agent(name: str, model) -> Agent:
       return Agent(
           name=name,
           model=model,
           description="Answers questions about support tickets.",
           instruction=INSTRUCTION,
           tools=[get_ticket_status],
       )


   # Proprietary, managed: Gemini on Agent Platform, called directly by ADK.
   # Uses GEMINI_MODEL_ID from your shell, or AGENT_MODEL from .env if it is not set.
   gemini_model_id = os.environ.get("GEMINI_MODEL_ID") or os.environ["AGENT_MODEL"]
   gemini_agent = build_agent("support_desk_gemini", gemini_model_id)

   # Open-weight, managed: the open model's OpenAI-compatible endpoint, through LiteLLM.
   # The "openai/" prefix tells LiteLLM which request format to use. The access token
   # comes from your shell, lasts about an hour and is never written to a file.
   open_model = LiteLlm(
       model="openai/" + os.environ["OPEN_MODEL_ID"],
       api_base=(
           "https://aiplatform.googleapis.com/v1/projects/"
           + os.environ["GOOGLE_CLOUD_PROJECT"]
           + "/locations/"
           + os.environ.get("OPEN_MODEL_LOCATION", "global")
           + "/endpoints/openapi"
       ),
       api_key=os.environ["OPEN_MODEL_TOKEN"],
   )
   open_agent = build_agent("support_desk_open", open_model)

   # adk web shows root_agent. Set MODEL_CHOICE=gemini to switch.
   root_agent = gemini_agent if os.environ.get("MODEL_CHOICE") == "gemini" else open_agent
   EOF
   ```

   Two details matter here:
   - The model IDs are read from environment variables, so you can swap models without editing code. The variables you exported in Step 1 only last for this Cloud Shell tab. If you open a new tab, export them again.
   - `OPEN_MODEL_TOKEN` is a short-lived access token for your own user. It is not an API key, and it never goes into `.env` or any file.

## Step 3: Chat with the open-model agent in adk web

1. Put a fresh access token in your shell and start the web UI from `~/agent-lab`:

   ```bash
   export OPEN_MODEL_TOKEN=$(gcloud auth print-access-token)
   adk web --port 8000
   ```

   The log ends with a line saying the server is running on `http://127.0.0.1:8000`.

2. Click **Web preview > Change port**, enter `8000`, then click **Change and Preview**. In the agent selector, choose `model_choice`.
3. Ask: `What is the status of ticket T-1001?`
4. Open the **Events** panel. You should see a function call to `get_ticket_status` with `ticket_id` set to `T-1001`, its response, and a final answer that says the ticket is open.

   An open model may answer without calling the tool, or format the call differently. That is a real finding, not a bug in your lab. Note it for your table.

5. Stop the server with **Ctrl+C**.

**Fallback:** if the preview does not load, run `adk run model_choice` and type the question at the prompt. Type `exit` to quit.

## Step 4: Run the same prompts against both models

1. Create the comparison script in `~/agent-lab`. It sends four prompts to each model twice, in a fresh session each time, and records what happened.

   ```bash
   cat > compare_models.py <<'EOF'
   import asyncio
   import time

   from dotenv import load_dotenv

   load_dotenv("model_choice/.env")

   from google.adk.runners import InMemoryRunner
   from google.genai import types

   from model_choice.agent import gemini_agent, open_agent

   # (prompt, the ticket id a correct agent looks up, or None for no tool call)
   PROMPTS = [
       ("What is the status of ticket T-1001?", "T-1001"),
       ("can you check t-1002 for me", "T-1002"),
       ("Is ticket T-9999 resolved yet?", "T-9999"),
       ("Hi! What kinds of things can you help me with?", None),
   ]
   ROUNDS = 2


   async def run_once(agent, prompt):
       runner = InMemoryRunner(agent=agent, app_name="compare")
       session = await runner.session_service.create_session(app_name="compare", user_id="lab")
       calls, tokens_in, tokens_out, answer = [], 0, 0, ""
       start = time.perf_counter()
       async for event in runner.run_async(
           user_id="lab",
           session_id=session.id,
           new_message=types.Content(role="user", parts=[types.Part(text=prompt)]),
       ):
           for call in event.get_function_calls():
               calls.append(str((call.args or {}).get("ticket_id", "")).strip().upper())
           if event.usage_metadata:
               tokens_in += event.usage_metadata.prompt_token_count or 0
               tokens_out += event.usage_metadata.candidates_token_count or 0
           if event.is_final_response() and event.content and event.content.parts:
               answer = "".join(part.text or "" for part in event.content.parts)
       return time.perf_counter() - start, calls, tokens_in, tokens_out, answer


   async def main():
       print(f"{'model':<20} {'prompt':<8} {'avg s':>6} {'tool ok':>8} {'in tok':>7} {'out tok':>8}")
       for agent in (gemini_agent, open_agent):
           totals = [0.0, 0, 0, 0]
           for number, (prompt, expected) in enumerate(PROMPTS, start=1):
               seconds, correct, tokens_in, tokens_out = 0.0, 0, 0, 0
               for _ in range(ROUNDS):
                   s, calls, t_in, t_out, answer = await run_once(agent, prompt)
                   ok = (not calls) if expected is None else (expected in calls)
                   seconds += s
                   correct += int(ok)
                   tokens_in += t_in
                   tokens_out += t_out
               print(f"{agent.name:<20} {'P' + str(number):<8} {seconds / ROUNDS:>6.2f} "
                     f"{str(correct) + '/' + str(ROUNDS):>8} {tokens_in:>7} {tokens_out:>8}")
               print(f"{'':<20} last answer: {answer[:90]!r}")
               totals = [totals[0] + seconds, totals[1] + correct, totals[2] + tokens_in, totals[3] + tokens_out]
           runs = ROUNDS * len(PROMPTS)
           print(f"{agent.name:<20} {'TOTAL':<8} {totals[0] / runs:>6.2f} "
                 f"{str(totals[1]) + '/' + str(runs):>8} {totals[2]:>7} {totals[3]:>8}\n")


   asyncio.run(main())
   EOF
   ```

2. Refresh the token and run the script. It makes 16 calls to each model, so allow a minute or two:

   ```bash
   export OPEN_MODEL_TOKEN=$(gcloud auth print-access-token)
   python compare_models.py
   ```

   Expected output: a header line, then four rows and a `TOTAL` row for `support_desk_gemini`, followed by the same for `support_desk_open`. Each row shows the average seconds per prompt, how many runs called the tool correctly (for example `2/2`), and the input and output tokens. A `last answer` line under each row shows what the model said. Your numbers will differ from anyone else's.

   How "tool ok" is decided:
   - P1 to P3 pass when the model called `get_ticket_status` with the right id. P3 uses a ticket that does not exist, so a good answer then says the id was not found.
   - P4 passes when the model did **not** call the tool, because the question is not about a ticket.

## Step 5: Turn the numbers into a decision

1. Open the Agent Platform (Vertex AI) generative AI pricing page. Find the input and output price per million tokens for your Gemini Flash model, and for your open model in the section on open models offered as managed APIs.
2. Copy the `TOTAL` rows into a table like this one and work out the cost of the run: cost = in tokens × input price ÷ 1,000,000 + out tokens × output price ÷ 1,000,000.

   | | Gemini Flash | Open model (managed) |
   |---|---|---|
   | Average seconds per prompt | | |
   | Correct tool behaviour (of 8) | | |
   | Input / output tokens | | |
   | Estimated cost of this run | | |
   | Cost for 100,000 conversations like these (× 12,500) | | |

3. Answer these questions in a sentence each. They are the trade-offs the exam asks about:
   - **LLM or SLM:** the open model in this lab is smaller (in the Gemma 4 name, `A4B` means about 4 billion parameters are active for each token). Was it fast and accurate enough for a narrow step like a ticket lookup? Would you still give it a long, ambiguous request?
   - **Managed or self-hosted:** both models here are managed, so you paid only per token and ran no servers. What would change if a rule said the weights must run on your own infrastructure? (You would deploy the open model to GKE or to Cloud Run with GPUs, and pay for GPUs while they run.)
   - **Open or proprietary:** what does the open model give you that Gemini does not, for example pinning an exact version or tuning it yourself? What does its licence require?
   - **Architecture:** could one agent use both, for example Gemini for planning and the open model for a simple classification step?

## Check your work

- The `curl` test in Step 1 returned text and a `usage` object from the open model.
- In `adk web`, the open-model agent's events showed a `get_ticket_status` call, or you noted that it answered without one.
- `compare_models.py` printed rows and a `TOTAL` for both `support_desk_gemini` and `support_desk_open`.
- Your table has latency, correct tool behaviour and an estimated cost for both models, plus a one-sentence answer to each question in Step 5.

## Clean up

- Stop `adk web` with **Ctrl+C** if it is still running.
- Nothing was deployed. Managed models bill per token only, so they cost nothing while unused.
- Optional: on the open model's card in Model Garden, disable its API if you will not use it again.
- Keep `~/agent-lab/model_choice` and `compare_models.py` if you like. Later labs do not need them.
- Run `unset OPEN_MODEL_TOKEN` to remove the token from your shell. It also expires by itself after about an hour.

## Troubleshooting

- **`404` or "model not found" from the open model.** Check the ID on the model card. For a Google open model the request uses `google/` followed by the card's model ID. Also check that `OPEN_MODEL_LOCATION` is a location the card lists, and that you clicked **Enable** on the card.
- **`401` or "invalid authentication credentials" after a while.** The access token has expired. Run `export OPEN_MODEL_TOKEN=$(gcloud auth print-access-token)` again, and restart `adk web` or the script.
- **`403` with "permission denied" or "API not enabled".** The open model's API Service is not enabled yet. Enable it on its Model Garden card, wait a minute and try again. Make sure `gcloud config get-value project` shows your lab project.
- **The open model never calls the tool, or the call fails to parse.** Tool calling support differs between open models and versions. Record it in your table: it is exactly the kind of difference this comparison is for. You can also try another managed open model whose model card lists function calling.
- **`ModuleNotFoundError: No module named 'litellm'`.** Make sure the prompt shows `(adk-venv)`, then run `pip install --upgrade "google-adk[extensions]"` again.
