# Few-shot prompting: show examples, get better results

You ask an assistant to sort customer messages into complaint, question or praise. It labels some of them well, explains others in long paragraphs, and invents a fourth label called "feedback". Your instruction was clear to you. It wasn't clear enough to the model. The quickest fix is often not more words, but a few examples.

## What few-shot prompting is

There are three ways to ask:

- **Zero-shot**: just the instruction. "Sort this message into complaint, question or praise."
- **One-shot**: the instruction plus one worked example.
- **Few-shot**: the instruction plus two to five worked examples.

An *example* here is a pair: an input and the exact output you want for it. The model reads your examples and copies the pattern: the format, the length, the tone and the judgement.

Few-shot prompting is like showing a new colleague three finished reports before asking for the fourth. They copy what they see.

Examples show what words alone struggle to describe:

- **Tone**: friendly but brief, formal, playful.
- **Length**: one word, one line, three sentences.
- **Format**: a label only, a table row, a fixed set of fields.
- **Edge cases**: what to do with a message that is both a question and a complaint.

## What makes a good set of examples

- **Realistic.** Use the kind of input the model will really see, not perfect textbook cases.
- **Varied.** Cover each label or kind of answer, with different lengths and wording.
- **One tricky case.** Include an example that sits on the boundary, with the answer you want.
- **Clearly marked.** Label each one ("Example 1: Input ... Output ...") and then mark the real task ("Now this one: Input ..."). Otherwise the model can confuse your examples with the real task.
- **Short.** Long examples use more of your limits and give the model more surface details to copy.

## The risk: copying surface details

The model copies everything it sees, not just what you meant. If every example output is "complaint", it may answer "complaint" every time. If every example is three sentences long, every answer will be too. If all your examples mention delivery, it may assume every message is about delivery.

So vary your examples, keep them short, and make sure the labels are balanced.

## Worked example: sorting customer messages

Here is a complete few-shot prompt:

```text
Sort each customer message into one label: complaint, question or praise.
Reply with the label only.

Example 1
Input: My order arrived with a cracked lid.
Output: complaint

Example 2
Input: Do you deliver on Sundays?
Output: question

Example 3
Input: Fast delivery and lovely packaging.
Output: praise

Example 4
Input: The tea arrived late again. Can I get a refund?
Output: complaint

Now this one
Input: Loved the new green tea, thank you.
Output:
```

What each part does:

- The first two lines are the instruction, including "label only", which stops long explanations.
- Examples 1, 2 and 3 show each label once.
- Example 4 is the tricky case: it contains a question, but you want it treated as a complaint. The example teaches that judgement without a long rule.
- "Now this one" marks the real task clearly.

The answer comes back as a single word: praise.

Now the bad version. Imagine three examples, all about broken items, all labelled "complaint". Send "Do you deliver on Sundays?" and the model may still answer "complaint", because that is the only output it has seen. The fix is to replace one or two examples so each label appears at least once.

## Few-shot for style

Examples also work for your own voice. Paste two of your past emails and say: "Here are two emails I wrote. Write a new one in the same voice, telling the team the office is closed on Friday." The model picks up your greeting, your sentence length and your sign-off far better than if you tried to describe them.

## When to stop adding examples

If three good examples don't fix the output, more examples rarely help. Usually one of two things is wrong:

- **The instruction is unclear.** Rewrite it: say what the labels mean and what to do with mixed cases.
- **The task is too big.** Split it. For example, first ask for the label, then in a second step ask for a reply draft.

## Try it

1. Open an assistant and send a zero-shot request: "Sort this into complaint, question or praise: Is the shop open on Monday?"
2. Send the few-shot prompt above, with your own new message at the end.
3. Change all three examples to "complaint" and send a question. See whether the label follows the examples.
4. Save the good version in your AI notes as a template, with the blank marked.

There is nothing to clean up.

## Common mistakes

- **All examples with the same answer.** The model learns to repeat it.
- **Examples that look like the real task.** Mark them clearly.
- **Very long examples.** They use more of your limits and get copied too closely.
- **Ten examples to fix an unclear instruction.** Fix the instruction instead.

## Key terms

- **Zero-shot**: a prompt with only the instruction.
- **One-shot**: a prompt with one worked example.
- **Few-shot**: a prompt with two to five worked examples.
- **Example**: an input paired with the exact output you want.
- **Edge case**: an unusual or borderline input that a rule doesn't obviously cover.
