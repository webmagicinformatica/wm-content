# Lab: See what Copilot used: references, models, repeat answers and your allowance

**Goal**

You look behind Copilot's answers: which files and context it used for a chat reply, how a different model answers the same prompt, why the same prompt can give a different answer twice, and how much of your monthly allowance you've used. These are the ideas behind the exam's "data and architecture" domain, seen in your own editor.

**Where and cost**

- **Environment:** GitHub Codespaces in your browser, on your fork of the sample app.
- **Time:** about 15 minutes.
- **Cost:** a few chat prompts (AI credits) from your monthly Copilot allowance (Copilot Free is enough; on Free, **Auto** chooses the model) and some of your free monthly Codespaces usage.

**Before you start**

Open your sample app Codespace. You have watched **Chat under the hood: workspace context, indexing and references** and **Models, premium requests and multipliers**.

## The references behind an answer

1. Open the chat view (`Ctrl+Alt+I`), select **New Chat**, set the agent (mode) picker to **Ask**, and ask a question about the whole project:

   ```text
   #codebase Where are to-dos stored in this app, and which functions read and write them?
   ```

2. Expand the references list on the answer (often labelled **Used n references**). It lists the files and code ranges Copilot added to the prompt. Select one to open it.
3. Open `app/models.py` (or another file the answer didn't list), select a few lines, and ask in the same chat:

   ```text
   Explain the selected code in two sentences.
   ```

   The references now include your selection. What Copilot sees is what you show it: open files, your selection, `#file`, `#codebase` and the workspace index. It doesn't see your whole disk, and it doesn't remember earlier chats unless they're in the current conversation or saved as custom instructions or memory.

## The same prompt twice

4. Select **New Chat** and ask:

   ```text
   Suggest a name for a function that removes completed to-dos older than 30 days. Give one name only.
   ```

5. Select **New Chat** again and send the exact same prompt. Compare the two names. They often differ: the model picks each next token from a probability distribution, so answers aren't deterministic. That's why you test generated code instead of trusting that "it worked last time".

## A different model

6. Open the model picker at the bottom of the chat box. On Copilot Free it offers only **Auto**, which chooses a model for each request. Paid plans list more models, which use your allowance at different rates.
7. Hover over the answer from step 1 to see which model answered, if your build shows it. On a paid plan you can pick another model, start a **New Chat**, send the step 1 prompt again, and compare the length, structure and references of the two answers.
8. Make sure **Auto** (or your default model) is selected again.

## Your allowance

9. Select the **Copilot** icon in the Status Bar at the bottom of the window. The Copilot status dashboard shows the percentage of your monthly allowance you've used (code completions, and chat or AI credits, depending on your plan) and when it resets.
10. On github.com, open your profile picture > **Settings** > **Copilot** (on some accounts usage is under **Billing and licensing**). Compare what it shows about your plan and usage with the editor. When an allowance runs out, completions or chat stop until the reset date or a plan change; a short-term rate limit is different and clears after a few minutes.

**Check your work**

You are done when all of these are true:

- You saw the references list for a chat answer, and it included your selection in step 3.
- You got two different answers to the same prompt in step 5, or understand why you might.
- You know how much of your allowance you've used and when it resets.

**Clean up**

Nothing to remove: this lab changes no files. Make sure **Auto** (or your default model) is selected, then stop the Codespace: **Code** > **Codespaces** > the `...` menu > **Stop codespace**.

**Troubleshooting**

- **No references list appears.** Some short answers use no extra context. Ask a question about the project's code, as in step 1.
- **The Copilot icon in the Status Bar is missing.** Check you're signed in to GitHub in the Codespace (the **Accounts** icon at the bottom of the Activity Bar) and that the GitHub Copilot Chat extension is enabled.
- **Both answers in step 5 are the same.** That happens with short prompts. Try a prompt with more room, such as "Suggest three names", and compare again.
