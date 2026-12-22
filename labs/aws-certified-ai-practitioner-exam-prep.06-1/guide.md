# Lab: Compare two foundation models side by side in the Bedrock playground

**Goal:** Send the same three prompts to Amazon Nova Micro and Amazon Nova Pro at the same time. Then compare answer quality, latency, tokens and price, and choose a model for two business use cases: a high-volume summariser and a tool for complex questions.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) us-east-1. It takes about 12 minutes. You pay on-demand token prices for six short requests, which comes to very little. Check the current Amazon Bedrock pricing page for exact rates. Playground chats create no resources that keep billing.

**Before you start**

- Sign in as your admin user, not the root user, and check that your monthly budget from the account set-up lab is still in place.
- Have a spreadsheet or a text file open. You will fill in the table below as you go.

| Prompt | Model | Quality (1-5) | Latency | Input tokens | Output tokens | Cost per request |
|---|---|---|---|---|---|---|
| Summary | Nova Micro | | | | | |
| Summary | Nova Pro | | | | | |
| Reasoning | Nova Micro | | | | | |
| Reasoning | Nova Pro | | | | | |
| JSON | Nova Micro | | | | | |
| JSON | Nova Pro | | | | | |

## Open the playground in compare mode

1. In the console's top bar, check that the Region selector shows **US East (N. Virginia)**. Change it if it does not.
2. In the search bar, type `Bedrock` and open **Amazon Bedrock**.
3. In the left navigation, under **Playgrounds**, choose **Chat / Text**. The console layout changes from time to time, so if the names differ, check the current Amazon Bedrock documentation for the chat playground.
4. Turn on the **Compare mode** toggle near the top of the playground. Two chat panels appear side by side.
5. In the left panel, choose **Select model**. Pick the provider **Amazon**, then the model **Nova Micro**, and choose **Apply**.
6. In the right panel, do the same for **Nova Pro**.
7. If the console asks you to request access or accept terms for either model, follow its prompts once. Then come back to the playground.
8. Open the **Configurations** panel and leave the inference settings at their defaults. Make sure both models use the same temperature and maximum length. If they don't, the comparison is not fair.

## Send the three prompts

In compare mode, one prompt box sends the same message to both models. After each prompt, choose **Run** and wait until both answers finish. Start a new chat before each prompt so that earlier messages don't add to the input tokens.

9. **Summary prompt.** Paste this and choose **Run**:

   ```text
   Summarise the following in two sentences for an employee.
   From next month, everyone who works from home must connect through the company VPN before opening internal systems. The VPN app is installed on all company laptops. If the VPN does not connect, restart the laptop, check your home internet, and then contact the help desk. Personal devices must not be used to open internal systems, even through the VPN.
   ```

10. **Reasoning prompt.** Choose **New chat**, paste this and choose **Run**:

    ```text
    A laptop costs 800 dollars. The company gets 15% off each laptop when it buys 20 or more. It buys 24 laptops. Delivery costs 50 dollars per box, and each box holds 6 laptops. What is the total cost? Give the final number on the last line.
    ```

    The correct answer is **16,520 dollars**. That is 680 dollars × 24 laptops = 16,320 dollars, plus 4 boxes × 50 dollars = 200 dollars.

11. **JSON prompt.** Choose **New chat**, paste this and choose **Run**:

    ```text
    Return only valid JSON with the keys "requester", "category" (one of Access, Hardware or Network), "urgency" (low, medium or high) and "summary". Ticket: "Hi, this is Asha from Finance. Since this morning my laptop can't connect to the office Wi-Fi, so I can't open the payroll system. Payroll runs at 3 pm today."
    ```

    A good answer is JSON with no extra text around it. The category should be `Network` and the urgency should be `high`.

## Record the metrics

12. Under each answer, open **Model metrics** (it may appear as an icon or a link below the response). Note the **latency** and the **input** and **output token counts** in your table.
13. Give each answer a quality score from 1 to 5:
    - 5: correct, complete and in the requested format.
    - 3: mostly right, with a small error or extra text.
    - 1: wrong or unusable.

    For the JSON prompt, extra text around the JSON lowers the score, because a program reading the output would fail.

## Add the price and choose

14. Open the current Amazon Bedrock pricing page (search for "Amazon Bedrock pricing"). Find the on-demand **input** and **output** token prices for Nova Micro and Nova Pro in us-east-1. Check the unit: the page quotes prices per 1,000 tokens or per 1 million tokens.
15. For each row, calculate the cost per request:

    ```text
    cost = (input tokens × input price) + (output tokens × output price)
    ```

    Divide by the page's token unit.
16. Under your table, write two lines:
    - **High-volume summariser:** which model you would choose and why. Think about quality per cent spent and latency at many requests a day.
    - **Complex questions:** which model you would choose and why. Think about whether the reasoning answer was correct.

    A smaller model is often good enough for simple summaries. A larger model can be worth its higher price when mistakes are costly. Let your own scores decide.

## CLI fallback (optional)

If the playground is unavailable, you can run the same prompts with the AWS CLI on your own computer, configured with your admin credentials. Replace the text for each prompt:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id amazon.nova-micro-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Summarise in two sentences: everyone working from home must use the company VPN."}]}]' \
  --inference-config '{"maxTokens":512,"temperature":0.5}' \
  --query '{text: output.message.content[0].text, usage: usage, latencyMs: metrics.latencyMs}'
```

The output is JSON with the answer text, a `usage` block (`inputTokens`, `outputTokens`, `totalTokens`) and `latencyMs`. Repeat with `amazon.nova-pro-v1:0`.

If you get an error about on-demand throughput not being supported, try the US cross-Region inference profile ID instead (for example `us.amazon.nova-micro-v1:0`). Check the current Bedrock documentation for the right ID.

## Check your work

- Your table has six rows: three prompts × two models. Each row has a quality score, latency, tokens and a cost per request.
- You have written a choice of model for the high-volume summariser and for complex questions, each with a reason.

## Clean up

Nothing to delete: playground chats keep no resources. Keep your budget and MFA in place for the rest of the labs.
