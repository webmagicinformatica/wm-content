# Lab: Compare models and settings in the Foundry playground

**Goal:** see for yourself how a model card, max output tokens, reasoning effort and temperature change what a model does, and use the catalog filters to find an image model and an embeddings model.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (ai.azure.com) in your browser. About 15 minutes. You pay only for the tokens you use on Global Standard deployments, which is a few cents for this lab. You create one extra deployment (Mistral-Large-3) and delete it at the end.

**Before you start:** continue in the Foundry project and the gpt-5.4-mini deployment you created in the lab on creating a Microsoft Foundry project. If you used another gpt-5 or later model, use your own deployment name wherever this lab says gpt-5.4-mini. Keep a notes file or a sheet of paper open with this table:

| Test | Setting A | Setting B | What changed |
|---|---|---|---|
| Max output tokens | | | |
| Reasoning effort | low | high | |
| Temperature (Mistral-Large-3) | 0 | 1 | |

Portal labels change from time to time. If a name below doesn't match exactly, look for the item with the same meaning.

## 1. Read your deployment and its model card

1. Go to https://ai.azure.com, sign in, and open your project (check the project name at the top left).
2. Select **Build**, then the **Models** tab. Select your **gpt-5.4-mini** deployment.
3. On the deployment details, note the **Deployment type** (expect **Global Standard**), the **Model version** and the **Tokens per minute** rate limit.
4. Open the model card: select **Discover** (or **Catalog**) in the top navigation, open the **Models** tab, search for `gpt-5.4-mini` and select it.
5. On the card, write down the **context window**, the **inputs** it accepts (expect text and image) and the **deployment types** it lists. Notice that it is described as a reasoning model.

## 2. Shorten the answer with max output tokens

1. Go back to **Build** > **Models**, select your gpt-5.4-mini deployment and choose **Open in playground**.
2. In the **Instructions** box, type:
   `You are a patient teacher who explains technology to beginners.`
3. Ask: `Explain how a computer turns a program into actions, step by step.` Note the length of the answer.
4. Open the model settings (the parameters or settings panel beside the chat) and find **Max output tokens** (it may be labelled **Max tokens** or **Max response**). Lower it to a small value such as `600`.
5. Select **New chat** so the history is cleared, and ask the same question. The answer is shorter or stops early. On a reasoning model the limit also covers hidden reasoning tokens, so a very low value can leave an empty answer: if that happens, raise it a little.
6. Write the result in your table, then set the value back to its default.

## 3. Compare two reasoning effort settings

1. In the same settings panel, find **Reasoning effort** and set it to **low**.
2. Select **New chat** and ask this multi-step question:
   `A shop sells pens in packs of 3 for $2 and packs of 5 for $3. What is the cheapest way to buy exactly 23 pens, and what does it cost?`
3. Note roughly how long the answer took and whether it is right. The correct answer is 4 packs of 5 and 1 pack of 3, for $14.
4. Set **Reasoning effort** to **high**, select **New chat**, and ask the same question.
5. Compare: high effort usually takes longer and explains more steps; both may be right on a puzzle this size. Write it down, then set the effort back to **low**.

Notice that this playground shows no temperature slider for gpt-5.4-mini: reasoning models don't accept temperature or top_p.

## 4. Compare temperatures on a non-reasoning model

This step creates a second deployment. It costs only the tokens you send.

1. Select **Build** > **Models** > **Deploy model** > **Deploy base model**.
2. Search for `Mistral-Large-3`, select it and choose **Confirm** (or **Deploy**), then **Customize** if offered.
3. Set **Deployment type** to **Global Standard** and keep the deployment name `Mistral-Large-3`. Select **Deploy**.
   If Mistral-Large-3 isn't offered in your region or subscription, pick another chat model whose card does not say reasoning (for example `grok-4-1-fast-non-reasoning`), and use its name below. OpenAI's gpt-4.1 models and the older gpt-4o versions can't be deployed by new subscriptions.
4. When the playground opens, set **Instructions** to:
   `You write short marketing copy.`
5. In the settings, set **Temperature** to `0`. Leave **Top P** as it is: change one, not both.
6. Ask: `Write a one-sentence slogan for a vintage computer museum.` Select **New chat** and ask again, three times in all. The answers should be the same or almost the same.
7. Set **Temperature** to `1` and repeat the three runs. The slogans should now vary.
8. Record both results in your table.

## 5. Find an image model and an embeddings model

1. Select **Discover** (or **Catalog**) > **Models**.
2. In the filters, set **Inference tasks** to **Text to image**. Write down the name of one model, for example a gpt-image or MAI-Image model.
3. Clear the filter and set **Inference tasks** to **Embeddings**. Write down one model, for example `text-embedding-3-small`.
4. Don't deploy either model now.

## Check your work

You are done when you have:

- notes on the gpt-5.4-mini model card: context window, inputs and deployment type;
- a comparison of a normal and a lowered max output tokens answer;
- a comparison of **low** and **high** reasoning effort on the pen question, with time and answer;
- a comparison of temperature **0** and **1** on the slogan prompt with Mistral-Large-3;
- the names of one text-to-image model and one embeddings model from the catalog.

## Clean up

1. Select **Build** > **Models**, select the **Mistral-Large-3** deployment and choose **Delete**, then confirm.
2. Keep the **gpt-5.4-mini** deployment and the project: the next labs use them. A Global Standard deployment with no traffic costs nothing.
