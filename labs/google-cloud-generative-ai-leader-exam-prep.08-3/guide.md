# Lab: Build and talk to an agent with the Agent Development Kit

**Goal:** create a small agent with Google's open-source Agent Development Kit (ADK), give it two tools written as plain Python functions, and watch in the ADK web UI how it decides which tool to call.

**Where and cost:** Cloud Shell (**shell.cloud.google.com**) in your browser and a free Gemini API key from Google AI Studio, with a personal Google account. Cloud Shell is free and needs no billing; the free Gemini API tier is enough for this lab. About 35 minutes.

**Before you start:**

- Use a personal Google account.
- Treat the API key like a password: keep it only in the `.env` file in Cloud Shell, don't paste it into chats or documents, and delete it at the end.
- You don't need to know Python: every line is given. The tools return made-up data.

## Get a Gemini API key

1. Open **aistudio.google.com**, select **Get API key** (or **API keys**) and **Create API key**. Accept the default project.
2. Copy the key. You will paste it once, in the next step.

## Install ADK and create an agent

1. Open **shell.cloud.google.com**. A terminal opens; it already has Python.
2. Create a folder and a Python environment, then install ADK:

   ```bash
   mkdir -p ~/adk-lab && cd ~/adk-lab
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --quiet google-adk
   ```

3. Create the agent's files:

   ```bash
   adk create shop_agent
   ```

   It asks three questions: for the model, choose the first Gemini Flash option; for the backend, choose **Google AI**; then paste your API key and press Enter. It creates `shop_agent/` with `agent.py`, `__init__.py`, `.env` and `.gitignore`, and warns that the key is stored in `.env`.

4. Check that `.env` holds your key (the command prints only the variable names):

   ```bash
   cut -d= -f1 shop_agent/.env
   ```

   You should see `GOOGLE_API_KEY` and a backend setting such as `GOOGLE_GENAI_USE_ENTERPRISE`. If `GOOGLE_API_KEY` is missing, open the file with `nano shop_agent/.env`, add the line `GOOGLE_API_KEY=` followed by your key, and save with Ctrl+O, Enter, Ctrl+X. (Typing the key in an `echo` command would keep it in your shell history.)

## Give the agent two tools

Replace `agent.py` with an agent for an online shop:

```bash
cat > shop_agent/agent.py <<'PY'
from google.adk.agents.llm_agent import Agent


def get_order_status(order_id: str) -> dict:
    """Returns the delivery status of an order by its order number, for example A-1042."""
    orders = {
        "A-1042": {"status": "delayed", "reason": "weather at the courier hub", "eta_days": 2},
        "A-2077": {"status": "delivered", "delivered": "yesterday"},
    }
    return orders.get(order_id, {"status": "not found"})


def get_return_policy(category: str) -> dict:
    """Returns the return policy for a product category such as 'electronics' or 'clothing'."""
    days = {"electronics": 10, "clothing": 30}
    if category.lower() in days:
        return {"category": category, "return_days": days[category.lower()]}
    return {"category": category, "return_days": "unknown"}


root_agent = Agent(
    model="gemini-flash-latest",
    name="shop_agent",
    description="Answers questions about orders and returns for an online shop.",
    instruction=(
        "You are a polite support agent for an online shop. Use get_order_status for order "
        "questions and get_return_policy for return questions. Never guess; if a tool says "
        "'not found' or 'unknown', say so and offer to connect the customer to a person."
    ),
    tools=[get_order_status, get_return_policy],
)
PY
```

The **docstring** under each function is the tool description the model reads, just like the function declaration in the AI Studio lab.

## Talk to it in the ADK web UI

1. From `~/adk-lab` (the folder that contains `shop_agent`), start the web UI:

   ```bash
   adk web --port 8080 --allow_origins "https://8080-$WEB_HOST"
   ```

   `--allow_origins` tells ADK to trust Cloud Shell's Web preview address (`$WEB_HOST` is set by Cloud Shell). Wait for a line saying the server is running on `http://127.0.0.1:8080` (or `localhost:8080`).

2. In Cloud Shell, select **Web preview** (the eye-shaped icon) > **Preview on port 8080**. The ADK web UI opens in a new tab. Select `shop_agent` in the agent list if it isn't selected.
3. Send these one at a time and read each answer:

   ```text
   Where is order A-1042?
   Can I return a jacket I bought last week?
   Where is order Z-9999?
   ```

   The tool knows only the categories `electronics` and `clothing`, so for the jacket the model has to work out that a jacket is clothing. Note whether it did.

4. Select the events (the small boxes for the function call and function response) beside a reply, or open the **Events** or **Trace** tab. You can see which tool the agent called, with what input, and what came back.

ADK's web UI is a developer tool for testing, not for customers. In production, the same agent code would be deployed to a managed runtime such as Agent Platform's Agent Runtime (formerly Agent Engine) or Cloud Run.

## Write four lines

1. What the model did and what your Python code did in each turn.
2. How the agent handled `Z-9999`, and which line of the instruction made it behave that way.
3. One more tool this shop agent would need, and one tool you would never give it without a human approval step.
4. Where ADK sits in the Google Cloud agent stack from the lesson, compared with building an agent without code in Agent Studio or Gemini Enterprise.

## Check your work

You created `shop_agent` with two tools, chatted with it in the ADK web UI, saw its tool calls in the events and wrote the four lines.

## Clean up

1. In Cloud Shell, press **Ctrl+C** to stop `adk web`.
2. Delete the lab folder, which also deletes the `.env` file with your key:

   ```bash
   deactivate
   rm -rf ~/adk-lab
   ```

3. In AI Studio, open **API keys** and delete the key you created (or keep it if you will use it again, and never share it).

## Troubleshooting

- **`adk: command not found`:** the Python environment isn't active. Run `cd ~/adk-lab && source .venv/bin/activate`.
- **`API key not valid` or `PERMISSION_DENIED`:** check the key in `shop_agent/.env` has no quotes or spaces you didn't intend, or create a new key in AI Studio.
- **The model name is refused (`404` or `not found`):** model names change. Pick a current Gemini Flash model name from AI Studio's model list and put it in `model=` in `agent.py`.
- **`Forbidden: host not allowed` or `Forbidden: origin not allowed`:** stop `adk web` with Ctrl+C and start it again with `--allow_origins "*"`. That is fine here, because only your account can reach Cloud Shell's Web preview.
- **Web preview shows an error page:** check that `adk web` is still running and that you chose the same port (8080).
- **"Quota exceeded" or `429`:** the free tier limits requests per minute; wait a minute and try again.
