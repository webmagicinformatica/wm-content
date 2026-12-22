# Amazon Bedrock Prompt Management: templates, variables and versions

Imagine that someone on your team shortens a prompt to make answers briefer. The next morning, your application starts putting customer requests in the wrong category. Nobody is sure what the prompt said yesterday, because it lived in a code file, a chat message and someone's notes.

Amazon Bedrock Prompt Management solves this. It stores prompts as managed resources in your AWS account, lets you test them, and keeps a numbered, unchangeable history of versions that your applications can call.

## What it is and why it matters

In Prompt Management, a prompt is not just text pasted into code. It is a **resource** with a name and an identifier. It holds:

- a **message template**, the text sent to the model;
- **variables** inside the template, written in double curly braces such as `{{ticket}}`, which your application fills in at run time;
- the **model** to use, for example an Amazon Nova model;
- the **inference settings**, such as temperature and maximum output length.

Because everything that shapes the answer lives in one place, you can change, test and track a prompt the same way you track code.

## How it works: drafts, versions and variants

| Part | What it is | Can it change? |
|---|---|---|
| Draft | The working copy you edit and test in the prompt builder | Yes, any time |
| Version | A snapshot of the draft at one moment, numbered 1, 2, 3 and so on | No, it is immutable |
| Variant | An alternative inside the prompt, with different wording or a different model | Yes, while you build |

- Every prompt has one **draft**. You edit it and run test inputs as often as you like.
- When the draft is ready, you **create a version**. The version is a snapshot of the template, model and settings, and it cannot be edited afterwards.
- Keep editing and create another version, and you get a numbered **history**.
- While you build, you can add **variants** and compare their answers side by side in the prompt builder. This helps you choose wording or a model before you create a version.

## Using a prompt from an application or a flow

An application calls a saved prompt through the Bedrock Converse API. Instead of a model ID, it passes the prompt's Amazon Resource Name (ARN), ending in a version number, plus the values for the variables. Bedrock fills in the template and uses the model and settings saved with that version.

Prompts can also be used inside **Amazon Bedrock Flows**, where a prompt node points to a saved prompt.

The key habit: point production at a **specific version**, so edits to the draft never reach users by accident.

## Why versioning matters

- **Roll back.** If a new version gives worse answers, point the application back to the previous version. That version never changed, so it behaves exactly as it did before.
- **Audit.** If your application records which version it called, you can read the exact prompt, model and settings that were live, word for word.
- **Safe experiments.** The draft is a place to try ideas without touching production.

## Team practices

- **Names and descriptions:** give prompts names that say what they do (`ticket-classifier`, not `prompt2`), and describe what changed in each version.
- **Review:** have a second person review a change before it becomes a version, as you would review code.
- **Testing:** run every new version on the same fixed set of example inputs and compare the answers with the version that is live now.
- **Access:** use IAM permissions so that only the right people can create versions of prompts that production uses.

## Worked example

A support team classifies tickets as Access, Hardware or Network. The prompt is named `ticket-classifier`, uses a small model with a low temperature, and has this template:

```text
Classify this support ticket as Access, Hardware or Network.
Reply with one word.
Ticket: {{ticket}}
```

The team creates version 1, then adds three labelled examples to the draft (few-shot prompting), tests the same five tickets, and creates version 2. The application calls version 2:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id arn:aws:bedrock:us-east-1:111122223333:prompt/ABCDE12345:2 \
  --prompt-variables '{"ticket":{"text":"VPN drops every hour"}}'
```

Replace the ARN with your own prompt's version ARN, shown on the version's page in the console. The response is JSON: the model's reply (for example `Network`) is in `output.message.content`, and the token counts are in `usage`. If version 2 misbehaves, the team changes `:2` back to `:1`.

## Try it

Test runs are billed per input and output token, usually a fraction of a cent for a few short prompts. Check the current Amazon Bedrock pricing page.

1. Open the Amazon Bedrock console in a Region where Amazon Nova Micro is available. If the console asks you to request model access, do it once.
2. Open **Prompt management** from the navigation menu (check the current documentation if the menu has moved) and choose **Create prompt**. Name: `ticket-classifier`.
3. In the prompt builder, select Amazon Nova Micro, set a low temperature, and paste the template above with the `{{ticket}}` variable.
4. In the test panel, enter a value for `ticket` (for example `I forgot my password`) and run it. Save the draft.
5. Choose **Create version**. You now have version 1.
6. Edit the draft: add two or three labelled example tickets above the real one. Test again and create version 2.
7. Run the same ticket against each version and note which one you would put live, and why.
8. Clean up: delete the `ticket-classifier` prompt.

CLI fallback for listing, versioning and deleting prompts (replace the identifier with your prompt ID):

```bash
aws bedrock-agent list-prompts --region us-east-1
aws bedrock-agent create-prompt-version --prompt-identifier ABCDE12345 --description "Adds few-shot examples" --region us-east-1
aws bedrock-agent delete-prompt --prompt-identifier ABCDE12345 --region us-east-1
```

`list-prompts` returns a JSON list of your prompts with their IDs and ARNs; `create-prompt-version` returns the new version number; `delete-prompt` returns the deleted prompt's ID.

## Exam tips

- A question about storing, versioning and reusing prompts across a team points to **Amazon Bedrock Prompt Management**.
- Versions are **immutable snapshots**; the **draft** is the editable copy. Applications should call a version.
- "Roll back a bad prompt change" means pointing the application to an earlier version, not editing the draft.
- Variables in double curly braces turn a prompt into a reusable **prompt template**.
- Variants let you **compare** wording or models side by side before you create a version.

## Key terms

- **Prompt template:** a reusable prompt with placeholders for values filled in at run time.
- **Variable:** a placeholder in a template, written as `{{name}}`.
- **Draft:** the editable working copy of a managed prompt.
- **Version:** an immutable, numbered snapshot of a prompt's template, model and settings.
- **Variant:** an alternative wording or model for the same prompt, compared side by side while building.
- **ARN (Amazon Resource Name):** the unique identifier of an AWS resource; a prompt version's ARN ends in its version number.
- **Amazon Bedrock Flows:** a Bedrock feature that links prompts and other steps into a workflow.
