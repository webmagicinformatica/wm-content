# Generating useful tests: edge cases, not tautologies

You ask an assistant to "write tests for `line_total`". Seconds later you have ten green tests and a nice coverage number. Then a customer buys exactly ten units and doesn't get the bulk discount. None of the ten tests noticed. They were written by reading the code, so they agreed with the code, bug included.

Assistants are fast at writing tests. Whether those tests find bugs depends on what you ask for and how you check them.

## The trap: tests that restate the code

When an assistant generates tests from the implementation, it asserts what the code does today. If the code says `quantity > 10` where the rule says "10 or more", the generated test will happily expect no discount at 10 units. The test is a **tautology**: it is true because it repeats the code, not because it checks the requirement.

Signs of a tautological test:

- The expected value is computed the same way the code computes it, often by calling the same helper.
- Inputs are "comfortable" values in the middle of the range, never at an edge.
- Every test passed the first time it ran, on code you haven't checked.

## Generate from the requirement instead

Give the assistant the rule, not just the function, and name the cases you want. For example:

```text
Write pytest tests for line_total from this rule: lines of 10 or more units get
10% off; money is Decimal rounded half up to cents. Cover: 9 and 10 units (the
boundary), a price that rounds at half a cent, a very large quantity, and a
quantity of 0 (Line should reject it). Expected values must come from the rule,
worked out by hand, not by calling the code under test.
```

Cases worth naming, depending on the code:

| Kind | Examples |
|---|---|
| Boundaries | just below, at and just above a limit (9, 10, 11 units) |
| Empty and huge | empty list, empty file, a very long string, a very large number |
| Invalid input | negative quantity, unknown code, missing column |
| Errors | the exception type and message you expect |
| Time | time zones, the last day of a month, a leap day |
| Rounding | half a cent, many small amounts added together |

## Parametrised tests keep many cases readable

Ten cases don't need ten functions. `pytest.mark.parametrize` runs one test body over a table of inputs and expected results, and reports each row separately.

```python
@pytest.mark.parametrize("amount, percent, expected", [
    (Decimal("10.00"), 0, Decimal("10.00")),    # no discount
    (Decimal("10.00"), 100, Decimal("0.00")),   # full discount
    (Decimal("2.25"), 10, Decimal("2.03")),     # 2.025 rounds half up
])
def test_apply_discount_cases(amount, percent, expected):
    assert apply_discount(amount, percent) == expected
```

The table is easy to review: you can check each row against the rule in a few seconds. Ask the assistant for this style when it suits.

## Check that a test can fail

A test that cannot fail protects nothing. After an assistant adds tests, break the code on purpose and watch:

1. Change one thing, for example `>= 10` to `> 10`.
2. Run the tests. At least one should go red, and it should be the one about that rule.
3. Undo the change (`git restore` the file, or undo in the editor).

This is a small, manual version of **mutation testing**, where a tool makes many such changes for you. If no test fails, the tests are missing that case, whatever the coverage report says.

## Worked example

Two tests for the bulk discount, one generated from the code and one from the rule:

```python
def test_line_total_matches_formula():          # restates the code
    line = Line("A1", Decimal("2.00"), 3)
    assert line_total(line) == money(line.unit_price * line.quantity)


def test_ten_units_get_ten_percent_off():       # from the rule
    assert line_total(Line("A1", Decimal("2.00"), 10)) == Decimal("18.00")
```

Change `quantity >= 10` to `quantity > 10` in `line_total`. The first test still passes: it uses three units and recomputes the answer with the same `money()` call. The second test fails, because 10 units should cost 18.00. Only the second one was worth keeping.

## Coverage and mocks

- **Coverage is a hint, not a goal.** A coverage report shows which lines ran, not whether anything checked the result. Use it to find untested code, then write tests for the rules there. A test that runs a line without asserting anything raises coverage and catches nothing.
- **Mock only at the edges.** Replace things outside your code, such as the network, the clock or a payment provider. If a test mocks your own functions, it tests the mocks. Assistants tend to over-mock, so check for it.

## Keep the style consistent

Put your test conventions in the instruction file (`AGENTS.md` or your tool's equivalent): where tests live, how to run them, naming, "use parametrize for tables of cases", "expected values come from the spec". Every session then writes tests that look like the rest of the project, and review gets faster.

## Try it

1. Pick a function with a clear rule in a project you own.
2. Ask your assistant for tests from the rule, naming the boundary, empty, invalid and rounding cases you want.
3. Read each expected value and check it against the rule by hand.
4. Break the code on purpose, run the tests, and confirm the right test fails. Restore the code with `git restore`.
5. Delete any test that never fails when you break its rule.

## Common mistakes

- Asking for "tests for this file" with no rule, so the tests describe the current behaviour.
- Treating a coverage percentage as proof that the code is tested.
- Mocking your own code until the test checks nothing real.
- Accepting expected values the assistant computed by calling the function under test.

## Key terms

- **Tautological test**: a test that is true because it repeats the code, so it cannot catch the code's bugs.
- **Boundary value**: an input at or next to a limit, where off-by-one bugs live.
- **Parametrised test**: one test body run over a table of inputs and expected results.
- **Mutation testing**: changing the code on purpose to check that the tests notice.
