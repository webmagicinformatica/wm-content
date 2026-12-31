# Lab: Make API calls with a system prompt, temperature and a token limit

## Goal

You will send prompts to a Gemini model from Python and control the answer with the main settings of any AI API: a system instruction, the temperature and a maximum output length. Then you will read the token counts from the response and turn them into a cost estimate.

## Where and cost

- **Where:** your `ai-beginners` notebook in Google Colab.
- **Time:** about 15 minutes.
- **Cost:** nothing. You use the free tier of the Gemini API, which has rate limits. If you see an error with `429` or `RESOURCE_EXHAUSTED`, you sent too many requests too quickly: wait a minute and run the cell again.
- **Privacy:** Google may use free-tier prompts to improve its products, so use only made-up data.

## Before you start

Continue in your `ai-beginners` notebook from the previous lab, with `GEMINI_API_KEY` in Colab Secrets and notebook access on. If Colab has disconnected, that's fine: the cells below read the key again.

## 1. Install the package and send a first prompt

1. Add a code cell and run it. It installs (or updates) Google's Python package for the Gemini API, `google-genai`. The `%pip` at the start tells Colab to install the package into the notebook rather than run Python code.

```python
%pip install -q -U google-genai
```

It finishes after a few seconds with little or no output.

2. Add a cell for the setup. Every later cell in this lab, and in the next labs, uses `client` and `MODEL` from here.

```python
from google import genai
from google.genai import types
from google.colab import userdata

MODEL = "gemini-3.8-flash"  # a fast, low-cost Gemini model; change it here only

client = genai.Client(api_key=userdata.get("GEMINI_API_KEY"))

response = client.models.generate_content(
    model=MODEL,
    contents="In one sentence, what is an API?",
)
print(response.text)
```

You should see one sentence explaining what an API is.

Model names change over time. If you get an error that the model is not found, open Google AI Studio, look at the model list for a current **Flash** model, and put its id in `MODEL`. Nothing else needs to change.

## 2. Add a system instruction and compare temperatures

A **system instruction** is the standing instruction the model follows for every message, like the instructions of a custom assistant. **Temperature** controls how random the wording is: 0 gives the most predictable answer, higher values give more varied answers.

Google has retired this setting on its newest models: Gemini 3.5 and later, including Gemini Helium, Neon and Carbon, ignore it, and later releases may reject it. So this one cell uses an older model that still follows it, `gemini-3.1-flash-lite`. Google may shut that model down from 7 May 2027; if you get a "not found" error, read this part and move on.

Recent Gemini models think before they answer, and that thinking counts as output tokens. The cells below set `thinking_level="low"` so answers come back quickly and use fewer tokens.

Add this cell and run it:

```python
SYSTEM = (
    "You are the friendly assistant of Northwind Leaf, a small tea company. "
    "Answer in at most two sentences."
)
PROMPT = "Suggest a name for our new winter tea blend and say why in a few words."

TEMP_MODEL = "gemini-3.1-flash-lite"  # an older model that still uses temperature

for temp in [0, 1.5]:
    print(f"--- temperature {temp} ---")
    for attempt in [1, 2]:
        r = client.models.generate_content(
            model=TEMP_MODEL,
            contents=PROMPT,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM,
                temperature=temp,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            ),
        )
        print(f"{attempt}: {r.text}")
```

The cell sends four requests: two at temperature 0 and two at 1.5. Compare them:

- At **0**, the two answers are usually the same or almost the same.
- At **1.5**, the two answers usually differ in the name and the wording.
- Both follow the system instruction: they speak for Northwind Leaf and stay within two sentences.

In real projects, keep the default temperature on older models (Google recommends this) and leave it out on newer ones; steer the style with the system instruction and the prompt instead.

## 3. Cut an answer off with a token limit

A **token** is a small piece of text, often part of a word. `max_output_tokens` caps how many tokens the model may produce, which also caps the cost. Add this cell:

```python
short = client.models.generate_content(
    model=MODEL,
    contents="Explain step by step how to brew a good cup of green tea.",
    config=types.GenerateContentConfig(
        max_output_tokens=200,
        thinking_config=types.ThinkingConfig(thinking_level="low"),
    ),
)
print(short.text or "(no answer text: the limit was used up before the answer started)")
print("Finish reason:", short.candidates[0].finish_reason)
```

You should see the start of the instructions, stopping in the middle of a sentence, and `Finish reason: FinishReason.MAX_TOKENS`. That finish reason is how your code knows an answer was cut off. A complete answer shows `FinishReason.STOP`.

If you see the "no answer text" line, the model's thinking used the whole limit. Change `200` to `400` and run the cell again.

## 4. Read the token counts and estimate the cost

Every response carries a usage block with the token counts. Add this cell:

```python
# Illustrative prices in US dollars per million tokens, for practice only.
# Check Google's current pricing page for real prices.
INPUT_PRICE_PER_MILLION = 0.50
OUTPUT_PRICE_PER_MILLION = 3.00

usage = short.usage_metadata
input_tokens = usage.prompt_token_count or 0
answer_tokens = usage.candidates_token_count or 0
thinking_tokens = usage.thoughts_token_count or 0
output_tokens = answer_tokens + thinking_tokens  # thinking is billed as output

cost = (input_tokens * INPUT_PRICE_PER_MILLION
        + output_tokens * OUTPUT_PRICE_PER_MILLION) / 1_000_000

print("Input tokens:   ", input_tokens)
print("Answer tokens:  ", answer_tokens)
print("Thinking tokens:", thinking_tokens)
print(f"Estimated cost of this call: ${cost:.6f}")
print(f"Estimated cost of 10,000 calls like it: ${cost * 10_000:.2f}")
```

You should see a small number of input tokens (your short prompt), a larger number of output tokens, and a cost of a fraction of a cent for one call. Output tokens cost more than input tokens, so long answers and heavy thinking drive the cost.

Finally, add a text cell under these cells and write two lines in your own words: what temperature changed, and what the finish reason told you.

## Check your work

- The notebook shows answers at temperature 0 and 1.5 for the same prompt.
- It shows a cut-off answer with the finish reason `MAX_TOKENS`.
- It shows the input and output token counts and a cost estimate based on the illustrative prices.
- No cell contains your API key: it is read from Colab Secrets.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. Nothing else was created.
