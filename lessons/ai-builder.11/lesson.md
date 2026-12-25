# Managing prompts like code: templates, versions and reviews

On Tuesday, answers about returns suddenly get worse. Someone edited the instructions, but which edit, when, and why? The prompt lives inside a Python function, it was changed in a commit called "small fixes", and the logs don't say which prompt produced which answer. You spend a day finding a one-line change.

Prompts change how your product behaves, just like code. Manage them like code.

## Prompts belong in files

Keep each prompt in its **own file in the repository**, not as a string inside a function body and not only in a web dashboard nobody reviews.

```text
prompts/
  answer_v2.md
  answer_v3.md
  triage_v1.md
copilot/
  prompts.py      # loads a prompt file and fills its variables
```

A file is easy to read on its own, easy to compare between versions, and goes through the same Git history and reviews as the rest of the code.

## Templates with named variables

A prompt file is a **template**: fixed text with **named variables** filled at run time.

```markdown
## Role
You are the support assistant for {{shop_name}}, an online outdoor-gear shop.

## Rules
1. Use only the help pages inside <help_pages> for policy.
2. Answer in at most {{max_sentences}} sentences.
```

Use a template engine such as **Jinja2**, or a small loader with plain placeholders. Two rules:

- **Fail on a missing variable** instead of sending `{{shop_name}}` to the model.
- **Never paste raw user input into the instruction part.** Put the customer's message in the user message, or inside a clearly delimited data block, so their text can't rewrite your rules.

## Versions you can trace

- **Name versions explicitly**: `answer_v2`, `answer_v3`. A new behaviour gets a new file; old files stay, so you can roll back by changing one setting.
- **Log the prompt version with every call**, together with the model and parameters (temperature, `max_tokens`). Then any answer in the logs can be traced to the exact prompt that produced it, and you can compare versions on the same questions.

```json
{"ts": "2026-12-20T10:15:02Z", "model": "qwen2.5:1.5b", "prompt_version": "answer_v3",
 "temperature": 0.2, "input_tokens": 812, "output_tokens": 96}
```

## Reviews

A prompt change goes through a **pull request**, like any code change:

- the diff shows exactly what changed, often one line;
- the **evaluation results are attached**: the test questions run on the old and the new version;
- a reviewer checks both the wording and the results.

A small wording change can break cases that seem unrelated. "Answer briefly" might fix long replies and also cut the help-page link from every answer. Only running the tests shows that.

## Prompt registries and platforms

LLM observability tools and cloud AI platforms offer **prompt registries**: a place to store, version and edit prompts, often with a web editor and links to traces. They help when non-developers (support leads, writers) need to edit prompts. If you use one, keep the same discipline: a **review step**, a **version history**, the version in every log line, and tests before a version goes live.

## Separate prompt changes from model changes

Change **one thing at a time**. If you switch to a new model and rewrite the prompt in the same release, and quality changes, you can't tell which change caused it. Ship the prompt change and measure it; then ship the model change and measure it. Log both the prompt version and the model, so you can always tell them apart afterwards.

## Worked example: a one-line change, reviewed

The pull request "answer_v3: answer first, then explain" adds `answer_v3.md`, a copy of `answer_v2.md` with one rule rewritten:

```diff
- 3. Explain the policy, then give the answer.
+ 3. Start with the direct answer (yes, no, or the next step), then explain briefly.
```

The description attaches the results of the ten test questions on both versions: v3 is better on eight, the same on one, and worse on one (a long complaint, where the "direct answer" now sounds abrupt). The reviewer asks for an example of that case in the Examples section; the next run passes all ten. The merge changes `PROMPT_VERSION` to `answer_v3`, and from then on every log line says which version answered.

## Try it

1. Move one prompt you use from code into a file under `prompts/`, with at least one named variable.
2. Write a loader that fails when a variable is missing.
3. Log the prompt version with each call.
4. Copy the file to a new version, change one rule, run the same five questions on both versions and compare. Nothing to clean up.

## Common mistakes

- Prompts as strings buried in functions, changed without review.
- Editing a version in place instead of creating a new one.
- No prompt version in the logs, so answers can't be traced.
- Changing the prompt and the model in the same release.
- Pasting user input into the instructions of a template.

## Key terms

- **Prompt template**: a prompt file with named variables filled at run time.
- **Prompt version**: a name such as `answer_v3` that identifies one exact prompt text.
- **Prompt registry**: a platform feature for storing, versioning and editing prompts.
- **Rollback**: returning to an earlier version, here by changing the active prompt version.
