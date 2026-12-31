# Lab: Grounding and temperature in Google AI Studio

**Goal:** see how Grounding with Google Search changes an answer about current events, how temperature changes the variety of answers, and how the output length setting cuts answers off, then choose settings for two business use cases.

**Where and cost:** Google AI Studio at aistudio.google.com in your browser, signed in with a personal Google account. Free within its free limits; no Google Cloud project is needed. About 20 minutes. Free access and grounding availability depend on your country and change over time.

**Before you start:**

- Open a note or a Google Doc to record results.
- Pick a recent public event or a current public fact, such as this week's main business news story, a recent product launch or the result of a recent sports match.
- AI Studio's layout changes often. The **run settings** panel (usually on the right) holds the model, temperature, tools such as grounding, and advanced settings such as output length. If a control has moved, look for it there.

## Ask without grounding

1. Start a new chat prompt. In the run settings panel, check that **Grounding with Google Search** is **off** (in the tools section).
2. Ask: `What is the latest news about [your event]? Include the date of the most recent information you have.`
3. Note the answer and any date it gives. The model may say its information may be out of date, give an older answer, or guess. This is the **knowledge cutoff** at work.

## Ask again with grounding

1. In the run settings panel, turn **Grounding with Google Search** **on**.
2. Ask the same question again, in a new prompt or the same chat.
3. Look for the sources. They usually appear under the answer as links or as search suggestions.
4. Open at least one source and check that it supports a sentence in the answer, and that its date is recent.
5. In your note, write the main difference between the two answers in one or two lines.

## Compare low and high temperature

1. Turn grounding **off** again for this part, so the search results don't affect the comparison.
2. Google is retiring this setting: Gemini 3.5 and later models, including Helium, Neon and Carbon, ignore it. In the model picker, choose an older model that still uses it, such as **Gemini 3.1 Flash-Lite** (due to shut down in May 2027). Then find the **Temperature** slider in the run settings panel. If there is none, that model doesn't use temperature; read this part and move on. Set it low, for example **0** or the lowest value offered.
3. Ask: `Write a one-line slogan for a made-up reusable water bottle brand called AquaLoop.` Run it three times (start a new prompt each time, or use the rerun option).
4. Write down the three slogans.
5. Set temperature high, near the top of the range, and run the same prompt three more times. Write down those slogans.
6. Compare. Low temperature usually gives very similar or identical slogans; high temperature gives more varied ones. With newer models you get variety or consistency from the prompt instead (for example, ask for ten different ideas, or give a fixed format). The exam still expects you to know what temperature does.

## See the output length cut-off

1. Open the advanced settings in the run settings panel and find **Output length** (also called maximum output tokens). Note its current value so you can restore it.
2. Set it very low, for example **20**.
3. Ask: `Explain in one paragraph why companies use grounding for gen AI assistants.`
4. The answer should stop early, often mid-sentence. Some layouts also show a note that the response hit the token limit. If the reply is empty, the model may have used its output budget on thinking: set the thinking level to low in the run settings, or choose a smaller, faster model, and try again.
5. Set the output length back to the value you noted.

## Choose settings for two use cases

In your note, write a short recommendation for each:

| Setting | Policy answer bot | Marketing brainstorm |
|---|---|---|
| Grounding | | |
| Temperature | | |
| Output length | | |
| Why | | |

A sound answer usually looks like this:

- **Policy answer bot**: grounded in the company's own policy documents (on Google Cloud, for example with Agent Search; in this lab, Google Search grounding only shows the idea); **low** temperature for focused, repeatable answers; a **medium** output length so answers are complete but not padded.
- **Marketing brainstorm**: grounding only if ideas must reflect current public trends; **high** temperature for variety; a short to medium output length, with the number of ideas asked for in the prompt.

## Check your work

You have an ungrounded and a grounded answer with sources, two sets of slogans at different temperatures and your recommended settings for two use cases.

## Clean up

Nothing to delete. Turn grounding off again if you don't want it on by default, and check that output length is back to its normal value. Delete saved prompts from your Google Drive if you don't want them.
