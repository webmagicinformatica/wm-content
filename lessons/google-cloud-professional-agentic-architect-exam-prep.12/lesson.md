# Your first agent with the Agent Development Kit

You know the idea of an agent: a model that calls tools in a loop until it can answer. The practical question comes next. How do you turn that idea into code you can run, test, review and deploy? On Google Cloud, the open-source answer is the Agent Development Kit. Here you build a small support-desk agent, run it three ways and follow one turn step by step.

## What ADK is

The **Agent Development Kit (ADK)** is an open-source framework for building agents in code. It is built for Python first and is also available in other languages such as Java. Check the ADK documentation for the current list.

You describe an agent as an object with a **name**, a **model**, an **instruction** and a list of **tools**. ADK runs the agent loop for you. It sends messages to the model, calls your tools when the model asks for them, and records every step as an event.

Because the agent is ordinary code, it lives in a repository. You can review it, test it and deploy it like any other application.

## The project layout

An ADK project has one folder per agent. The examples here use a folder named `support_desk`.

| File | What it does |
|---|---|
| `support_desk/agent.py` | Defines the agent and its tools |
| `support_desk/__init__.py` | One line, `from . import agent`, so ADK can find the agent module |
| `support_desk/.env` | Settings such as the project and region. Settings, not secrets |

Inside `agent.py`, ADK looks for one variable named `root_agent`. It is the entry point: the agent that receives the user's message. If you give it another name, ADK cannot load your agent.

## A minimal agent.py

```python
from google.adk.agents import Agent

def get_ticket_status(ticket_id: str) -> dict:
    """Return the status of a support ticket, for example T-100."""
    tickets = {"T-100": "open", "T-101": "resolved"}
    return {"ticket_id": ticket_id, "status": tickets.get(ticket_id, "not found")}

root_agent = Agent(
    name="support_desk",
    model="gemini-3.8-flash",
    instruction="Help with support tickets. Use get_ticket_status to look them up.",
    tools=[get_ticket_status],
)
```

Read it in three blocks:

- **The import.** `Agent` is the ADK class for an agent driven by a model.
- **The tool.** A plain Python function with typed arguments and a docstring. ADK turns it into a tool and uses the name, the types and the docstring to describe the tool to the model. The function returns a dictionary, so the model gets a clear, structured result, even when a ticket isn't found.
- **`root_agent`.** It ties everything together: a name, a Gemini model, an instruction and the list of tools.

Model names change over time. `gemini-3.8-flash` was current when this lesson was written; if it has been retired, use a current Gemini model listed in Model Garden.

## Connecting to Gemini on Agent Platform

Three settings in `support_desk/.env` tell ADK to call Gemini models on Agent Platform in your own project:

```bash
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=global
```

The first setting selects Agent Platform; the variable name still says Vertex AI (newer ADK versions also accept `GOOGLE_GENAI_USE_ENTERPRISE`). The other two give your project ID and the location ADK sends model calls to. Current Gemini Flash models are offered at the `global` location rather than in a single region such as `us-central1`, so use `global` unless the model page lists your region. If you see `NOT_FOUND` or "model not found", check that the model is offered at the location you use.

The credentials come from **Application Default Credentials (ADC)**. The Google client library finds them on its own:

- In Cloud Shell, they are usually already there.
- On your own computer, run `gcloud auth application-default login` once.

So there is no API key in your code and none in `.env`. IAM roles on your identity control what the agent may call. The Agent Platform (Vertex AI) API must be enabled, and your identity needs a role that allows model calls, such as Vertex AI User; check the IAM documentation for the current role name. Each message calls a Gemini model, which is billed per use, so check the current pricing page.

## Three ways to run it

Open a terminal in the folder that contains `support_desk`, not inside it.

| Command | What you get | Use it for |
|---|---|---|
| `adk run support_desk` | A chat in your terminal | The quickest check that the agent answers |
| `adk web` | A development web UI, on port 8000 by default | Chatting and inspecting every event |
| `adk api_server` | The same agent as a local API, with no UI | Tests or other code that call the agent |

In Cloud Shell, open the web UI with **Web preview > Change port** (port `8000`, then **Change and Preview**). All three are development tools. Deploying to a managed runtime is a separate step.

## One turn, step by step

Pick `support_desk` from the list in the web UI and ask: "What is the status of ticket T-100?"

1. **User message.** The runner sends your message, the instruction and the tool descriptions to the model.
2. **Model call.** The model doesn't answer yet. It returns a function call: `get_ticket_status` with `T-100` as the argument.
3. **Tool call.** ADK runs your Python function.
4. **Tool result.** ADK sends the returned dictionary back to the model as a function response.
5. **Final answer.** The model now has the fact it needed and writes the answer: ticket T-100 is open.

In the **Events** tab, each step is its own event. Click one to see the request, the tool arguments and the result. If a tool is never called, or is called with the wrong argument, this is where you see it.

## Try it

1. Open Cloud Shell in your lab project and run `gcloud config set project your-project-id`, then `gcloud services enable aiplatform.googleapis.com`.
2. Create a virtual environment and install ADK:

```bash
python3 -m venv ~/adk-venv
source ~/adk-venv/bin/activate
pip install google-adk
```

3. Create the agent folder:

```bash
mkdir -p ~/adk-lab/support_desk
cd ~/adk-lab
echo "from . import agent" > support_desk/__init__.py
```

4. In the Cloud Shell Editor, create `support_desk/agent.py` with the code above, and `support_desk/.env` with your project ID.
5. Run `adk run support_desk` and ask about ticket T-100. The agent should say it is open. Press Ctrl+C to stop.
6. Run `adk web --port 8000`, open Web preview on port 8000 (Web preview > Change port), select `support_desk`, ask about T-101 and find the function call and function response in the Events tab.
7. Clean up: press Ctrl+C to stop `adk web`. If you are not keeping the agent, run `rm -rf ~/adk-lab ~/adk-venv`.

## Exam tips

- ADK loads the agent from a variable named `root_agent` in the agent folder's `agent.py`.
- `adk web` is for interactive development and inspecting events, `adk api_server` serves the agent as a local API for tests and other code, and `adk run` is a terminal chat. None of them is a production deployment.
- For Gemini on Agent Platform, expect `GOOGLE_GENAI_USE_VERTEXAI=TRUE` with a project and region, and ADC plus IAM roles rather than API keys in code.
- A tool's name, type hints and docstring become the description the model sees. When the agent skips a tool or passes the wrong argument, inspect the events of that turn first.

## Key terms

- **Agent Development Kit (ADK):** an open-source framework for building agents in code.
- **`root_agent`:** the variable ADK loads as the entry point of an agent.
- **Event:** one recorded step of a turn, such as a function call or a function response.
- **Application Default Credentials (ADC):** the way Google client libraries find credentials without keys in code.
