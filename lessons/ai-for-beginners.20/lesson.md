# AI tool calling step by step

A customer asks a support assistant, "Where is my order A1001?" The model has never seen your order system. It can't open a database, check the weather or do exact sums with certainty. On its own, it can only write text. **Tool calling** is how it gets help: the model asks your program to run a function, and then uses the result. Here is one tool call, followed from start to finish.

## The idea in one sentence

You describe some functions to the model; when a question needs one, the model replies with a request to run it; **your code** runs it and sends back the result; the model then writes the answer.

The model never runs anything itself. It only asks.

## Step 1: describe the tool

Each tool is described with three things:

- A **name**: `get_order_status`
- A **clear description**: "Look up the delivery status of an order by its id."
- A **JSON Schema** for its parameters: `order_id`, a string.

The model chooses tools from their descriptions, so write them the way you would explain the function to a new colleague. In the Gemini Python SDK (`google-genai`) you can pass a Python function directly: its name, type hints and docstring become the description and the schema.

```python
def get_order_status(order_id: str) -> dict:
    """Look up the delivery status of an order by its id, for example A1001."""
    orders = {"A1001": "shipped", "A1002": "processing"}
    return {"order_id": order_id, "status": orders.get(order_id, "not found")}
```

## Step 2: the model replies with a tool call

You send the question together with the tool descriptions. Instead of text, the model replies with a **tool call**: the tool's name and the **arguments** it wants, such as `get_order_status` with `order_id = "A1001"`.

## Step 3: your code checks and runs the function

Your program reads the tool call, **checks the arguments** (is this a real order id? is this user allowed to see it?) and runs the function. This is the point where you are in control.

## Step 4: send the result back

You send the function's result back to the model, along with the conversation so far. The model then writes the final answer: "Order A1001 has shipped." For harder questions it may call several tools, or the same tool again, before it answers.

## The full example in Python

This runs in Google Colab with your `GEMINI_API_KEY` in Colab Secrets and the `google-genai` package installed. Automatic function calling is turned off so you can see each step.

```python
from google import genai
from google.genai import types
from google.colab import userdata

client = genai.Client(api_key=userdata.get("GEMINI_API_KEY"))
MODEL = "gemini-3.8-flash"  # pick a current Flash model from the Google AI Studio model list

config = types.GenerateContentConfig(
    tools=[get_order_status],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)
contents = [types.Content(role="user", parts=[types.Part(text="Where is order A1001?")])]

# Step 2: the model asks for a tool
response = client.models.generate_content(model=MODEL, contents=contents, config=config)
call = response.function_calls[0]
print(call.name, call.args)

# Step 3: your code runs it
result = get_order_status(**call.args)

# Step 4: send the result back for the final answer
contents.append(response.candidates[0].content)
contents.append(types.Content(role="user", parts=[
    types.Part.from_function_response(name=call.name, response={"result": result}, id=call.id)]))
final = client.models.generate_content(model=MODEL, contents=contents, config=config)
print(final.text)
```

The first print shows the tool call, `get_order_status` with `{'order_id': 'A1001'}`. The last print shows the model's answer, using the status your function returned. If you leave automatic function calling on, the SDK runs these steps for you, which is convenient but hides what happens.

## From one call to an agent

Repeat the loop (ask, call, run, return) until the model gives a final answer, and you have an **agent**. Always set a **maximum number of steps**, for example five tool calls. Without one, a confused model can loop for a long time and use up tokens.

## Safety: your code decides

- **Validate arguments** like any outside input. The model can ask for an order that isn't the user's.
- Start with **read-only** tools such as lookups and sums.
- **Ask a human** before anything that changes data, sends messages or spends money.
- Never pass the model's arguments to a shell or run them as code.

## Try it

1. Open your Colab notebook with `GEMINI_API_KEY` in Colab Secrets and run `%pip install -q -U google-genai`.
2. Paste the function and the full example, and run them.
3. Ask about order A1002, then about an order that doesn't exist, and read each answer.
4. Write a second tool, such as one that adds up a list of prices, and pass both tools.
5. Clean up: nothing to clean up. Keep the notebook and the secret for later.

## Common mistakes

- Thinking the model runs the function itself.
- Vague tool descriptions, so the model picks the wrong tool.
- Running whatever arguments the model sends without checking them.
- No step limit on the loop.

## Key terms

- **Tool calling**: the model asks your program to run a function and uses the result.
- **Tool description**: a tool's name, description and parameter schema.
- **Arguments**: the values the model asks to pass to the function.
- **Agent**: a model calling tools in a loop until the job is done.
- **Step limit**: the maximum number of tool calls allowed in one run.
