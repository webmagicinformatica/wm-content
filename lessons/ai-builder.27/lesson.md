# The agent loop from scratch: the loop and tool calls

A customer asks, "Where is my order TM-48213?" The model doesn't know: the answer is in your order system. With tool calling, the model can ask your code to look the order up, read the result and then answer. Wrap that in a loop and you have an agent. Agent frameworks hide this loop, but it fits in about thirty lines, and once you've written it you can debug any framework built on it.

## The loop

1. Call the model with the **conversation** so far and the **tool definitions**.
2. If the reply contains **tool calls**, run each tool in your code and append the results to the conversation.
3. Go back to step 1.
4. When the model replies **without** a tool call, that reply is the final answer.

That's the whole idea. Everything else, including limits, approvals and memory, is built around this loop.

## Tool definitions

A tool definition has three parts: a **name**, a **description** that tells the model when to use it, and a **JSON Schema** for its arguments. In the OpenAI-compatible chat completions format, which many providers and local servers such as Ollama accept:

```json
{
  "type": "function",
  "function": {
    "name": "get_order",
    "description": "Look up a TrailMart order by its id. Use it when the customer gives an order id like TM-48213.",
    "parameters": {
      "type": "object",
      "properties": {"order_id": {"type": "string", "pattern": "^TM-\\d{5}$"}},
      "required": ["order_id"]
    }
  }
}
```

Other providers' native APIs use slightly different field names for the same three parts.

The model replies with a tool call: the tool name and the **arguments as a JSON string**. The model can produce invalid JSON, a wrong type or a made-up order id, so **validate the arguments** before you run anything.

## The message flow

The conversation grows in a fixed pattern:

| Role | Content |
|---|---|
| user | Where is my order TM-48213? |
| assistant | (no text) tool call `call_1`: get_order({"order_id": "TM-48213"}) |
| tool | `tool_call_id: call_1` → {"status": "shipped", "eta": "2026-12-28"} |
| assistant | Your order TM-48213 has shipped and should arrive on 28 December. |

Two rules matter. First, append the assistant message **with its tool calls** to the conversation before the results. Second, send **one tool-result message per tool call**, with the **matching id**. If an id is missing or wrong, most APIs reject the request.

## A minimal loop in Python

```python
import json

def run_agent(messages, tools, registry, chat, max_steps=6):
    for _ in range(max_steps):
        reply = chat(messages, tools=tools)
        if not reply.tool_calls:
            return reply.text
        messages.append({"role": "assistant", "content": reply.text or "", "tool_calls": reply.tool_calls})
        for call in reply.tool_calls:
            fn = registry[call["function"]["name"]]
            args = json.loads(call["function"]["arguments"])
            result = fn(**args)
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
    return "Sorry, I couldn't finish that. A person will follow up."
```

`registry` maps tool names to your Python functions. Notice the `max_steps` limit even in this minimal version: a loop with no limit is a bug waiting to happen. What happens when a tool fails or the arguments are wrong is the subject of making the loop safe.

## The model never runs anything

The model only **asks**. Your code decides whether to run the tool, with which arguments, as which user, and what to send back. That is good news: every rule you need (which tools exist, which order ids this user may see, which actions need approval) can be enforced in code, where the model can't talk its way around it.

## Parallel tool calls

A model may request **several tools in one reply**, for example `get_order` for two orders the customer mentions. Run them all (in parallel if they are independent), append one result per call with its id, and call the model again. Don't assume there is only one tool call.

## Frameworks

Frameworks such as the OpenAI Agents SDK, the Claude Agent SDK, LangGraph, Google's Agent Development Kit (ADK), Strands Agents and Pydantic AI wrap this loop and add features: tracing, handoffs between agents, memory and approvals. They save time. But when an agent misbehaves, you'll be reading exactly these messages, so build the loop by hand once.

## Try it

1. Write one Python function, `get_order(order_id)`, that returns a fixed dictionary for `TM-48213` and `None` otherwise.
2. Write its tool definition with a name, a description and a JSON Schema.
3. Send "Where is my order TM-48213?" to a model that supports tool calls, with the tool definition.
4. Print the tool call, run the function, append the result with the matching id and call the model again.
5. Print the whole message list and read it from top to bottom.

## Common mistakes

- Forgetting to append the assistant message with its tool calls before the tool results.
- Tool results without the matching `tool_call_id`.
- Running tool arguments without parsing and validating them.
- Assuming one tool call per reply.
- A loop with no step limit.

## Key terms

- **Agent loop**: call the model, run requested tools, append results, repeat until a final answer.
- **Tool definition**: a name, a description and a JSON Schema for the arguments.
- **Tool call**: the model's request to run a tool with given arguments.
- **Tool result**: your code's output for one tool call, sent back with the call's id.
