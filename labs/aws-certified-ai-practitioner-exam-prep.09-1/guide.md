# Lab: Improve an answer with few-shot and step-by-step prompts

**Goal:** See how adding examples (few-shot) and asking for reasoning (chain-of-thought) change a model's answers. You will classify help-desk tickets twice, solve a pricing problem two ways, and check that a negative instruction is followed.

**Where and cost:** Your own AWS account, in the Amazon Bedrock console in your browser, Region US East (N. Virginia) `us-east-1`. Allow about 10 minutes. You pay only for the tokens you send and receive with Amazon Nova Micro. For a handful of short prompts this is a fraction of a cent. Check the current Amazon Bedrock pricing page if you want exact rates.

**Before you start:**
- Sign in as your admin user, not the root user, and keep your budget alert in place from the account setup lab.
- Open a text editor on your computer. You will copy the results into it and keep the few-shot examples for the Prompt Management lab.

## Open the chat playground

1. In the console search bar, type `Bedrock` and open **Amazon Bedrock**.
2. In the top bar, check that the Region is **US East (N. Virginia)**.
3. In the left menu, under **Playgrounds**, choose **Chat** (the label may read **Chat / Text**, so check the current documentation if it has moved).
4. Choose **Select model**, then provider **Amazon**, model **Nova Micro**, and choose **Apply**. If the console asks you to request access or accept terms, do that once and come back.
5. In the configuration panel, set **Temperature** to `0`. A low temperature makes answers more consistent, so differences come from your prompt and not from randomness.

## Classify tickets zero-shot

6. Paste this prompt into the message box and choose **Run**:

```text
Classify each help-desk ticket as Access, Hardware or Network.

1. I can't log in to the payroll portal. It says my account is locked.
2. My laptop screen flickers and then goes black.
3. The office Wi-Fi keeps dropping every few minutes.
4. I need access to the shared Finance folder.
5. The printer on floor 2 jams on every page.
```

7. Copy the answer into your notes. The expected labels are Access, Hardware, Network, Access, Hardware. Note two things: whether each label is right, and the format. Zero-shot answers often add explanations or use a layout you didn't ask for.

## Classify the same tickets few-shot

8. Clear the conversation so the earlier exchange is not part of the context. Use the playground's clear or new chat option. Keep the same model and temperature.
9. Paste this prompt and choose **Run**:

```text
Classify each help-desk ticket as Access, Hardware or Network. Answer in the same format as the examples, one line per ticket.

Ticket: Please reset my email password.
Category: Access

Ticket: My keyboard has stopped working.
Category: Hardware

Ticket: I can't reach any websites from my desk.
Category: Network

Ticket: I can't log in to the payroll portal. It says my account is locked.
Ticket: My laptop screen flickers and then goes black.
Ticket: The office Wi-Fi keeps dropping every few minutes.
Ticket: I need access to the shared Finance folder.
Ticket: The printer on floor 2 jams on every page.
```

10. Compare with your zero-shot result. You should see the answer follow the example pattern (`Category: ...` lines) with little or no extra text. Record whether any labels changed.
11. Save the three example tickets and categories in your text file. The Prompt Management lab reuses them.

## Solve a word problem directly, then step by step

12. Clear the conversation. Paste this prompt and choose **Run**:

```text
A shop sells notebooks at 4 dollars each. Every notebook after the fifth costs 3 dollars. A 10% tax is added to the total. How much do 8 notebooks cost? Reply with the final amount only.
```

13. Note the answer. The correct total is 31.90 dollars: 5 × 4 = 20, plus 3 × 3 = 9, which makes 29, plus 10% tax. A direct answer may be right or wrong, and you can't see how the model got there.
14. Clear the conversation and send the same problem, replacing the last sentence with:

```text
Think step by step and show your working, then give the final amount.
```

15. Check that the answer lists each step (the first five notebooks, the extra three, the subtotal, the tax) and ends with 31.90 dollars. Even when both answers are correct, the step-by-step version lets you check the reasoning.

## Add a negative instruction

16. Clear the conversation. Send this prompt:

```text
Write a short reply to this help-desk ticket: "The office Wi-Fi keeps dropping every few minutes."
```

17. Note whether the reply starts with a greeting such as "Hi" or ends with a sign-off.
18. Clear the conversation and send the same prompt with one more sentence at the end: `Do not include greetings or sign-offs.`
19. Confirm that the new reply starts directly with the content and has no greeting or sign-off. If it still includes one, make the instruction more specific (for example `Start directly with the first troubleshooting step.`) and run it again.

**Optional fallback (AWS CLI on your own computer):** if you have the AWS CLI installed and configured, you can send any of these prompts with the Converse API:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id amazon.nova-micro-v1:0 \
  --inference-config '{"temperature":0}' \
  --messages '[{"role":"user","content":[{"text":"Classify this help-desk ticket as Access, Hardware or Network: I need access to the shared Finance folder."}]}]'
```

You should get a JSON response. The model's reply is in `output.message.content[0].text`, and token counts are under `usage`. If the call says the model ID is not supported for on-demand use, try the inference profile ID `us.amazon.nova-micro-v1:0` and check the current Bedrock documentation.

## Check your work

You are done when your notes show:
- the zero-shot and few-shot results for the five tickets, with a line on how the labels and format differed;
- the direct answer and the step-by-step answer to the notebook problem, with the step-by-step one showing its working and reaching 31.90 dollars;
- a reply written with the negative instruction that has no greeting or sign-off.

The model is nondeterministic, so your exact wording will differ from someone else's. The patterns described above are what matter.

## Clean up

Nothing to delete: playground chats keep no resources. Keep your text file with the three few-shot examples, because you will add them to a saved prompt in the Prompt Management lab.
