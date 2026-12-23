# Configuration parameters: instructions, max output tokens, temperature, top_p and reasoning effort

You ask a model the same question twice and get two different answers. A colleague's copy of the app writes long essays where yours writes two lines. Someone else's call fails with an error about `temperature` that yours never shows. Usually the model is the same and the **configuration parameters** are different. These are the settings you send with each request. They control behaviour, length, randomness and how hard the model thinks.

## The main parameters

| Parameter | What it controls | Typical use |
|---|---|---|
| Instructions (system prompt) | Role, tone, scope and limits for every turn | "Answer only about our products, in plain English" |
| Max output tokens | The most tokens the model may generate in one response | Keep answers short and cost predictable |
| Temperature | Randomness when picking the next token | Low for facts, higher for creative text |
| Top_p | Which share of likely tokens the model picks from | An alternative to temperature |
| Reasoning effort | How much a reasoning model thinks before answering | Low for simple tasks, high for hard ones |

## Instructions

**Instructions**, often called the **system prompt**, are sent with every request and apply to every turn. Use them for the model's role, tone, format and what it should refuse. The user's message, the **input**, is the task for this turn.

## Max output tokens

**Max output tokens** caps how many tokens the model can generate. In the Responses API the parameter is `max_output_tokens`. A lower cap means shorter answers and a lower maximum cost per call, because output tokens are billed. If the cap is reached, the answer simply stops, possibly mid-sentence. On a reasoning model the cap also covers its hidden reasoning tokens, so a cap that is too low can leave little or no visible answer.

## Temperature and top_p

When a model picks the next token, it has a list of likely candidates with probabilities.

- **Temperature** changes how adventurous the pick is. Near **0**, it almost always takes the most likely token, so answers are focused and repeatable. Higher values (for example **1**) make less likely tokens more common, so answers are more varied and creative.
- **Top_p** (nucleus sampling) limits the pick to the smallest set of tokens whose probabilities add up to p. A top_p of 0.1 means only the top 10% of probability is considered.

Change **one of them, not both**, so you can tell which change made the difference.

## Reasoning effort

**Reasoning models** think in hidden reasoning tokens before they answer. **Reasoning effort** sets how much: `none`, `low`, `medium` or `high`, and on some newer models `xhigh`. More effort usually means better answers to multi-step problems, but slower responses and more billed output tokens. Simple requests rarely need more than `low`: start low and raise it only when the answers aren't good enough.

## Which models accept which settings

This is the trap that catches many people. **Reasoning models**, such as gpt-5.4-mini, **reject temperature and top_p**: a request that sends them fails with an error. You steer a reasoning model with **reasoning effort** instead, and with **verbosity** (`low`, `medium` or `high`), which nudges how long the visible answer is. **Non-reasoning models**, such as gpt-4.1-mini, accept temperature and top_p but have no reasoning effort. Check the model card if you are not sure which kind you have, and check the parameters whenever you switch an app from one kind of model to the other.

## Where to set them

- **In the Foundry playground**: the model's settings panel shows the parameters that model supports, next to the instructions box. For a reasoning model you see a reasoning effort setting instead of temperature. Labels can change, so look for the names above.
- **In code**: the same names appear as arguments, as below.

## Worked example

A bike shop's assistant uses a reasoning model deployment. The code uses the Responses API through an OpenAI client from the Foundry SDK:

```python
response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="You are a helpful assistant for a bike shop. Answer in at most three sentences.",
    input="Suggest a name for a weekend cycling club.",
    max_output_tokens=800,
    reasoning={"effort": "low"},
)
print(response.output_text)
```

- `instructions` sets the role and the length rule for every turn.
- `max_output_tokens=800` caps the cost and leaves room for the reasoning tokens.
- `reasoning={"effort": "low"}` keeps a simple creative task fast and cheap.
- There is no `temperature`: this model would reject it. To vary creativity on a non-reasoning model such as gpt-4.1-mini, you would remove `reasoning` and add, for example, `temperature=1.0`.

## Try it

1. In the Foundry portal (ai.azure.com), open the playground for a model you have deployed.
2. Write short instructions, then lower the maximum output tokens and ask for a long explanation. Watch the answer get cut short.
3. If it is a reasoning model, try `low` and `high` reasoning effort on a multi-step puzzle and compare time and answer.
4. If you have a non-reasoning model, ask for a product slogan at temperature 0 three times, then at 1 three times, and compare how much the answers vary.
5. Clean up: settings changes create nothing. Delete any extra deployment you made only for this.

## Exam tips

- "Shorter answers and a cap on cost per call" points to **max output tokens**.
- "Consistent, factual answers" points to a **low temperature**; "more creative and varied" to a higher one.
- On a **reasoning model**, adjust **reasoning effort**, not temperature or top_p.
- **Instructions** (the system prompt) apply to every turn; the user input is the task for one turn.

## Key terms

- **Configuration parameters**: settings sent with a request that shape the model's output.
- **Max output tokens**: the limit on how many tokens a response can contain.
- **Temperature**: a setting that controls how random the choice of the next token is.
- **Top_p**: a setting that limits the choice of the next token to the most likely ones.
- **Reasoning effort**: a setting on reasoning models that controls how much they think before answering.
- **Verbosity**: a setting on newer models that nudges how long the visible answer is.
