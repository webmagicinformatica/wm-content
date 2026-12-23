# Lab: Build a small agent with Strands Agents

**Goal:** build a model-driven agent with the open-source Strands Agents SDK, give it one custom `@tool` function and one built-in tool, watch it call both, and read its metrics.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. A few short model calls cost a few cents at most; check the current Amazon Bedrock pricing page. Nothing is left running.

**Before you start:** this lab practises the same tool loop you wrote by hand in the Converse API lab, now run by a framework. Your identity needs `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` for the model and its inference profile. Strands Agents needs Python 3.10 or later.

## 1. Set up CloudShell and the model ID

1. In the AWS console, set the Region to **US East (N. Virginia)**.
2. Open **Amazon Bedrock > Cross-Region inference** and copy the US **Inference profile ID** of **Amazon Nova 2 Lite** (or another low-cost model that supports tool use).
3. Open **AWS CloudShell** from the console toolbar.
4. Store the ID:

```bash
export MODEL_ID="<inference-profile-id>"
```

5. Check the Python version:

```bash
python3 --version
```

If it shows 3.10 or later, use `python3` below. If it is older, install a newer version for this session and use `python3.11` instead of `python3` in the next step:

```bash
sudo dnf install -y python3.11
```

## 2. Create a virtual environment and install Strands

1. Create and activate the environment, then install the two packages:

```bash
python3 -m venv strands-env
source strands-env/bin/activate
pip install --upgrade pip
pip install strands-agents strands-agents-tools
```

2. The install takes a minute or two and ends with `Successfully installed ...`. Your prompt now starts with `(strands-env)`.

## 3. Write an agent with one tool

1. Run `nano agent.py`, paste the code below, save with **Ctrl+O** and **Enter**, and exit with **Ctrl+X**.

```python
import os
import sys

from strands import Agent, tool
from strands.models import BedrockModel


@tool
def word_count(text: str) -> int:
    """Count the words in a piece of text. Use it whenever the user asks how many words something has."""
    return len(text.split())


model = BedrockModel(model_id=os.environ["MODEL_ID"], region_name="us-east-1")
agent = Agent(
    model=model,
    system_prompt="You are a concise writing assistant. Always use your tools for counting and arithmetic.",
    tools=[word_count],
)

question = sys.argv[1] if len(sys.argv) > 1 else "How many words are in this sentence: 'small agents are easy to test'?"
result = agent(question)

summary = result.metrics.get_summary()
print("\n--- metrics ---")
print("Cycles:", summary.get("total_cycles"))
print("Tokens:", summary.get("accumulated_usage"))
print("Tools used:", list(summary.get("tool_usage", {}).keys()))
```

What the parts do: `@tool` turns the function into a tool, using its name, type hints and docstring as the definition. `BedrockModel` points the agent at your inference profile. The agent runs the loop itself: the model decides to call the tool, Strands runs it and feeds the result back.

## 4. Watch the agent call the tool

1. Run:

```bash
python3 agent.py
```

2. The agent streams its answer to the screen. Expect a line such as `Tool #1: word_count`, then an answer of 6 words.
3. Below the answer, the metrics show the number of cycles (usually 2: one to ask for the tool, one to answer), the input and output token counts, and `word_count` under tools used.

## 5. Add a built-in calculator tool

1. Open the file again with `nano agent.py`.
2. Below the line `from strands.models import BedrockModel`, add:

```python
from strands_tools import calculator
```

3. Change the tools line to:

```python
    tools=[word_count, calculator],
```

4. Save and exit, then ask a question that needs both tools:

```bash
python3 agent.py "Count the words in 'tools turn a model into an agent', then multiply that number by 37."
```

5. Expect `Tool #1: word_count` and then a calculator call (the line names `calculator`), and a final answer of 7 words and 259.

## Check your work

- The agent's answers are correct: 6 words for the first question; 7 words and 259 for the second.
- The output of the second run shows both `word_count` and `calculator` being called.
- The metrics print the number of cycles and the token usage after each run.

## Clean up

1. Leave the virtual environment and delete it with the script:

```bash
deactivate
rm -rf strands-env agent.py
```

2. Nothing else was created. The calls cost a few cents at most.
