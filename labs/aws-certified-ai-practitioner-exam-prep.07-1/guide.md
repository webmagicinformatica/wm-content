# Lab: See how temperature and maximum length change a model's answers

**Goal:** Send the same prompt to Amazon Nova Lite at different settings and see two inference parameters at work. Temperature changes how varied the answers are. Maximum length changes where the answer stops. You finish with two recommended settings of your own: one for a factual support bot and one for a brainstorm.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) `us-east-1`. It takes about 10 minutes. You pay only for the tokens you send and receive, which is a fraction of a cent for a lab this size. Check the current Amazon Bedrock pricing page for exact rates. Playground chats create no resources.

## Before you start

- Sign in as the admin user you set up with your budget and MFA, not as the root user.
- Check the Region selector in the console's top bar. It should show **US East (N. Virginia)**.
- Keep a notes file or a sheet of paper ready. You will record eight answers in this table:

| Run | Temperature | Maximum length | Answer (copy it) |
|---|---|---|---|
| A1, A2, A3 | 0 | default | |
| B1, B2, B3 | 1 | default | |
| C1 | default | 30 | |

Console labels change from time to time. If a menu or field below has a slightly different name, look for the closest match. The Amazon Bedrock user guide has the current playground layout.

## Open the chat playground with Nova Lite

1. In the console search bar, type `Bedrock` and open **Amazon Bedrock**.
2. In the left menu, under **Playgrounds**, choose **Chat / Text**.
3. Choose **Select model**. For the category or provider, pick **Amazon**. For the model, pick **Nova Lite**. If the console offers an inference choice, leave the default (on-demand or the cross-Region inference profile it suggests). Choose **Apply**.
4. If the console says you need model access or must accept terms for Nova Lite, follow its link, request or enable access for Nova Lite, and then come back to the playground.
5. Find the configuration panel next to the chat. It is usually on the right and is labelled **Configurations** or **Inference parameters**. Note the default values for **Temperature**, **Top P** and the response length field, which may be called **Maximum length**, **Max tokens** or **Response length**. Leave Top P and Top K at their defaults for the whole lab, so that you change only one parameter at a time.

**Important:** in chat mode, the model sees the earlier messages in the conversation. A repeated question in the same chat is therefore not a clean test. Before each run, clear the conversation with the clear or new-chat control at the top of the chat. If the playground has a **Single prompt** mode, you can use that instead. Don't reload the browser page, because that may reset your settings.

## Run the tagline prompt at temperature 0

1. In the configuration panel, set **Temperature** to `0`.
2. Clear the chat. In the message box, type this prompt and choose **Run**:

   ```text
   Write one short tagline for a small neighbourhood bakery called Asha's Bakery. Reply with the tagline only.
   ```

3. Copy the answer into row A1 of your table.
4. Clear the chat and run the same prompt again. Record the answer as A2.
5. Do it one more time and record A3.

**What to expect:** the three taglines are the same or almost the same. At temperature 0 the model nearly always picks its most likely next token, so the output is very consistent.

## Run the same prompt at temperature 1

1. Set **Temperature** to `1`. Leave everything else unchanged.
2. Clear the chat, run the same tagline prompt, and record the answer as B1.
3. Repeat twice more, clearing the chat each time. Record B2 and B3.
4. Compare rows A and B. Write one sentence on the difference.

**What to expect:** the B taglines differ from each other in wording, and often in idea too. Higher temperature lets less likely tokens be picked, which gives more variety and more creativity, along with less predictability.

## Cut an answer off with a low maximum length

1. Set **Temperature** back to its default value (the one you noted earlier).
2. Set the maximum length field to `30`.
3. Clear the chat and run this prompt:

   ```text
   Write a paragraph of about 150 words explaining why fresh bread goes stale.
   ```

4. Record the answer as C1. Then open the model metrics for the response. This is usually an icon or a **Model metrics** section under the answer. Note the **output tokens** value.

**What to expect:** the answer stops partway through a sentence, and the output token count is at or close to 30. The model did not choose to finish there. It hit the limit you set. Remember that you pay for output tokens, so a lower limit can reduce cost, but only if the answers still fit inside it.

5. Set the maximum length back to its default.

## Write down your recommended settings

In your notes, write a short recommendation for each use case, with one reason for each:

- **Factual support answer** (for example, "How do I reset my password?"): a low temperature, such as `0` to `0.2`, for consistent answers. Use a maximum length long enough for a complete answer, so steps are not cut off.
- **Brainstorm** (for example, "Give me ten campaign ideas"): a higher temperature, such as `0.8` to `1`, for variety. Use a maximum length large enough for the whole list.

## Check your work

You are done when you have:

- six taglines: three at temperature 0 (A1 to A3) that are the same or nearly the same, and three at temperature 1 (B1 to B3) that vary;
- one cut-off answer (C1) whose output token count is near the 30-token limit;
- two recommended settings, one for a factual support answer and one for a brainstorm, each with a reason.

## Clean up

Nothing to delete: playground chats keep no resources. You can close the playground tab. Keep your account, budget and Region settings as they are. You will use the same Bedrock console and `us-east-1` Region in the next lab, where you build a knowledge base over help-desk documents.
