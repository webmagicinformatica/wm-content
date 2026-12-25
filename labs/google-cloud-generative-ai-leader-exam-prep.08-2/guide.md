# Lab: Watch the agent loop: function calling in Google AI Studio

**Goal:** give a Gemini model a tool it can ask for, play the part of the tool yourself, and see each step of the reasoning loop: the model decides, calls a tool, reads the result and answers.

**Where and cost:** Google AI Studio (**aistudio.google.com**) in your browser, signed in with a personal Google account. The free tier is enough; no Google Cloud project or card is needed. About 25 minutes.

**Before you start:**

- Use a personal Google account. Work or school accounts may have AI Studio turned off.
- Use only made-up data: the order numbers below are invented.
- AI Studio's layout changes often. The tools are in the **Run settings** panel beside the chat (behind a settings icon on narrow screens).

## Describe a tool to the model

1. Start a new chat and choose a fast Gemini model.
2. In **Run settings** > **Tools**, turn on **Function calling** and select **Edit** next to it.
3. Replace the contents with this function declaration and select **Save**:

   ```json
   [
     {
       "name": "get_order_status",
       "description": "Looks up the delivery status of a customer's order by order number.",
       "parameters": {
         "type": "object",
         "properties": {
           "order_id": {"type": "string", "description": "The order number, for example A-1042"}
         },
         "required": ["order_id"]
       }
     }
   ]
   ```

   The model never sees your code, only this description: a name, what it does and which inputs it needs. That is why good descriptions matter.

4. Optional: in **System instructions**, write `You are a polite support agent for an online shop. Use tools to look up orders; never guess an order's status.`

## Let the model decide to call it

1. Send:

   ```text
   Hi, where is my order A-1042? It was supposed to arrive yesterday.
   ```

2. The model doesn't answer in words. It replies with a **function call**: `get_order_status` with `{"order_id": "A-1042"}`. It chose the tool and filled in the input from your message.

## Be the tool

1. AI Studio now shows a box for the **function response**. Paste:

   ```json
   {"order_id": "A-1042", "status": "delayed", "reason": "weather at the courier hub", "new_delivery_date": "two days from today"}
   ```

2. Send it. The model reads the result and writes a reply to the customer that uses the reason and the new date.

In a real app, your code runs this step: it calls the shop's order system and returns the answer. This decide-act-observe loop is what makes an assistant an **agent**.

## Test the edges

1. Ask: `What's your return policy?` The model should answer without calling the tool (or say it doesn't know), because no tool fits.
2. Ask: `Check orders A-1042 and A-2077 for me.` Note whether it asks for two function calls at once or one after the other. Answer each with a made-up status.
3. Ask: `Cancel order A-1042.` There is no cancel tool, so the model should say it can't, not pretend it did.

## Write four lines

1. The three steps of the loop you saw (reason, act with a tool, observe the result) and who ran each step.
2. Why the model asked for the tool instead of guessing, and what in your setup encouraged that.
3. One action an agent like this should only take after a human approves (for example a refund over a set amount).
4. Which kind of agent from the lesson this is, and what would change to build it on Agent Platform for production.

## Check your work

You declared a function, saw the model call it, supplied the result, saw the final answer and tested three edge cases.

## Clean up

Nothing to delete. You can delete the chat from your AI Studio history.

## Troubleshooting

- **No Function calling option:** choose another current Gemini model; not every model or mode supports every tool.
- **Function calling is greyed out:** turn off the other tools (such as Grounding with Google Search, URL context or Code execution) in Run settings first.
- **"Invalid JSON" when saving:** paste the declaration exactly, including the outer square brackets.
- **The model answers in words instead of calling the tool:** add the system instruction above, or say "Please look it up."
- **"Quota exceeded":** the free tier limits requests per minute; wait a minute and try again.
