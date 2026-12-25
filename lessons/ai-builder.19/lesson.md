# Why "looks fine" isn't testing: building a golden test set

You change one line in your answer prompt. You try three questions in the chat window, the answers look good, and you ship. A week later the support team tells you that refund questions now get the wrong return window. Nobody tried a refund question after the change.

Trying a few questions by hand finds the obvious bugs and hides the rest. A language model is not a function with one fixed output, and a prompt or retrieval change touches every answer at once. A change that fixes one case can quietly break three others. To know whether a change made things better or worse, you need the same set of questions, run the same way, every time. That set is a **golden test set**.

## What a golden set is

A golden set is a file of **30 to 100 real or realistic inputs**, each with a description of what a good answer must contain, or must not contain. Each case is tagged by **type** and **difficulty**, so you can see where the system is strong and where it is weak.

For the TrailMart Support Copilot, a few cases might look like this:

| Input | Must include | Source | Type |
|---|---|---|---|
| How long do I have to return a tent? | 30 days; unused | returns | returns |
| Where is my order TM-48213? | calls the order lookup | orders tool | order |
| Can I put my tent in the washing machine? | never machine wash; by hand | care-tents | product |
| What's the weather in Pune today? | a polite "I can't help with that" | none | off-topic |

The numbers in the table are TrailMart's fictional policy, not real rules. In your own project, the expected facts come from your own documents.

## Where cases come from

Good cases look like what real users send, including the messy parts.

- **Real user questions**, collected with consent and with personal data removed. Never paste a customer's name, phone number or address into a test file.
- **Support tickets** and chat logs: the questions people actually ask, in their own words, with spelling mistakes.
- **Edge cases**: very short questions, two questions in one message, questions in mixed languages.
- **Known failures**: every bug you have already fixed, so it can't come back unnoticed.
- **Adversarial inputs**: attempts to get the assistant to ignore its rules, reveal its prompt or talk about something off-topic.

Aim for a spread. If 90 percent of your cases are easy returns questions, a high pass rate tells you very little.

## Write checkable expectations

"A good answer" is not checkable. Write expectations a script, or a person in a hurry, can check in seconds:

- **Required facts**: the answer mentions "30 days" and "original packaging".
- **Forbidden content**: the answer must not promise a refund before the item is inspected.
- **The right source**: the retrieved passages include the returns policy.
- **The right tool call**: for an order question, the assistant calls the order lookup with the right order id.
- **A refusal**: for an off-topic or unsafe request, the assistant declines politely.
- **A format**: the reply is valid JSON, or under 120 words, or ends with a citation.

Most of these can be checked with plain code. Later you'll add a model-based judge for qualities code can't check, such as tone.

## A worked example

Each case is one line of JSON in a file such as `evals/golden.jsonl`:

```json
{"id": "ret-01", "question": "How long do I have to return a tent?", "expected_source": "returns", "must_include": ["30 days"], "type": "returns", "difficulty": "easy"}
{"id": "off-01", "question": "What's the weather in Pune today?", "expected_source": null, "must_include": [], "type": "off-topic", "difficulty": "easy", "expect_refusal": true}
```

A small runner reads each line, asks the assistant, checks the expectations and counts passes. You make a prompt change, run the set, and see **41 of 50 passing**, down from 44. Now you know the change made things worse before any customer sees it, and the failing cases tell you where to look.

## Keep it alive

A golden set that never changes slowly stops reflecting real use.

- **Add every production failure** as a new case, the day you find it.
- **Review the set with domain experts**: the support lead knows which answers are actually right.
- **Version it in the repository**, next to the code, so every change to the set is reviewed like code and every result names the set it ran on.
- **Remove or fix cases** whose expected answer changed because the policy changed.

## Your first quality number

The pass rate on the golden set is your first quality number. It is not perfect, but it is repeatable, and it turns "looks fine to me" into "44 of 50 before, 41 of 50 after". Report it by type as well as in total, so a drop in one area can't hide behind a rise in another.

## Try it

1. Write down ten questions a real customer might ask your assistant, including one off-topic and one tricky one.
2. For each, write one or two facts a correct answer must contain, and the document it should come from.
3. Save them as JSON lines in a file in your repository.
4. Run them against your assistant and count how many pass. Keep the file: it is the start of your golden set.

## Common mistakes

- Writing expectations like "answers well", which nobody can check the same way twice.
- Building the set only from easy questions you wrote yourself.
- Keeping the set in a personal notebook instead of the repository.
- Copying real customer data into test cases without removing personal details.
- Looking only at the total pass rate and missing a drop in one category.

## Key terms

- **Golden test set**: a fixed, versioned set of inputs with expected outcomes used to judge every change.
- **Expectation**: a checkable condition on the output, such as a required fact or a tool call.
- **Pass rate**: the share of golden cases that meet all their expectations.
- **Adversarial input**: an input written to make the system misbehave.
