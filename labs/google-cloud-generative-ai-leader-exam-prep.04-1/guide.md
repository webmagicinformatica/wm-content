# Lab: Compare Gemini models in Google AI Studio

**Goal:** run the same prompt on a fast, low-cost Gemini model and on a larger Gemini model, compare quality, speed and token use, try an image as input, and choose a model for two business use cases.

**Where and cost:** Google AI Studio at aistudio.google.com in your browser, signed in with a personal Google account. Free to use within its free limits; you do not need a Google Cloud project or billing for this lab. About 20 minutes. Free access and limits depend on your country and change over time.

**Before you start:**

- Choose a short public article of 300 to 600 words, such as a public company press release or a news article. Copy its text.
- Choose one image: a public chart (for example from a government statistics page) or a photo you took yourself of an everyday object. Do not use images of people who have not agreed, or anything confidential.
- Open a note or a Google Doc for your comparison table.

AI Studio's layout changes often. The steps describe each control by what it does; look for the nearest match if a name differs.

## Open a new prompt

1. Go to aistudio.google.com and sign in. Accept the terms if you are asked.
2. Start a new chat prompt: select **Create new prompt** or **New chat**, usually near the top of the left menu.
3. Find the **run settings** panel, usually on the right. It holds the **model picker** and settings such as temperature. If it is hidden, look for a settings or tune icon to open it.

## Run the prompt on a fast, low-cost model

1. Open the model picker. Each model has a short description; choose one described as fast and low-cost (lower latency, high volume). Model names and versions change often, so go by the description.
2. Write down the exact model name the picker shows.
3. Paste this prompt, with your article at the end:

   ```text
   Summarise the article below in three bullet points for a busy executive. Each bullet must be one sentence. End with one sentence on why it matters to a business.

   [paste the article here]
   ```

4. Select **Run** (or press Ctrl+Enter, or Cmd+Enter on a Mac).
5. Record in your note:
   - **Quality**: are the bullets accurate and useful? Compare one bullet with the article.
   - **Speed**: roughly how many seconds until the answer finished.
   - **Tokens**: the token count AI Studio shows. It usually appears near the prompt box or next to the response; some layouts show input and output tokens separately.

## Run the same prompt on a larger model

1. Keep the same prompt. In the model picker, choose a larger Gemini model that you can use for free, one described as more capable or better for complex reasoning (for example **Gemini Helium**). Some of the largest models, such as Gemini Neon and Carbon, need a paid Google AI plan or paid API billing: don't upgrade for this lab. Write down the model's name.
2. Run the prompt again. If AI Studio asks whether to keep or rerun the earlier answer, rerun it, or start a new prompt and paste the same text.
3. Record quality, speed and tokens in the same way.
4. Compare. Typical results: the larger model may be a little more precise or insightful and may take longer; the fast model may be good enough for a simple summary. The input token count should be similar for both, because the prompt is the same.

## Add an image (multimodal input)

1. Start a new prompt, or continue in the same chat.
2. Use the **insert** or **+** button next to the prompt box to upload your image.
3. Ask a question about it, for example for a chart: `What is the main trend in this chart, and what is one thing it does not show?` For a photo: `Describe this object for an online shop listing in two sentences.`
4. Run it. Check the answer against the image yourself. If it misreads a number or a label, note it.

## Make your choice

1. In your note, build this table and fill it in:

   | | Fast, low-cost model | Larger model |
   |---|---|---|
   | Model name shown | | |
   | Summary quality (1 to 5) | | |
   | Time to answer (seconds) | | |
   | Token count shown | | |

2. Below it, write which model you would choose, and why, for:
   - **a high-volume support summary** (thousands of short ticket summaries a day): usually the fast, low-cost model, because cost and speed matter at volume and the task is simple;
   - **a board briefing** (a few documents a month, high stakes): often the larger model, because quality matters more than cost per request.
3. Your answers may differ if your results showed something else. Give your reason in one sentence each.

## Check your work

Your table compares two Gemini models on quality, speed and tokens, you have an answered question about an image, and you have made a choice for the high-volume support summary and the board briefing.

## Clean up

Nothing to delete. AI Studio keeps prompts in your Google Drive (in a folder for AI Studio); delete them there if you don't want them.
