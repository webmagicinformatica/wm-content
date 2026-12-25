# System prompts, temperature and cost: AI API basics

In a chat app you type a question and get an answer. When your own code calls a model through an API, you control much more: the standing instructions, how creative the answer may be, how long it can get, and how much it costs. Those few settings are the difference between a reply that drops neatly into your spreadsheet and one that rambles, changes every time and costs more than it should.

## What a request contains

Every request to a model API has the same parts, whichever provider you use:

| Part | What it does |
|---|---|
| **Model name** | Which model answers: a large model for hard tasks, a small fast model for simple ones |
| **System prompt** | Standing instructions, like a custom assistant's: role, rules, format |
| **Messages** | The conversation so far, as user and assistant (model) turns |
| **Settings** | Temperature, maximum output tokens and others |

In the Gemini Python SDK (`google-genai`), the system prompt is called `system_instruction` and the settings go in a `GenerateContentConfig`:

```python
from google import genai
from google.genai import types
from google.colab import userdata

client = genai.Client(api_key=userdata.get("GEMINI_API_KEY"))
MODEL = "gemini-3.8-flash"  # pick a current Flash model from the Google AI Studio model list

response = client.models.generate_content(
    model=MODEL,
    contents="Suggest a name for a small tea shop.",
    config=types.GenerateContentConfig(
        system_instruction="You are a branding assistant. Reply with one name only.",
        temperature=0.2,
        max_output_tokens=200,
        thinking_config=types.ThinkingConfig(thinking_level="low"),
    ),
)
print(response.text)
```

Model names change every few months, so keep the name in one variable and check the provider's current model list. Recent Gemini models think before they answer, and that thinking counts against `max_output_tokens`. Setting `thinking_level="low"` keeps the thinking short, so a 200-token cap still leaves room for the answer.

## The API has no memory

Each API call stands alone. The model does not remember your last request. To continue a conversation, your code sends the earlier messages again, every time:

```python
history = [
    types.Content(role="user", parts=[types.Part(text="My shop sells green tea.")]),
    types.Content(role="model", parts=[types.Part(text="Noted: a green tea shop.")]),
    types.Content(role="user", parts=[types.Part(text="Suggest a name for it.")]),
]
response = client.models.generate_content(model=MODEL, contents=history)
print(response.text)
```

This is why long chats cost more: every new question carries the whole conversation as input tokens.

## Temperature

**Temperature** controls how random the choice of words is.

- **Low** (around 0 to 0.3): more predictable answers. Use it for extraction, facts and classification.
- **Higher**: more varied answers. Use it for brainstorming names or ideas.

Send the same prompt three times at a high temperature and you may get three different answers; at 0 they will be very similar. Reasoning (thinking) models may fix temperature or ignore it, and some providers recommend leaving it at the default for their newest models, so check the model's documentation.

## Maximum output tokens

`max_output_tokens` caps how long the answer can be, which also caps the cost of the output. If the answer hits the cap, it is cut off, and the response reports a **stop reason** (Gemini calls it the **finish reason**), such as `MAX_TOKENS`, instead of a normal stop:

```python
print(response.candidates[0].finish_reason)
```

Always check it in code. A cut-off JSON reply, for example, will not parse. On thinking models, part of the limit can go to the model's thinking, so a very small limit can leave little or no visible answer.

## Cost and the usage block

You pay per token, in and out:

**cost = input tokens × input price + output tokens × output price**

Output tokens usually cost more than input tokens. The response tells you the counts:

```python
u = response.usage_metadata
thinking = u.thoughts_token_count or 0
output = (u.candidates_token_count or 0) + thinking  # thinking is billed as output
print("input:", u.prompt_token_count)
print("thinking:", thinking)
print("output, including thinking:", output)

price_in = 1.0   # made-up units per million input tokens
price_out = 4.0  # made-up units per million output tokens
cost = u.prompt_token_count / 1_000_000 * price_in + output / 1_000_000 * price_out
print("estimated cost in units:", cost)
```

On thinking models, the usage block reports thinking tokens separately (`thoughts_token_count`), and they are billed as output, so add them to the output count. Prices and free-tier limits change, so read them from the provider's current pricing page instead of remembering numbers.

## Worked example: estimating a job

Suppose, with made-up numbers, input costs 1 unit per million tokens and output costs 4 units. One call uses 2,000 input tokens and 500 output tokens, thinking included: 2,000 × 1 / 1,000,000 + 500 × 4 / 1,000,000 = 0.004 units. If you run it for 10,000 invoices, that is about 40 units. Replace the made-up prices with the real ones from the pricing page, and you have an estimate before you spend anything.

## Try it

1. In your Colab notebook, with `GEMINI_API_KEY` in Colab Secrets, run the first request above.
2. Change the system instruction to "Reply in exactly five words" and run it again.
3. Run the same prompt three times at temperature 0, then three times at 1.5, and compare.
4. Set `max_output_tokens` to a small number, run it, and print the finish reason.
5. Print the usage counts and estimate the cost with the formula.
6. Clean up: nothing to clean up. Keep the notebook and the secret for later.

## Common mistakes

- Expecting the API to remember the last call.
- Using a high temperature for extraction, then wondering why the fields change.
- Not checking the finish reason, so a cut-off answer goes unnoticed.
- Quoting prices from memory instead of the current pricing page.

## Key terms

- **System prompt**: standing instructions sent with every request (`system_instruction` in Gemini).
- **Messages**: the user and model turns your code sends.
- **Temperature**: how varied the answers are.
- **Max output tokens**: the cap on the answer's length.
- **Finish reason**: why the model stopped, for example `MAX_TOKENS`.
- **Usage**: the token counts in the response, used to work out cost.
