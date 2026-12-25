# Think step by step: reasoning models and when to ask for steps

A jacket costs 2,000. The shop takes 25% off, and then a further 10% off the sale price. What do you pay? Ask an assistant in a hurry and it may say 1,300, as if the two discounts simply add up to 35%. The real answer is 1,350. The model didn't lack knowledge. It rushed. Modern assistants often get this one right, but the habit you learn here matters more on longer problems.

## Why multi-step problems go wrong

A language model writes its answer one word at a time. Each new word builds on the words before it. If the first thing it writes is a quick guess at the final number, everything after that is built on the guess. There is no going back to fix it.

That is fine for quick facts and rewriting. It goes wrong on problems with several steps: maths, logic, planning, and comparisons with many conditions.

Asking for the steps is like asking a student to show their working. It catches the slip before the final answer.

## Chain-of-thought prompting

*Chain-of-thought prompting* means asking the model to work through the problem step by step before it gives the final answer. You can add a simple line:

- "Work through this step by step, then give the final answer on its own line."

Now the model writes the steps first. Each step becomes part of the text it builds on, so the final answer rests on worked steps instead of a guess.

For the jacket:

1. 25% off 2,000 is 500, so the sale price is 1,500.
2. 10% off 1,500 is 150, so the final price is 1,350.
3. Final answer: 1,350.

## Reasoning models do this on their own

Today's assistants also have **reasoning models**, often called **thinking modes**. ChatGPT, Claude, Gemini and Microsoft Copilot all offer one, usually as a switch or a menu choice next to the message box. A reasoning model works through the problem internally before it answers. You may see a short summary of its thinking, or just a "thinking" indicator.

The trade-off:

- It is **slower**: it can take noticeably longer before the answer starts.
- It **uses more of your limits**: on free and paid plans alike, thinking modes usually count more heavily. Check the current plan page for details.
- It is **more careful** on hard, multi-step problems.

## When to use a thinking mode

| Use a thinking mode | Use the normal mode |
|---|---|
| Multi-step maths and money questions | Quick facts |
| Planning a schedule or a project | Rewriting or shortening text |
| Tricky comparisons with many conditions | Simple formatting |
| Writing or fixing code | Short friendly replies |

A simple test: if you would need a pen and paper to solve it yourself, a thinking mode, or a request for steps, will probably help.

## Ask for the working, then check it

A neat chain of steps looks convincing. It can still contain a wrong step, such as a slip in a multiplication or a condition it ignored. The steps help because you can now check them one by one.

- Read each step and ask: does this follow from the one before?
- **Verify numbers with a calculator or a spreadsheet.** Don't trust the arithmetic just because it is written out.
- If a step is wrong, point to it: "Step 2 is wrong: the 10% applies to the sale price." Then ask for the rest again.

## A useful pattern

For any problem with several steps, try this three-part request:

> First list what you need to know, then solve, then check your answer against the question.

The first part makes the model collect the facts and conditions. The second does the working. The third catches answers that solve a slightly different question from the one you asked.

## Worked example: planning a staff rota

You ask: "Four staff, each can work at most three days, and the shop opens six days a week with two people per day. Is that possible?"

A quick answer might say "yes" without counting. With the pattern:

1. *What we need*: 6 days × 2 people = 12 shifts. Capacity: 4 staff × 3 days = 12 shifts.
2. *Solve*: capacity equals need, so it is possible only if every person works exactly three days.
3. *Check*: the question asked whether it is possible, so the answer is yes, with no spare capacity for sick days.

The third step adds the detail that matters: no room for anyone being off.

## Try it

1. Ask an assistant the jacket question in normal mode, with no extra instructions. Note the answer. Modern assistants often get this one right; if yours does, try a longer problem, such as the staff rota.
2. Ask again, adding "Work through this step by step, then give the final answer on its own line."
3. Switch on a thinking mode and ask once more. Note how long it takes.
4. Check the number with a calculator, and record the results in your AI notes.

There is nothing to clean up.

## Common mistakes

- **Using a thinking mode for everything.** It is slower and uses more of your limits for no gain on simple tasks.
- **Trusting the steps because they look neat.** Check each one, and check the numbers.
- **Asking for steps but not for a clear final answer.** Ask for the final answer on its own line.

## Key terms

- **Chain-of-thought prompting**: asking a model to work through steps before the final answer.
- **Reasoning model** or **thinking mode**: a model that works through a problem internally before answering.
- **Multi-step problem**: a task where each step depends on the one before.
