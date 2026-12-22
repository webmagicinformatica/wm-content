# Lab: Count tokens and estimate the cost of a prompt in the Bedrock playground

**Goal:** Send the same request at two lengths to Amazon Nova Micro. Read the input tokens, output tokens and latency for each one. Then turn those numbers into an estimated monthly bill. This is the token pricing idea from "Token pricing and context engineering", worked through with your own numbers.

## Where and cost

- **Where:** your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) `us-east-1`.
- **Time:** about 12 minutes.
- **Cost:** Amazon Bedrock bills every playground call per token, even in the console. Four or five short prompts to Nova Micro cost a fraction of a cent. Check the current Amazon Bedrock pricing page if you want the exact rate. The budget alert you set up at the start of the course will warn you if anything unexpected appears.

## Before you start

- Sign in as your admin user (IAM Identity Center or IAM), not as the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Have a spreadsheet open (Excel, Google Sheets or similar). A sheet of paper also works.

## Send a short request

1. In the console search bar, type `Bedrock` and open **Amazon Bedrock**.
2. In the left navigation, find the playgrounds and choose **Chat / Text**. In some console versions this sits under **Playgrounds**, and in others under **Test**. If you can't find it, check the current Amazon Bedrock documentation for the playground.
3. Choose **Select model**. Pick the provider **Amazon**, the model **Nova Micro** and the inference type **On-demand**, then choose **Apply**. If the console asks you to request model access or accept terms, do it once and come back.
4. Make sure the mode is **Chat**.
5. In the configuration panel, leave **Temperature** at its default. Check **Maximum length** (it may be called maximum output tokens). If it is below `1000`, set it to `1000` so the longer answer later is not cut off.
6. In the message box, type this prompt and choose **Run**:

   ```text
   Write a 100-word product description for a reusable steel water bottle for office workers.
   ```

## Read the model metrics

7. Find the metrics for the response. The playground shows them under the answer or in a **Model metrics** panel, depending on the console version. Note three values:
   - **Input token count**: the tokens in your prompt.
   - **Output token count**: the tokens the model generated.
   - **Latency**: how long the model took to answer, in milliseconds.
8. Write the three values in your spreadsheet in a row labelled `Short (100 words)`.

Your output token count will be higher than 100. A token is often a piece of a word, so English text usually needs more tokens than words.

## Send the longer request

9. Start a new chat by choosing the option to clear or reset the conversation. If you stay in the same chat, the earlier prompt and answer are sent again as history. That adds to your input tokens and makes the comparison unfair.
10. Confirm that **Nova Micro** is still selected, then run:

    ```text
    Write a 300-word product description for a reusable steel water bottle for office workers.
    ```

11. Note the input tokens, output tokens and latency in a second row labelled `Long (300 words)`.
12. Compare the two rows. The input tokens should be almost the same, because only one word of the prompt changed. The output tokens should be roughly three times higher. The latency should also be clearly higher, because the model generates its answer one token at a time.

**Optional:** in the same chat, ask "Make it shorter." The input token count jumps, because the whole conversation is sent again. This is why context engineering matters.

**Fallback (AWS CLI on your own computer):** if the console metrics are hard to find, you can read the same numbers with the AWS CLI version 2. You need it installed and signed in with your admin user.

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id amazon.nova-micro-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Write a 100-word product description for a reusable steel water bottle for office workers."}]}]' \
  --query '{inputTokens: usage.inputTokens, outputTokens: usage.outputTokens, latencyMs: metrics.latencyMs}'
```

You should see a small JSON object with three numbers: `inputTokens`, `outputTokens` and `latencyMs`. If you get an error saying the model ID is not supported for on-demand use, check the Bedrock documentation for the current inference profile ID for Nova Micro.

## Estimate the monthly cost

13. Open the current **Amazon Bedrock pricing page** (search for "Amazon Bedrock pricing"). Find **Amazon Nova Micro**, on-demand, in US East (N. Virginia). Note the price for input tokens and the price for output tokens. Check the unit: the page may quote prices per 1,000 tokens or per 1,000,000 tokens.
14. Put the two prices in the cells next to your two rows. Then add one estimate per row for 1,000 requests a day over 30 days. If the prices are per 1,000 tokens, use this formula:

    ```text
    monthly cost = 1000 × 30 × ((input tokens ÷ 1000 × input price) + (output tokens ÷ 1000 × output price))
    ```

    If the prices are per 1,000,000 tokens, divide by 1,000,000 instead of 1,000.

15. Your finished table should have these columns:

    | Version | Input tokens | Output tokens | Latency (ms) | Est. monthly cost (1,000 requests a day) |
    |---|---|---|---|---|
    | Short (100 words) | your value | your value | your value | your result |
    | Long (300 words) | your value | your value | your value | your result |

16. Below the table, write one sentence on which kind of token drives most of the cost difference, and why.

## Check your work

You are done when your table shows tokens, latency and an estimated monthly cost for both the short and the long description. The long version should show clearly more output tokens, higher latency and a higher monthly cost. The input tokens should be about the same for both.

## Clean up

Nothing to delete: playground chats keep no resources. You paid only for the few tokens used, which is a fraction of a cent. Keep your budget and MFA settings for the rest of the course.
