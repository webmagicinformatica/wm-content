# Stop saying 'make it better': how to iterate with AI

You ask an assistant for an email to a supplier about a late delivery. The draft is close, but not right. You type "make it better". The new version is longer, more formal, and has lost the one sentence you liked. Two more rounds of "better" and you are further away than when you started.

## Why "make it better" fails

"Better" gives the model nothing to aim at. It doesn't know whether you wanted it shorter, firmer, friendlier or clearer, so it changes things at random. Sometimes it improves. Often it just changes.

**Specific feedback** names what to change and why:

- **Length**: "Cut it to under 100 words."
- **Reader**: "Rewrite it for the finance team, not the supplier."
- **A missing point**: "Add that we need a new delivery date by Friday."
- **Tone**: "Polite but firm. Remove the apology in the first line."

## The loop

Good results usually come from a short loop, not one perfect prompt:

1. **Draft**: get a first version.
2. **Review against your goal**: who is it for, and what must it achieve?
3. **Give one to three specific changes.** More than three at once and some get lost.
4. **Repeat** until it meets the goal.

Say what to keep, too. "Keep the opening, rewrite the last paragraph" protects the parts that already work. Without it, the model may rewrite everything.

## Let the AI help you review

Two useful moves before you write feedback yourself:

- **Ask for a self-critique against your criteria.** "Check this draft against these three goals: clear ask, under 120 words, polite but firm. List where it falls short, then revise."
- **Ask what it needs to know.** "What questions do you need answered to make this better?" The model may ask for the order number, the original delivery date, or what you want the supplier to do. Answering those questions often improves the draft more than any style feedback.

## Branch instead of piling on

Long chats with many corrections drift. Earlier instructions get mixed with later ones, and the model can return to a version you rejected.

- **Edit your earlier prompt** instead of adding another correction. Most assistants let you edit a message you sent and send it again. This creates a new branch of the conversation from that point, without the failed attempts.
- **Start fresh with a summary** when the chat has drifted. Write a short summary of what you want and the best version so far, and paste it into a new chat.

## Save what works

When you reach a version you are happy with, look at what made it work and save the final prompt in your AI notes as a **template**, with the blanks marked:

> Write an email to [reader] about [problem]. Tone: polite but firm. Under [number] words. Include: [the ask] and [the deadline]. No apology in the first line.

Next time, you fill in the blanks and get a good first draft immediately.

## Know when to stop

Iterating has a cost: your time. When the remaining changes are small and you know exactly what you want, **make them by hand**. Changing two words yourself is faster than explaining the change to the model.

## Worked example: the supplier email

Round 1, the draft: a friendly email, 180 words, that apologises for "any confusion" and never asks for a new date.

Vague feedback, "make it better", gives a 220-word version, now very formal, and still no date.

Specific feedback instead:

> Three changes. 1) Cut it to under 100 words. 2) Remove the apology: the delay is theirs, not ours. 3) Ask for a confirmed delivery date by Friday. Keep the first sentence.

Round 2 is 90 words, firm, with a clear ask. One more round: "Add the order number 4471 after the first sentence." Done. You save the prompt as a template.

## Try it

1. Ask an assistant for a short email about a real everyday problem, such as a late delivery or a meeting change.
2. Reply "make it better" once, and note what changed.
3. Go back to the first draft by editing your "make it better" message. Replace it with three specific changes, and say what to keep.
4. Ask the assistant to check its draft against your goals and revise.
5. Save the final prompt in your AI notes as a template with the blanks marked.

There is nothing to clean up.

## Common mistakes

- **Vague feedback**: "better", "more professional", "punchier" with no detail.
- **Ten changes in one message.** Some get lost. Give one to three.
- **Not saying what to keep.** The good parts get rewritten.
- **Fighting a drifting chat.** Edit the earlier prompt or start fresh with a summary.
- **Iterating forever.** Finish small changes by hand.

## Key terms

- **Iteration**: improving an answer in rounds of feedback.
- **Specific feedback**: feedback that names what to change and why.
- **Self-critique**: asking the model to check its own draft against your criteria.
- **Branching**: editing an earlier message to try again from that point.
- **Template**: a saved prompt with blanks to fill in next time.
