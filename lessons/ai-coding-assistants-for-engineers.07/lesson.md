# Completions and inline edits: when to accept, edit or reject

You type `def bulk_` and pause. Grey text appears after the cursor: a whole function, ten lines long, with a docstring and a loop. Pressing Tab takes a fraction of a second. Reading those ten lines takes longer. The habit you build at that moment, read first or accept first, decides whether completions save you time or quietly add bugs.

## How completions decide what to suggest

An inline completion, sometimes called ghost text, is the assistant predicting what you are about to type. It uses the code around your cursor: the current file, nearby lines, and in many editors other open files. It has no idea what you intend beyond what that code shows.

So you steer it with the code itself:

- **Good names.** `apply_bulk_discount` suggests more than `calc2`.
- **A clear comment** just above the cursor: `# 10% off when quantity is 10 or more`.
- **A function signature with types**: `def line_total(line: Line) -> Decimal:` tells it the inputs and the return type.

If the suggestions are poor, improve the signal before you blame the tool.

## Accept all, accept part, cycle or reject

Editors give you more than one way to take a suggestion. In VS Code with GitHub Copilot, for example:

| Action | Default key (Windows and Linux) |
|---|---|
| Accept the whole suggestion | Tab |
| Accept the next word | Ctrl+Right Arrow |
| See the next or previous alternative | Alt+] or Alt+[ |
| Reject it | Esc, or keep typing |

macOS uses Cmd or Option instead of Ctrl or Alt. Hovering over the suggestion shows a small toolbar with the same actions. Other editors and plugins have similar commands, and key bindings change, so check your editor's documentation.

Accepting **part** of a suggestion is often the best choice. Take the first line you agree with, then keep typing and let it suggest again from your direction.

Copilot in VS Code also offers **next edit suggestions**. Instead of completing the line you are on, it predicts the next edit you are likely to make, for example the matching change three lines down after you rename a variable. An arrow in the gutter shows where the suggestion is. You can jump to it and accept it with Tab, or ignore it.

## Inline edits for a selected block

Sometimes you want to change code that already exists. Select a block and open inline chat (Ctrl+I in VS Code, Cmd+I on macOS). Type a short instruction:

- "add type hints"
- "handle the empty list case"
- "use `apply_discount` instead of the hard-coded 0.9"

The editor shows the result as a diff in place, with buttons to accept or discard it. This keeps the request small and the review small. The same prompting rules apply: a clear goal and constraints such as "don't change the signature" give better edits.

## Worked example: steer, read, then accept

You start with a comment and a typed signature:

```python
# 10% off the line when quantity is 10 or more
def line_total(line: Line) -> Decimal:
```

The ghost text suggests:

```python
    total = line.unit_price * line.quantity
    if line.quantity >= 10:
        total = total * Decimal("0.9")
    return total
```

It looks right, but read it against your project. This project rounds every amount through `money()` and has an `apply_discount` helper. The suggestion uses neither. So accept the first line word by word, then type the rest yourself or ask inline chat to "use `money()` and `apply_discount`". Then the edit matches the project's conventions.

## Reject fast

Some suggestions are wrong in ways you can spot quickly. Reject them without a second thought when they:

- **invent APIs**: a method or parameter that doesn't exist in the library or your code. It can look completely plausible, because the model predicts likely text, not checked facts;
- **change behaviour you didn't ask for**: a different default, a removed check, a new exception;
- **don't match the project style**: floats where the project uses `Decimal`, a new dependency, different naming.

When you are not sure whether a function exists, check the documentation or jump to its definition before you accept.

## The danger of accepting by reflex

Tab is easy to press. After a few hundred good suggestions, it becomes a reflex. That is exactly when a wrong comparison (`>` instead of `>=`) or an invented method slips in. Read every line you accept as if a colleague had typed it into your file. You are the author of every accepted line, and you answer for it in review.

## Turning completions off where they distract

Completions don't help everywhere. In prose files such as Markdown, or when you are thinking through a hard problem, they can interrupt. In VS Code you can turn them off for one language from the Copilot icon in the status bar, or for several in settings:

```json
"github.copilot.enable": {
  "*": true,
  "markdown": false,
  "plaintext": false
}
```

Turning completions off doesn't turn off chat or inline edits.

## Try it

1. In any Python file, type a comment and a typed function signature, and wait for a suggestion.
2. Accept only the first word or line, then keep typing and watch the next suggestion change.
3. Cycle through the alternatives and pick the one that fits your project best.
4. Select a small function and ask inline chat to "add type hints". Review the diff and accept or discard it.
5. Clean up: delete the practice function, or discard the changes with `git restore <file>`.

## Common mistakes

- Pressing Tab by reflex and reading the code later, or never.
- Accepting a whole suggestion when only its first line was right.
- Trusting a method name because it looks plausible.
- Using inline edits for large changes, where a plan and small steps work better.

## Key terms

- **Inline completion (ghost text)**: a grey suggestion after the cursor that you accept or ignore.
- **Partial accept**: taking a suggestion word by word or line by line.
- **Next edit suggestion**: a prediction of your next edit elsewhere in the file.
- **Inline chat (inline edit)**: an instruction applied to a selected block, shown as a diff to accept or discard.
