# Why AI gives you generic answers

Type "Write an email to a client about the delay" into any AI assistant and you will get a tidy email. It apologises, mentions "unforeseen circumstances", promises to keep the client updated and signs off warmly. It is grammatically perfect, and you cannot send it. It does not name the project, the reason, the new date or what the client should do next.

This is the most common frustration people have with AI at work, and it has a simple cause.

## How the assistant fills the gaps

An AI assistant is built on a **language model**: software trained on a huge amount of text to predict a likely next piece of text. When you send a prompt, it writes the answer that best fits what you asked, based on patterns it has learned.

That works brilliantly when the request is clear. When the request has gaps, the model still has to write something, so it fills each gap with the most typical guess. Who is the client? A typical client. What caused the delay? Typical causes. What tone? A typical polite tone.

Add up all those typical guesses and you get the average answer: the one that fits anyone, and so fits nobody well. The assistant is not being lazy. It is doing exactly what you asked, and you asked for something general.

## What only you know

The details that turn a generic answer into a useful one are almost always things only you know:

| What only you know | Example for the delay email |
|---|---|
| **Who it is for** | Arjun Mehta, operations head at Northwind Traders, who is direct and short on time |
| **What it is for** | Keep his trust and get his approval for a new delivery date |
| **What has already happened** | The supplier missed a shipment; this is the second delay this quarter |
| **What good looks like** | Under 150 words, one clear new date, one question for him to answer |
| **What to avoid** | No vague phrases like "unforeseen circumstances", no discount offer |

None of this is in the model's training. It cannot guess the name of your client, the history of your project or your company's rules about discounts. Even assistants that remember past chats, which some can now do if you allow it, only know what you have told them before. They still cannot know today's situation unless you say it.

## The fix is the right details, not more words

When answers disappoint, people often try one of two things. They write much longer prompts, full of background that does not matter. Or they search for magic phrases that are supposed to unlock better answers.

Neither is the real fix. A long prompt full of the wrong details is still missing the right ones. And there is no special phrase that tells the model who your client is. What helps is a short set of the right details, the ones in the table above. Write them normally, in plain sentences. You do not need capital letters or dramatic wording to make the assistant pay attention.

## The new-colleague test

Here is a quick test for any prompt before you send it:

> If a capable new colleague got this request, would they need to ask you questions first?

Imagine handing "write an email to a client about the delay" to someone who joined last week. They would immediately ask: which client, which project, why the delay, what is the new date, how formal should it be? Every question they would ask is a gap the AI will fill with a guess.

If the colleague could do the job without asking anything, your prompt is probably good enough. If not, add the answers to their questions.

## A habit worth building: ask what it needs

You do not have to spot every gap yourself. You can ask the assistant to find them:

```text
I need to write an email to a client about a project delay.
Before you write anything, list the questions you would need
answered to write this well for my situation.
```

The assistant will usually list the same questions a good colleague would ask. Answer them, then ask for the draft. This takes a minute and saves several rounds of fixing a generic draft.

## Worked example

**Lazy prompt:** "Write an email to a client about the delay."

**Result:** a polite, vague apology that could be sent by any company to any client.

**Better prompt:** "Write a short email to Arjun Mehta, operations head at Northwind Traders. Our supplier missed a shipment, so the delivery of his office chairs moves from 10 March to 24 March. This is the second delay this quarter, so acknowledge that plainly. He is direct and busy: keep it under 150 words, give the new date clearly and ask him to confirm by Friday whether the new date works. Do not offer a discount."

**Result:** an email you could send after a quick read. The model did not get smarter. It simply stopped guessing.

## Try it

1. Take the one-line request you tried earlier, or write a new one with made-up details.
2. Run the new-colleague test: write down three questions a new colleague would ask.
3. Ask the assistant to list the questions it would need answered.
4. Compare its list with yours, answer the questions, and ask again. Notice what changes.

## Common mistakes

- Blaming the tool when the prompt left every important detail out.
- Adding pages of background instead of the few details that change the answer.
- Hunting for magic phrases or writing in capital letters for emphasis.
- Assuming the assistant remembers your situation because it remembered something once.

## Key terms

- **Language model**: the software behind an AI assistant; it writes the most likely answer based on patterns in text it has learned from.
- **Generic answer**: a response built from typical guesses, so it fits anyone and nobody in particular.
- **New-colleague test**: asking whether a capable new colleague could do the task from your prompt without asking questions first.
- **Memory**: a feature in some assistants that keeps facts from past chats, which you can usually view, edit or turn off.
