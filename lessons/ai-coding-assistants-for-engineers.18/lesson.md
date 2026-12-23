# Debugging with AI: reproduce, hypothesise, verify

The nightly report job crashed. You paste "the report is broken, fix it" into the chat, and the assistant offers a confident patch. It wraps the calculation in `try`/`except` and returns zero. The job runs again. Three weeks later someone asks why some orders show an average price of 0.00.

The assistant did what you asked: it made the error go away. Debugging well with an assistant means asking for something different: help finding the cause, which you then confirm before anything is fixed.

## Give evidence, not a summary

An assistant can only reason from what you give it. "It's broken" gives it nothing. Give it:

- **The full error and stack trace**, copied exactly, from the first line to the last. The file names and line numbers in the middle are often the most useful part.
- **The input** that triggers it: the command, the request or the data row.
- **What you expected** to happen instead.
- **What changed recently**: a deploy, a new data source, an upgraded package, a new caller.

In an agent that can read the repository, also point it to the files involved. Never paste secrets or customer data into the prompt; replace them with made-up values that still trigger the bug.

## Reproduce first

Before you ask anyone, human or AI, to fix a bug, make it happen on demand. The best reproduction is a **failing test**. The next best is a **one-line command** that shows the error.

A reproduction does three jobs. It proves the bug is real, it gives the assistant something to run, and it tells you, without argument, when the bug is gone.

## Ask for ranked hypotheses, not a fix

Instead of "fix it", ask:

```text
Here is the trace, the input and what I expected. Don't change any code yet.
Give me up to three hypotheses for the cause, most likely first, and for each
one a quick check that would confirm or rule it out.
```

This keeps you in charge of the diagnosis. The assistant is good at listing plausible causes quickly; you are better placed to check which one is true in your system. A ranked list also shows when the assistant is guessing: if the top hypothesis has no check, ask for one.

## Verify the cause

Run the checks. The usual tools:

- **A log line** at the point of failure, printing the values that matter (`len(lines)`, the order id, the row as parsed).
- **A debugger breakpoint**, so you can inspect variables when the code stops there. In Visual Studio Code, click left of a line number to set one, then run the test under the debugger.
- **A quick one-liner** in the terminal that loads the input and prints what the code sees.

Only when one hypothesis is confirmed and the others are ruled out do you move on to the fix. Remove temporary log lines afterwards.

## Beware fixes that hide the symptom

Some fixes make the error disappear and leave the cause in place. Reject them:

- **Catching and ignoring the error**: `except Exception: pass`, or returning a default such as 0 or an empty list.
- **Special-casing the test input**: `if order_id == "ORD-1042": ...`, or code that checks for the exact value in the reproduction.
- **Changing the test** so it expects the wrong behaviour.

A real fix changes the behaviour for the whole class of inputs and says clearly what should happen, even if that means raising a clear error.

## Keep the reproduction as a regression test

The failing test you wrote to reproduce the bug stays in the suite after the fix. It is now a **regression test**: if the bug ever comes back, it fails. Commit it with the fix, and say the cause in the commit message.

## Worked example

`average_unit_price(lines)` crashes for one order with `ZeroDivisionError: division by zero`.

```python
def average_unit_price(lines: list[Line]) -> Decimal:
    units = sum(l.quantity for l in lines)
    return money(sum(l.unit_price * l.quantity for l in lines) / units)
```

You give the assistant the trace, the order id and the expected result, and ask for hypotheses. It ranks them:

1. The order has no lines, so `units` is 0.
2. A line has a quantity of 0.
3. The wrong order is loaded.

You add a log line before the division, printing the order id and `len(lines)`. It prints 0: every line of that order had been refunded and filtered out. Hypothesis two is ruled out, because `Line` already rejects quantities below 1.

Now you decide what an empty order means (here, a clear `ValueError`) and write the reproduction as a test:

```python
def test_average_unit_price_of_empty_order():
    with pytest.raises(ValueError, match="no lines"):
        average_unit_price([])
```

It fails with `ZeroDivisionError`. The agent adds `if not lines: raise ValueError("order has no lines")`, the test passes, and it stays as a regression test.

## Try it

1. Take a bug you have seen recently, or break a small function on purpose.
2. Write a failing test or a one-line command that reproduces it.
3. Give your assistant the full trace, the input, what you expected and what changed, and ask for ranked hypotheses with a check for each.
4. Confirm one with a log line or a breakpoint before any fix.
5. Let the assistant fix it, keep the test, and remove the temporary logging. If you broke code on purpose, restore it with `git restore`.

## Common mistakes

- Pasting a one-line summary of the error instead of the full trace.
- Accepting the first fix without knowing the cause.
- Letting the agent "fix" the bug by catching the exception or matching the test input.
- Deleting the reproduction once the bug is fixed.

## Key terms

- **Stack trace**: the list of function calls that were active when the error happened, ending with the error itself.
- **Reproduction**: a test or command that makes the bug happen on demand.
- **Hypothesis**: a possible cause, with a check that can confirm or rule it out.
- **Regression test**: a test that keeps a fixed bug from coming back.
