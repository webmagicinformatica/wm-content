# Structured output and tool calling from Python

You asked a model to triage an incident, and it replied with three friendly paragraphs. Your script needed a severity, a likely cause and a list of services, so it could page the right team. Free text is fine for people and awkward for programs. Two features close that gap: **structured output**, which is a form with boxes instead of a blank page, and **tool calling**, where the model asks your code to fetch something from a cabinet it can't reach.

## Why free text breaks automation

Parsing prose with string searches or regular expressions works until the model words things slightly differently. Automation needs **fields**: `severity`, `likely_cause`, `services`. And it needs to know when the reply doesn't have them.

## Structured output

With structured output, you send a **JSON Schema** along with the request, and the provider constrains the reply to match it. You rarely write the schema by hand: a **Pydantic model** describes the fields, and the SDK turns it into a schema and parses the reply back into the model.

With the Anthropic SDK, `client.messages.parse()` takes the model class as `output_format`:

```python
from typing import Literal
from pydantic import BaseModel

class Triage(BaseModel):
    severity: Literal["low", "medium", "high"]
    likely_cause: str
    services: list[str]

response = client.messages.parse(
    model=os.environ["MODEL"], max_tokens=1024,
    messages=[{"role": "user", "content": f"Triage this log:\n{log_text}"}],
    output_format=Triage,
)

if response.stop_reason != "end_turn":
    raise RuntimeError(f"no usable output: {response.stop_reason}")
triage = response.parsed_output        # a validated Triage object
```

The OpenAI SDK has the same idea in its Responses API: `client.responses.parse(model=..., input=..., text_format=Triage)` and then `response.output_parsed`.

## Always validate, and handle failure

Structured output makes a matching reply very likely, not guaranteed. A reply can be cut off by the token cap, refused, or (if you build the request yourself) simply not match. So:

- check the **stop reason** before using the result;
- validate with Pydantic (`Triage.model_validate_json(text)`) whenever you parse JSON yourself, and catch `ValidationError`;
- decide what happens on failure: retry once, fall back to a simpler path, or report the problem clearly. Never pass half-checked data on to the next step.

`Literal["low", "medium", "high"]` matters here: a reply of `"urgent"` fails validation instead of silently creating a fourth severity your paging rules don't know.

## Tool calling

Sometimes the model needs facts it doesn't have: the current disk usage of a host, the last deployment, a ticket's status. With **tool calling** (also called function calling), you describe functions the model may ask for:

```python
TOOLS = [{
    "name": "disk_usage",
    "description": "Return the disk usage of one host. Read-only.",
    "input_schema": {"type": "object", "properties": {"host": {"type": "string"}},
                     "required": ["host"], "additionalProperties": False},
}]
FUNCTIONS = {"disk_usage": disk_usage}     # your real Python function
```

The model never runs anything itself. The loop goes:

1. You send the question and the tool descriptions.
2. The model replies with a **tool call**: a tool name and arguments, with stop reason `tool_use`.
3. **Your code** runs the matching function and sends the result back as a `tool_result`.
4. Repeat until the model gives a final answer.

```python
messages = [{"role": "user", "content": "Is web-01 running out of disk?"}]
for turn in range(5):                               # a hard limit on turns
    response = client.messages.create(model=os.environ["MODEL"], max_tokens=1024,
                                      tools=TOOLS, messages=messages)
    if response.stop_reason != "tool_use":
        break
    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            output = FUNCTIONS[block.name](**block.input)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
    messages.append({"role": "user", "content": results})
else:
    raise RuntimeError("too many tool turns")
```

The `for ... else` runs the `else` only if the loop never hit `break`, so a model that keeps calling tools can't loop forever. The Anthropic SDK also offers a beta **tool runner** that drives this loop for you; the OpenAI Responses API uses the same pattern with `function_call` output items and `function_call_output` replies.

## Keep tools narrow and safe

- Start with **read-only** tools. A tool that changes something (restarts a service, deletes a file) should ask a person to confirm first.
- Give each tool **one narrow job** and a clear description; the model chooses tools from the descriptions.
- Look up the function by name in an **allowlist** (the `FUNCTIONS` dict), and validate the arguments as you would any outside input.
- **Never** pass model output to a shell, `eval` or a database query as code. Text the model read (a log line, a web page) may contain instructions written by someone else.

## MCP: tools for many AI apps

The **Model Context Protocol** (MCP) is an open standard for packaging tools (and data) so many AI applications can use them: desktop assistants, coding tools and your own agents. The Python MCP SDK builds a server in a few lines:

```python
from mcp.server import MCPServer

server = MCPServer("disk-tools")

@server.tool()
def disk_usage(host: str) -> str:
    """Return the disk usage of a host as a percentage."""
    return f"{host}: 97%"

if __name__ == "__main__":
    server.run()
```

Install it with `uv add mcp`. The same narrow, read-first rules apply.

## Try it

1. Write the `Triage` model and print `Triage.model_json_schema()`.
2. Validate a good reply and a bad one (`"severity": "urgent"`) with `Triage.model_validate_json(...)` and read the error.
3. If you have an API key and a model ID from the provider's current list, run the `parse()` example on a short log line.
4. Write a read-only `disk_usage(host)` function and run the tool loop, printing each tool call.
5. Clean up: unset the API key variable when you finish.

## Common mistakes

- Parsing prose with regular expressions instead of asking for a schema.
- Trusting structured output without checking the stop reason or validating.
- A tool loop with no turn limit.
- Tools that change production without a human confirming.
- Building a shell command from model output.

## Key terms

- **Structured output**: a reply constrained to a JSON Schema you provide.
- **JSON Schema**: a JSON description of the fields and types data must have.
- **Tool calling**: the model asking your code to run a described function.
- **Tool result**: the output your code sends back after running a tool.
- **Allowlist**: an explicit list of the only functions that may run.
- **MCP**: the Model Context Protocol, a standard way to offer tools to AI applications.
