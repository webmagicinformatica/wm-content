# Prompts as code: versioning, templates and review

On Friday afternoon someone adds one sentence to the production prompt to fix a complaint. By Monday the helpdesk refuses half of all billing questions, and nobody knows what changed. A prompt is production logic: it shapes every answer for every user. It needs the same discipline as code.

## Why prompts need version control

- A one-word change can change behaviour for every user at once.
- Model outputs are non-deterministic, so a change that looks fine on two questions can break twenty others.
- Without versions you can't say which prompt a user saw, and you can't roll back to the one that worked.

## Prompts as files and templates

Keep each prompt in a file (or a prompt registry) with a name and a version, separate from the code that uses it. A template has fixed rules plus variables that code fills at request time.

A simplified `answer_v2.txt` (the lab's version also splits the system and user parts with a `---` line):

```text
You are the Nimbus Notes helpdesk assistant.
Answer only from the help articles below.
Cite article ids in square brackets, like [export].
If the articles don't cover the question, say so politely.

Articles:
{context}

Question: {question}
```

Filling it in Python:

```python
from pathlib import Path

template = Path(f"helpdesk/prompts/{PROMPT_VERSION}.txt").read_text()
prompt = template.format(context=context, question=question)
```

Keeping the fixed rules at the top and the variables at the end also helps prompt caching.

Some teams version by file name (`answer_v1.txt`, `answer_v2.txt`) so both versions exist side by side and switching is a configuration change. Git history still records every edit to each file.

## Record the version on every response

Store with every response and every trace:

- the **prompt version** (for example `answer_v2`);
- the **model** name and version;
- the **parameters**: temperature, max tokens, response format, tools.

Then any answer can be explained later. In the lab, `/ask` returns `prompt_version` and `model` with every answer.

## A safe change process

1. **Pull request**: the diff shows exactly which words changed.
2. **Eval run in CI**: the eval suite runs against the new prompt and reports pass rates.
3. **Review**: another person approves, ideally including someone who knows the domain.
4. **Staged rollout**: a small share of users first, while you watch quality and errors.
5. **Easy rollback**: switching back to the previous version takes seconds, through configuration or a flag, not a new build.

## Prompt registries

Observability and LLM platforms such as Langfuse and Arize Phoenix include prompt registries. They store versions and attach labels such as `production` and `staging`. Moving the `production` label to a new version changes the live prompt without redeploying the app.

| Files in Git | Prompt registry |
|---|---|
| Reviewed in pull requests | Labels such as production and staging |
| Same CI as your code | Change without a redeploy |
| History in Git | History and diff in the tool |

Either can work. What matters is **one source of truth**. If prompts live in a registry, make sure changes still go through evals and an approval, and that the app records which version it fetched.

## Hidden prompts

Watch for these anti-patterns:

- prompts assembled from fragments in many places, so nobody sees the whole text;
- copy-pasted variations that drift apart;
- prompts edited directly in production, outside review and tests;
- system prompts hard-coded in several services that call the same feature.

## Worked example

The helpdesk ships `answer_v1`. Users get answers to off-topic questions, such as recipes. A developer writes `answer_v2` with a rule to refuse off-topic questions and to cite sources, and opens a pull request. CI runs the eval suite on both versions: v2 passes the must-refuse cases that v1 failed, and common questions still pass. A reviewer approves. The team switches `PROMPT_VERSION` to `answer_v2` for a small group of users first, watches the refusal rate, then for everyone. When a bug appears later, they switch the variable back to `answer_v1` in seconds.

## Try it

1. Find every place where your app (or the lab app) builds a prompt. Count them.
2. Move one prompt into a file with a version in its name and variables in braces.
3. Make the app return or log the prompt version with each answer.
4. Write down how you would roll back to the previous version, and how long it would take.

## Common mistakes

- Editing the live prompt directly to fix one complaint.
- Not recording the prompt version, so incidents can't be explained.
- Two sources of truth: a registry and a file that disagree.
- Reviewing the prompt text but not running evals on it.

## Key terms

- **Prompt template**: a prompt with variables filled at request time.
- **Prompt version**: a named, immutable revision of a prompt.
- **Prompt registry**: a service that stores prompt versions with labels.
- **Staged rollout**: releasing a change to a small share of users first.
- **Rollback**: returning quickly to the previous version.
