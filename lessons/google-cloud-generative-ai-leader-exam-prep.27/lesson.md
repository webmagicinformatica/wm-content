# Sampling parameters: tokens, temperature, top-p, safety settings and output length

A bank's team uses the same Gemini model for two jobs, with the same settings. One job extracts the applicant's name, amount and term from loan forms. The other writes slogans for a savings campaign. The extraction job gives slightly different answers each time it reads the same form, and the slogans all sound alike. The model is fine. The **settings** are wrong for each job.

When a model writes, it picks one **token** at a time. A **token** is a small piece of text, roughly a word or part of a word. For each next token, the model has a list of candidates, each with a probability. **Sampling parameters** control how it chooses from that list, and how much it writes.

## Token count

**Token count** is the number of tokens in a request: your **input** (instructions, documents, the question) and the model's **output**.

- It is **what you pay for**: pricing is usually per token, often with different rates for input and output. Check the current pricing page.
- It **fills the context window**, the maximum amount of text the model can consider at once. A long document plus a long answer uses more of it. A long document plus a long answer uses more of it.

Business meaning: shorter prompts and shorter answers cost less and return faster.

## Temperature

**Temperature** controls how adventurous the model is when it picks the next token.

- **Low temperature**: it sticks to the most likely tokens. Answers are **focused and repeatable**. Use it for **extraction, classification and policy answers**, where the same input should give the same output.
- **High temperature**: it is more willing to pick less likely tokens. Answers are **varied and creative**. Use it for **slogans, ideas and brainstorming**.

The bank should use a low temperature for the loan forms and a higher one for the slogans.

## Top-p (nucleus sampling)

**Top-p**, also called **nucleus sampling**, limits the choice to the most likely tokens whose probabilities **add up to p**.

- With a **low top-p**, only a few top candidates are allowed: output is **more focused**.
- With a **high top-p**, more candidates are allowed: output is **more varied**.

Example: if the next word could be "save" (50%), "grow" (30%) or "invest" (15%), a top-p of 0.8 keeps only "save" and "grow". Temperature and top-p both affect variety. Usually you adjust one of them, not both at once.

## Safety settings

**Safety settings** set **thresholds for blocking** content in harmful categories, such as harassment, hate speech, sexually explicit content and dangerous content. A stricter threshold blocks more, including some borderline content; a looser one blocks less. A children's learning app needs strict thresholds; a tool for content moderators who must review harmful text may need different ones. Defaults and options vary by model and platform, so check the documentation.

## Output length

**Output length**, often set as **maximum output tokens**, caps how long the answer can be.

- It **controls cost and time**.
- **Too low cuts answers off**, sometimes mid-sentence. If answers stop suddenly, check this setting first.

To get short answers, it is better to ask for them in the prompt ("in two sentences") and use the cap as a safety limit.

## Choosing settings for a use case

| Use case | Temperature | Top-p | Output length |
|---|---|---|---|
| Extracting fields from forms | Low | Low | Short |
| Answering from a policy | Low | Low to medium | Medium |
| Drafting a customer email | Medium | Medium | Medium |
| Slogans and ideas | High | High | Short to medium |

Good practice:

- **Change one setting at a time and test** on the same set of inputs, so you know what caused the change.
- **Check the model's documentation.** Some newer reasoning models handle some settings, such as temperature, differently, and may recommend keeping the defaults.

## A worked example

The bank's team sets the loan-form job to a low temperature, a low top-p and a short output length, and asks for the fields as a fixed list. The same form now gives the same answer each time. For the slogans, they raise the temperature, ask for ten options and keep a medium output length. The ideas become varied, and a marketing manager picks the best.

## Try it

1. Open Google AI Studio at aistudio.google.com with a personal account.
2. Find the run settings panel (the layout changes, so look for temperature and output length there).
3. Set temperature low and ask three times: "Give one slogan for a savings account." Then set it high and ask three times. Compare.
4. Set a very low output length and ask for a paragraph. See it cut off.
5. Look at the safety settings to see the categories. Clean up: delete the prompts if you don't want to keep them.

## Exam tips

- **Low temperature**: focused, repeatable (extraction, classification); **high**: varied, creative.
- **Top-p** keeps only the most likely tokens whose probabilities add up to p; lower is more focused.
- **Output length** caps size and cost; too low cuts answers off.
- **Safety settings** are thresholds for blocking harmful categories. **Token count** drives cost and context use.

## Key terms

- **Token**: a small piece of text, roughly a word or part of a word.
- **Temperature**: how random the choice of next token is.
- **Top-p (nucleus sampling)**: choosing only from the smallest set of tokens whose probabilities add up to p.
- **Safety settings**: thresholds for blocking harmful content categories.
- **Maximum output tokens**: the cap on the length of a response.
