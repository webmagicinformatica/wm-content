# Lab: See an AI model use tools and safety settings in Google AI Studio

**Goal:** watch a Gemini model decide to use a tool (Google Search and code execution), compare its answers with and without the tool, and look at the safety settings that support responsible AI.

**Where and cost:** Google AI Studio (**aistudio.google.com**) in your browser, signed in with a personal Google account. The free tier is enough; no Google Cloud project or card is needed. About 30 minutes.

**Before you start**

- Use a personal Google account. Work or school accounts may have AI Studio turned off by an administrator.
- Don't paste personal or confidential information into the prompts. On the free tier, prompts may be used to improve Google's products.
- AI Studio's layout changes often. If a control has moved, look for it in the **run settings** panel beside the chat (it may be behind a settings icon on narrow screens).

## Ask a question that needs fresh facts, without tools

1. Open AI Studio and start a new chat (**Chat** or **Create new prompt**). In the model list, choose a fast Gemini model.
2. In the **Run settings** panel, find the **Tools** section and make sure **Grounding with Google Search** and **Code execution** are **off**.
3. Ask:

   ```text
   What are the three most important Google Cloud announcements from the last 7 days? Give dates.
   ```

4. Read the answer. The model may say it can't know recent events, or it may give older or invented items. Note which. A model on its own only knows what was in its training data.

## Let the model use Google Search

1. Turn **Grounding with Google Search** on.
2. Send the same question again in a new chat.
3. This time the answer should list **sources** (links or search suggestions) under the reply. Open one source and check that it supports a claim in the answer.

The model chose to search, read the results and then answered. Deciding to use a tool to reach a goal is the basic building block of an **agent**.

## Let the model run code

1. Start a new chat. Turn **Grounding with Google Search** off and **Code execution** on.
2. Ask:

   ```text
   A shop sells 1,250 items a day and sales grow 3% every month. Work out the daily sales for each of the next 12 months and give the total for the year. Show your calculation.
   ```

3. The reply should include a block of **code** (usually Python) that the model wrote and ran, followed by its **output**. Check one month's number yourself on a calculator.

Without the tool, a language model predicts digits as text and can make arithmetic mistakes. With it, the model writes a program and uses the exact result.

## Look at the safety settings

1. Open **Run settings** > **Advanced settings** > **Safety settings**.
2. Note the **categories** (harassment, hate speech, sexually explicit, dangerous content and, on some models, jailbreak) and the level for each. On current models the default is often **Off**, which leaves only Google's built-in protections that can't be turned off.
3. Read what **Block few**, **Block some** and **Block most** mean. Raising a level blocks more unsafe content but may also block some safe answers. A business app chooses these levels deliberately for its users.
4. Select **Get code** (or **Get SDK code**) at the top and look at how the tools and safety settings appear in the code a developer would ship.

## Write four lines

1. Why the grounded answer is more trustworthy than the first one, and what a business should still check.
2. How the code-execution reply makes the answer **explainable**: you can read exactly how the number was produced.
3. One customer-support task where an agent with tools (for example order lookup and refunds) would help, and one action it should never take without a human.
4. One responsible AI practice from the lesson that the safety settings support, and one they don't cover (for example fairness of decisions or human review).

## Check your work

You compared answers with no tools, with Google Search and with code execution, opened a source, checked a calculation, read the safety settings and wrote the four lines.

## Clean up

Nothing to delete. You can delete the chats from your AI Studio history if you don't want to keep them.

## Troubleshooting

- **No Tools section:** some models don't support every tool. Switch to another current Gemini model in the model list.
- **"Quota exceeded" or "rate limit":** the free tier limits requests per minute and per day. Wait a minute and try again, or continue the next day.
- **AI Studio isn't available:** it isn't offered in every country or for every account type. Read the AI Studio pages on grounding and code execution instead and write the four lines from them.
