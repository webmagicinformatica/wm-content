# Plan first, then build: specs, task lists and small steps

You ask an agent to add a bulk discount to a pricing module. Ten minutes later it has edited six files, renamed a helper, changed the rounding and added two tests that pass for the wrong reason. Each change looks reasonable on its own. Together they are a diff you can't review with confidence, built on an approach you never agreed to.

The fix is not a cleverer prompt. It is a different order of work: agree on the plan first, then build it in small steps that you check one at a time.

## Why agents go wrong on big tasks

An agent that can edit files starts acting as soon as it has a reading of your request. On a small task that is fine. On a bigger one, its first guess about the approach becomes code within seconds, and every later edit builds on that guess. By the time you see the result, a wrong early decision is spread across many files. Undoing it costs more than the task saved.

A plan step moves that decision to the cheapest possible moment: before any file changes.

## Plan first: what a plan should contain

Ask for a plan only, and say so plainly: "Plan only. Don't edit any files yet." A useful plan has four parts:

- **Files to change**: which files and functions, and which ones stay untouched.
- **Steps**: a numbered task list, each step small enough to test and commit on its own.
- **Tests**: what will prove each step works, including edge cases.
- **Risks and questions**: what could break, and anything the assistant is unsure about.

Then read the plan the way you would read a colleague's design note. Correct anything wrong: "Use the existing `apply_discount`, don't write a new one", or "Step 3 changes a public function, leave it out." Ask for a revised plan if the changes are large. A plan costs a few hundred words to read. A wrong implementation costs a review, a revert and a second attempt.

## Plan modes and plain plan prompts

Many tools now have a mode built for this:

- **Claude Code** has a plan mode (press Shift+Tab to cycle into it). The agent reads files and proposes a plan, and does not edit until you approve.
- **GitHub Copilot in VS Code** has a **Plan** agent in the chat's agent picker. It researches the task, may ask clarifying questions, and writes a step-by-step plan that you can hand to the Agent to implement. **Ask** mode answers questions without editing files, which also works for a plan.
- **Other terminal agents** offer similar modes or read-only settings. Menus change often, so check each tool's documentation.

You don't need a special mode. "Plan only, don't edit any files" works in any chat. The difference is enforcement: a plan mode stops the tool from editing, while a plain prompt relies on the model following your request. For risky work, prefer the mode.

## A short spec file for bigger work

When a change takes more than one sitting, or more than one person, write the plan's starting point down as a short spec file and keep it in the repository, for example in `docs/specs/`:

```markdown
# Bulk discount

## Problem
Customers who buy many units of one product should pay less.

## Acceptance criteria
- A line with 10 or more units gets 10% off its line total.
- A line with 9 units pays full price.
- Existing tests still pass.

## Out of scope
- Order-level discounts and coupons.
```

A spec does three things a chat message can't. It survives a new chat, so you can attach it to every session. It records what you agreed, for reviewers and for your future self. And the **out of scope** list stops the assistant from "helpfully" doing extra work.

## Build in small steps

With an agreed plan, work through it one step at a time:

1. Ask for one step only.
2. Run the tests.
3. Review the diff, every line.
4. Commit with a message that names the step.
5. Move to the next step.

Small steps keep each diff short enough to read properly. Each commit is a safe point: if step 4 goes wrong, you go back to step 3 instead of starting over. The git history also tells reviewers the story of the change.

## When to stop and do it yourself

An assistant is a tool, not an obligation. Stop and take over when:

- it keeps circling: the same failing test after several specific corrections;
- the change needs judgement it doesn't have, such as a trade-off between teams or a product decision;
- the fix is a few lines you already understand, and explaining it would take longer than typing it.

Even then, the plan and the spec are still useful. They are now your own checklist.

## Try it

1. In a small repository, pick a change that touches at least two files.
2. Write a five-line spec: problem, acceptance criteria, out of scope. Save it in `docs/specs/`.
3. Open your assistant's plan mode, or start a chat with "Plan only. Don't edit any files." Attach the spec.
4. Read the plan. Correct at least one step, and ask for the revised plan.
5. Build the first step only, run the tests, review the diff and commit.
6. Clean up: if this was only practice, delete the branch or reset the commits you made.

## Common mistakes

- Letting the agent edit before you have read any plan.
- Accepting a plan without reading it, which only moves the problem.
- Asking for all the steps at once after the plan is agreed.
- Skipping the test run or the diff review "because the step is small".
- Keeping the spec only in a chat, where the next session can't see it.

## Key terms

- **Plan mode**: a tool mode where the assistant reads and proposes, but does not edit files.
- **Spec**: a short file that states the problem, the acceptance criteria and what is out of scope.
- **Task list**: the numbered steps of a plan, each small enough to test and commit.
- **Out of scope**: work the change must not include.
