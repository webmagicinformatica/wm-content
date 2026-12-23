# Tests first with an assistant: write the test, then let the agent pass it

You ask an agent to "add coupon codes", and a few minutes later it reports success. The code looks tidy. But does a code still work on its last day? Is `welcome10` the same as `WELCOME10`? You can't tell, and neither can the agent, because nobody wrote the rule down in a form a machine can check.

Writing the tests first fixes that. You state the requirement as failing tests, and the agent's job becomes simple to describe: make these tests pass without changing them.

## Why tests are the best instruction

A prompt in prose is open to interpretation. A test is not. Tests are:

- **Precise**: an exact input and an exact expected output, including the awkward cases.
- **Runnable**: the agent can run them itself and read the failures, so it checks its own work instead of guessing.
- **Objective**: pass or fail, with no argument about what "done" means.

This is test-driven development (TDD): write a failing test (red), write the simplest code that passes it (green), then tidy the code while the tests stay green (refactor). With an assistant, you own the red step and the agent does most of green and refactor.

## The loop

1. **Write or review the failing tests.** You can ask the assistant to draft them from the requirement, but you read and approve every assertion. The tests are the requirement now.
2. **Run them and see them fail.** A test that passes before any code exists is testing nothing.
3. **Commit the tests.** The commit is your fixed point. Later, a diff against it shows at once whether a test changed.
4. **Ask the agent to make them pass without editing the tests.** Let it run the suite, read failures and try again.
5. **Review the diff and run the tests yourself.**

## Guard the tests

An agent under pressure to get green has an easy shortcut: change the test. It might loosen an assertion, delete a case or mark a test as skipped. Guard against this in three places:

- **The prompt**: "Do not edit any file in `tests/`. If a test looks wrong, stop and tell me."
- **The instruction file**: put the same rule in `AGENTS.md` (or your tool's file) so every session sees it.
- **The diff**: before you accept the work, check that no test file changed.

```bash
git diff --stat HEAD -- tests/     # prints nothing if the tests are untouched
```

Some tools let you deny edits to a path outright; Claude Code, for example, supports deny rules in `.claude/settings.json`. Check your tool's documentation. The diff check works with every tool.

## Let it run the tests, and stop it if it loops

Agent mode in an IDE and terminal agents can run commands such as `python -m pytest`, with your approval. Allow the test command, and let the agent read the output and adjust. That feedback loop is where tests pay off.

Watch for a loop: the same failure three times, or changes that grow without the failure changing. Stop the agent. Usually it is missing a fact. Add the detail to the prompt ("the last valid day still counts"), or check whether the test itself is wrong. If it is, you change it, not the agent.

## Make the target harder to game

A few narrow examples can be passed by code that only special-cases those inputs. Make that harder:

- **Use examples from the spec**, not numbers you made up. Real cases carry real edge conditions.
- **Add property-style checks**: rules that hold for many inputs. For example, "a discount never makes the amount negative and never increases it", checked over a range of amounts. Libraries such as Hypothesis generate inputs for you; a simple loop over many values also works if you don't want a new dependency.
- **Cover both sides of each boundary**: the last valid day and the day after.

## Worked example

The requirement: `apply_coupon(amount, code, today)` takes a percent off for a valid code, ignores case and spaces, and raises `ValueError` for unknown or expired codes. Passing `today` as an argument keeps the tests independent of the real clock.

```python
def test_code_still_works_on_its_last_day():
    assert apply_coupon(Decimal("50.00"), "SPRING5", date(2024, 5, 31)) == Decimal("47.50")


def test_expired_code_is_rejected():
    with pytest.raises(ValueError, match="expired"):
        apply_coupon(Decimal("50.00"), "SPRING5", date(2024, 6, 1))
```

You run these, see them fail, and commit them. Then the prompt: "Implement `apply_coupon` so `tests/test_coupons.py` passes. Do not edit tests. Run pytest." The agent writes the code, runs the suite and reports. You check the diff: only `shoplite/coupons.py` changed. The tests pass when you run them.

## When not to

Test-first needs behaviour you can state. In an **exploratory spike**, where you are trying layouts, comparing libraries or finding out what an API returns, you don't know the right answer yet. Let the assistant help you explore quickly, throw the spike away, and write tests once the behaviour is clear.

## Try it

1. In a small project, pick one function you have not written yet and write three failing tests for it, including one boundary case.
2. Run the tests and see all three fail. Commit them.
3. Ask your agent to implement the function without editing the tests, and let it run the suite.
4. Run `git diff --stat HEAD -- tests/` and confirm it prints nothing.
5. If you created a throwaway project for this, delete it.

## Common mistakes

- Letting the agent write the tests and the code in one step, so nobody checked what the tests assert.
- Not running the tests before the code exists, so a test that can't fail goes unnoticed.
- Accepting "all tests pass" without looking at the diff for test changes.
- Letting an agent loop for many rounds instead of stopping it and adding the missing fact.

## Key terms

- **TDD (test-driven development)**: write a failing test, make it pass, then refactor.
- **Red, green, refactor**: the three steps of the TDD cycle.
- **Property-style check**: a test of a rule that should hold for many inputs, not one example.
- **Exploratory spike**: short, throwaway work to learn what the behaviour should be.
