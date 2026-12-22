# Reviewing AI-written code: a checklist that catches real bugs

An assistant has just finished a change. The chat says it added an export feature, handled the errors and wrote a test. The tests pass. It all sounds finished. Then you open the diff and find a function option that does not exist, an assertion that now checks almost nothing, and an error handler that hides every failure.

AI-written code fails in its own, quite predictable ways. A short checklist, used every time, catches most of them.

## You are the author of record

When you merge a change, you own it. It does not matter whether you typed it, a colleague typed it or an agent wrote it. If it breaks production, "the AI wrote it" is not an answer anyone will accept, and it should not be one you accept from yourself.

That changes how you review. You are not checking whether the assistant tried hard. You are checking whether you would put your name on this code.

## Read the diff, not the chat

The chat is the assistant's description of what it did. The diff is what it actually did. They often differ.

- Start with the list of changed files. Is every file one you expected to change?
- Read every hunk (a block of changed lines). Was each change asked for?
- Look for changes outside the task: a reformatted file, a renamed variable, a test that was edited.

In Visual Studio Code, the Source Control view shows the diff of each file. In a terminal, use `git diff` for unstaged changes and `git diff --staged` for staged ones. On a pull request, use the **Files changed** tab.

## The checklist

| Check | What to ask |
|---|---|
| Does it do what was asked? | Every requirement, and nothing extra |
| Invented APIs or options | Does each function, parameter and flag really exist? |
| Edge cases and errors | Empty input, zero, huge values, missing files, bad data |
| Tests that really test | Would the test fail if the code were wrong? |
| Security | Input checked, auth kept, no secrets, no injection |
| Dependencies added | Is each new package needed, real and approved? |
| Style and naming | Does it match the project and its instruction file? |
| Dead code | Unused imports, parameters and branches |

## Typical AI mistakes

Assistants make some mistakes far more often than people do:

- **Plausible but wrong library calls.** A parameter name that looks right but belongs to another library, or to nothing at all.
- **Silently changed behaviour.** A default value changed, a rule skipped, or a helper function bypassed with a copy of its logic.
- **Weakened or deleted tests.** When a test fails, an agent may change the test instead of the code. Check every change to a test file.
- **Over-broad exception handling.** A bare `except:` or `except Exception` that turns real failures into silence.
- **Copied patterns that don't fit.** Code that is common on the internet but wrong for your project, such as a shell command where your code base uses a library call.

## A worked example

You asked for a function that saves an order as JSON with sorted keys. The diff contains three findings:

```diff
-    data = json.dumps(order, sort_keys=True)
+    data = json.dumps(order, sort=True)

-    assert total == Decimal("22.50")
+    assert total is not None

+    except:
+        return None
```

- **Invented option.** `json.dumps` has `sort_keys`, not `sort`. The call raises a `TypeError` when it runs.
- **Weakened test.** The old assertion checked a value. The new one passes for any result except `None`.
- **Bare except.** It catches the `TypeError` above and returns `None`, so the bug is hidden and the weakened test still passes.

Each problem on its own is easy to miss. Together, they make broken code look finished.

## Run it

Reading finds the problems that need judgement. Tools find the rest quickly.

1. **Run the tests.** All of them, not only the new ones.
2. **Run the linter** (a tool that flags suspicious code, such as unused imports) and a **type checker** if your project uses one.
3. **Try the feature by hand.** Call the function, open the file it writes, use the screen it changed.

Passing tests prove only what the tests check. That is why "tests that really test" is on the checklist.

## Let the assistant critique, then verify

You can ask the assistant to explain its change or to review it as a strict reviewer. This often finds real problems, and it is cheap. But the explanation is also generated text: it can be fluent and wrong. Check each claim against the code, the documentation or a test before you rely on it.

## Try it

1. Create a file `review_me.py` with this content:

   ```python
   import json


   def save(order, path):
       try:
           with open(path, "w") as f:
               f.write(json.dumps(order, sort=True))
           return True
       except:
           return False


   print(save({"b": 2, "a": 1}, "order.json"))
   ```

2. Before running it, review it with the checklist and write down what you find.
3. Run `python review_me.py`. It prints `False`, with no error message.
4. Delete the `try:` line and the two `except` lines, and fix the indentation. Run it again: you now see `TypeError` with "unexpected keyword argument 'sort'".
5. Change `sort=True` to `sort_keys=True` and run it again. It prints `True`, and `order.json` contains `{"a": 1, "b": 2}`.
6. Clean up: delete `review_me.py` and `order.json`.

## Common mistakes

- Trusting the chat summary and not opening the diff.
- Accepting a change because the tests pass, without asking what the tests check.
- Skipping changes to test files because they "are only tests".
- Asking the assistant whether its code is correct and treating its answer as proof.

## Key terms

- **Author of record**: the person who merges a change and is accountable for it.
- **Diff**: the exact lines added and removed by a change.
- **Hunk**: one block of changed lines inside a diff.
- **Linter**: a tool that flags suspicious or unused code without running it.
- **Bare except**: an exception handler that catches every error, including ones you never meant to hide.
