from h import *
L = Lesson("10", "llmops-prompts-as-code", "Versioned files, templates, reviews and a version on every answer")
L.l("t1","title","On Friday afternoon someone adds one sentence to the production prompt to fix a complaint. By Monday, the helpdesk refuses half of all billing questions, and nobody knows what changed.")
L.l("t2","title","A prompt is production logic. Here is how to manage it like code: versioned files, templates, reviews, and a recorded version on every answer.")
L.l("w1","why","A prompt tells the model what to do for every single request. A one-word change can change behaviour for every user at once.")
L.l("w2","why","So it needs what any production logic needs: version control, a review by another person, and tests that run before it ships.")
L.l("w3","why","Without them, prompt changes are invisible. You can't say which version a user saw, or roll back to the one that worked.")
L.l("f1","files","Keep prompts in files, or in a prompt registry, each with a name and a version, separate from the code that uses them.")
L.l("f2","files","Here is the helpdesk's second version, answer v2. The rules come first: answer only from the help articles, cite their ids, and refuse politely when they don't cover the question.")
L.l("f3","files","Then come the template's variables. Context holds the retrieved articles, and question holds the user's question. Code fills them in at request time.")
L.l("f4","files","Because the fixed rules sit at the top and the variables at the end, the same file also works well with prompt caching.")
L.l("r1","record","Next, record the prompt version on every response and every trace, together with the model name and parameters such as temperature.")
L.l("r2","record","Then any answer can be explained later. When a user complains, you look up the trace, and you know exactly which prompt and model produced it.")
L.l("r3","record","In the lab, every helpdesk response carries a prompt version field, so you can see it in each answer.")
L.l("p1","process","Now the change process. A prompt change starts as a pull request, so the diff shows exactly which words changed.")
L.l("p2","process","The eval suite runs in CI on that pull request and reports the pass rate. Then a reviewer approves it, just like code.")
L.l("p3","process","Release it in stages, for example to a small share of users first, and watch quality and errors.")
L.l("p4","process","And keep rollback easy. Switching production back to the previous version should take seconds, not a new deploy.")
L.l("p5","process","Here is how that looked for the helpdesk. Version one happily answered off-topic questions, such as recipes. Version two adds a rule to refuse them, and to cite sources.")
L.l("p6","process","In the pull request, the evals show version two passing the must-refuse cases that version one failed, while common questions still pass. A reviewer approves, and the team switches a small group of users first.")
L.l("g1","registry","Some teams use a prompt registry instead of files in Git. Observability tools such as Langfuse and Phoenix include one, with labels such as production and staging.")
L.l("g2","registry","A registry lets you move the production label to a new version without redeploying the app. Files in Git give you pull requests and the same CI as your code.")
L.l("g3","registry","Both can work. What matters is one source of truth, so everyone knows where the live prompt is defined.")
L.l("h1","hidden","Watch for hidden prompts. These are prompts assembled in many places in the code, so nobody can see the whole text.")
L.l("h2","hidden","Copy-pasted variations that drift apart over time are another warning sign.")
L.l("h3","hidden","And the worst one: prompts edited directly in production, outside any review or test.")
L.l("q1","quiz","Quick question. A user reports a strange answer from last Tuesday. What must you have recorded to explain it?")
L.l("q2","quiz","The prompt version, model and parameters on that response and its trace. With them you can reproduce the request and find the change that caused it.")
L.l("c1","recap","So, a prompt is production logic. Keep it in versioned files or a registry, with templates for its variables.")
L.l("c2","recap","Record the prompt version, model and parameters on every response and trace.")
L.l("c3","recap","Change prompts through a pull request, evals in CI, review, staged rollout and easy rollback, with one source of truth.")
L.l("o9","outro","Next, we'll look at pinning model versions and surviving deprecations.")

L.s("title","title","Prompts as code: versioning, templates and review",["A prompt is production logic"])
L.s("why","bullets","Why a prompt is production logic",["One change affects **every user**","Needs **version control**, review and tests","Otherwise changes are **invisible**"],
    [("w1","every"),("w2","version"),("w3","invisible")])
L.s("files","code","answer_v2.txt",["**Rules** first, **variables** last","Code fills `{context}` and `{question}`"],
    code="You are the Nimbus Notes helpdesk assistant.\nAnswer only from the help articles below.\nCite article ids in square brackets, like [export].\nIf the articles don't cover the question, say so politely.\n\nArticles:\n{context}\n\nQuestion: {question}",
    language="text", cues=[("f2","rules"),("f3","context"),("f3","question")])
L.s("record","bullets","Record it on every answer",["**Prompt version** on every response and trace","**Model** and **parameters** too","Any answer can be **explained** later"],
    [("r1","version"),("r1","model"),("r2","explained")])
L.s("process","diagram","A safe change process",["Pull request -> Evals in CI","Evals in CI -> Review -> Staged rollout","Staged rollout -> Previous version: rollback in seconds"],
    [("p1","pull"),("p2","reviewer"),("p4","rollback")])
L.s("registry","compare","Files in Git vs a prompt registry",["Files in Git | Prompt registry","Reviewed in pull requests | Labels: production, staging","Same CI as your code | Change without a redeploy","One source of truth | One source of truth"],
    [("g1","registry"),("g2","files"),("g3","truth")])
L.s("hidden","bullets","Hidden prompts",["Assembled in **many places**","**Copy-pasted** variations","**Edited in production**"],
    [("h1","many"),("h2","copy-pasted"),("h3","edited")])
L.s("quiz","quiz","A user reports a strange answer from last Tuesday. What must you have recorded to explain it?",["The user's browser and screen size","The prompt version, model and parameters","The CPU usage of the API server","The number of users online that day"],[("q2","prompt")],answer="B")
L.s("recap","recap","Quick recap",["Prompts in **versioned files** or a registry","**Record** version, model and parameters","PR, **evals**, review, staged rollout, **rollback**"],
    [("c1","prompt"),("c2","record"),("c3","pull")])
L.s("outro","outro","Thanks for learning with us",["Next: pinning model versions"])

NOTES = r"""
# Prompts as code: versioning, templates and review

On Friday afternoon someone adds one sentence to the production prompt to fix a complaint. By Monday the helpdesk refuses half of all billing questions, and nobody knows what changed. A prompt is production logic: it shapes every answer for every user. It needs the same discipline as code.

## Why prompts need version control

- A one-word change can change behaviour for every user at once.
- Model outputs are non-deterministic, so a change that looks fine on two questions can break twenty others.
- Without versions you can't say which prompt a user saw, and you can't roll back to the one that worked.

## Prompts as files and templates

Keep each prompt in a file (or a prompt registry) with a name and a version, separate from the code that uses it. A template has fixed rules plus variables that code fills at request time.

`helpdesk/prompts/answer_v2.txt`:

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
"""
L.save(NOTES, "A prompt is production logic, so it needs version control, review and tests. This lesson shows how to keep prompts in versioned template files or a registry, record the prompt version, model and parameters on every response, and change prompts through pull requests, evals in CI, staged rollout and easy rollback.",
 ["LLMOps","PromptEngineering"], ["prompts as code","prompt versioning","prompt templates","prompt registry","prompt management","Langfuse prompts","LLM change management","LLMOps"])
