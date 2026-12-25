# Lab: Let a model call your Python function

## Goal

You will give a Gemini model two Python functions as tools, watch it ask for a tool call with arguments, run the function yourself, send the result back and get the final answer. Then you will let it use both tools for one question, inside a loop that stops after at most five tool calls. That loop is the core of every AI agent.

## Where and cost

- **Where:** your `ai-beginners` notebook in Google Colab.
- **Time:** about 15 minutes.
- **Cost:** nothing. A few requests on the Gemini API free tier, which has rate limits. If you see `429` or `RESOURCE_EXHAUSTED`, wait a minute and run the cell again.
- **Privacy:** the orders and rates below are made up. Google may use free-tier prompts to improve its products.

## Before you start

Continue in your `ai-beginners` notebook from the earlier labs. If Colab has restarted, run the install cell and the setup cell (`client` and `MODEL`) again first.

Remember the key idea: the model never runs anything. It only asks. Your code decides whether to run the function, runs it, and sends the result back.

## 1. Write the two tool functions

Add a text cell with the heading `Tool calling`, then this code cell. The **type hints** (`order_id: str`) and the **docstring** (the text in triple quotes) matter: the SDK turns them into the tool description and parameter schema the model reads.

```python
ORDERS = {
    "NL-1001": {"status": "shipped", "carrier": "Example Post", "expected_delivery": "2026-12-30"},
    "NL-1002": {"status": "processing", "note": "Packing today"},
    "NL-1003": {"status": "delivered", "delivered_on": "2026-12-20"},
}

# Fixed, illustrative exchange rates: how many EUR one unit of each currency is worth.
RATES_TO_EUR = {"EUR": 1.0, "USD": 0.92, "GBP": 1.17, "INR": 0.011}


def get_order_status(order_id: str) -> dict:
    """Look up the current status of a Northwind Leaf order.

    Args:
        order_id: The order id, for example NL-1001.
    """
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"error": f"No order with id {order_id}"}
    return {"order_id": order_id.strip().upper(), **order}


def convert_currency(amount: float, from_code: str, to_code: str) -> dict:
    """Convert an amount of money between currencies using Northwind Leaf's fixed rate table.

    Args:
        amount: The amount to convert, for example 1250.
        from_code: Three-letter code of the currency to convert from, for example INR.
        to_code: Three-letter code of the currency to convert to, for example EUR.
    """
    f, t = from_code.upper(), to_code.upper()
    if f not in RATES_TO_EUR or t not in RATES_TO_EUR:
        return {"error": f"Unsupported currency. Use one of {sorted(RATES_TO_EUR)}"}
    converted = round(amount * RATES_TO_EUR[f] / RATES_TO_EUR[t], 2)
    return {"amount": amount, "from": f, "to": t, "converted": converted}


print(get_order_status("NL-1001"))
print(convert_currency(1250, "INR", "EUR"))
```

Test them yourself first. You should see the order details for `NL-1001` and `{'amount': 1250, 'from': 'INR', 'to': 'EUR', 'converted': 13.75}`.

## 2. Pass the tools to the model and see the tool call

The SDK can run tools for you automatically, but then you can't see the steps. Here you turn that off, so you see every call.

```python
TOOLS = {"get_order_status": get_order_status, "convert_currency": convert_currency}

TOOL_CONFIG = types.GenerateContentConfig(
    system_instruction="You help Northwind Leaf staff. Use the tools for order data and currency maths; never guess them.",
    tools=[get_order_status, convert_currency],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

question = "What is the status of order NL-1001?"
contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]

response = client.models.generate_content(model=MODEL, contents=contents, config=TOOL_CONFIG)

for call in response.function_calls or []:
    print("The model asks to call:", call.name)
    print("With arguments:", dict(call.args))
```

You should see `The model asks to call: get_order_status` and `With arguments: {'order_id': 'NL-1001'}`. The model has not answered the question. It has asked your program to run a function.

## 3. Run the function and send the result back

```python
call = response.function_calls[0]
result = TOOLS[call.name](**call.args)
print("Function result:", result)

contents.append(response.candidates[0].content)  # the model's tool call
contents.append(types.Content(role="user", parts=[
    types.Part.from_function_response(name=call.name, response={"result": result}, id=call.id)
]))

final = client.models.generate_content(model=MODEL, contents=contents, config=TOOL_CONFIG)
print("Final answer:", final.text)
```

You should see the function result (shipped, Example Post, 2026-12-30), then a final answer in plain words, for example "Order NL-1001 has shipped with Example Post and should arrive on 30 December 2026."

The `contents` list is the whole conversation so far: your question, the model's tool call and your result. The API has no memory, so you send all of it again.

## 4. Use both tools in a loop with a five-call limit

A real question can need several tool calls. This function repeats the steps until the model answers in text, and stops after `max_tool_calls` calls in any case.

```python
def run_agent(question, max_tool_calls=5):
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]
    calls_made = 0
    print("Question:", question)
    while True:
        response = client.models.generate_content(model=MODEL, contents=contents, config=TOOL_CONFIG)
        if not response.function_calls:
            print("Final answer:", response.text)
            return response.text
        contents.append(response.candidates[0].content)
        result_parts = []
        for call in response.function_calls:
            if calls_made >= max_tool_calls:
                print(f"Stopped: reached the limit of {max_tool_calls} tool calls.")
                return None
            calls_made += 1
            print(f"Tool call {calls_made}: {call.name}({dict(call.args)})")
            function = TOOLS.get(call.name)
            result = function(**call.args) if function else {"error": f"Unknown tool {call.name}"}
            print("   result:", result)
            result_parts.append(types.Part.from_function_response(
                name=call.name, response={"result": result}, id=call.id))
        contents.append(types.Content(role="user", parts=result_parts))


run_agent("Order NL-1002 cost 1250 INR. Has it shipped yet, and what is that amount in EUR?")
```

You should see two tool calls (in either order, sometimes both in one step): `get_order_status({'order_id': 'NL-1002'})` and `convert_currency({'amount': 1250, 'from_code': 'INR', 'to_code': 'EUR'})`, each with its result, then a final answer saying the order is still being packed and the amount is 13.75 EUR.

Now see the limit work. Run the same question with a limit of one call:

```python
run_agent("Order NL-1002 cost 1250 INR. Has it shipped yet, and what is that amount in EUR?", max_tool_calls=1)
```

You should see one tool call, then `Stopped: reached the limit of 1 tool calls.` Without a limit, a confused model could keep calling tools and spend your quota.

Finally, add a text cell with one line: which part of the loop is the model's job, and which part is your code's job.

## Check your work

- The notebook shows the model's tool calls with their names and arguments.
- It shows your functions' results and a final answer that matches them (shipped with Example Post; still processing and 13.75 EUR).
- The loop stops within five calls, and with `max_tool_calls=1` it stops after one call.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. Nothing else was created.
