# Refactoring, tuning runtimes and patching vulnerabilities with a coding agent

Picture a support app with three problems. The search page is slow. The ticket module is hard to read. The security scan shows warnings. You could ask a coding agent to "fix everything". It would likely return one huge diff that nobody can review safely.

A coding agent reads your repository, plans, edits files and runs commands. That makes it good at three kinds of maintenance work:

- **refactoring** (changing structure, not behaviour)
- **tuning a slow path**
- **patching application-layer vulnerabilities**

All three only go well when you shape the task and check the result.

## Give the agent a task it can't misread

A good task brief has three parts.

- **A precise goal.** "Move the price calculation out of the order handler into its own function" is precise. "Clean up billing" is not.
- **Constraints.** These are what the agent must not do. For example: don't change the public interface, don't add dependencies, and only touch files in one folder.
- **A test that proves success.** The existing tests must pass before and after. A new test must show that the goal is met.

Without the test, the agent decides for itself when it is done. Its idea of done may not match yours.

```text
Goal: fix the SQL injection in find_ticket() in app.py.
Constraints: keep the function signature; no new dependencies; edit app.py only.
Success: python3 -m pytest -q passes, including test_injection_returns_nothing.
```

## Refactor in small steps

Refactoring means changing the structure of code without changing what it does. The risk is a change in behaviour that nobody notices. So ask the agent to work in a loop:

1. Make one small change, such as a rename or extracting a function.
2. Run the full test suite (all of the project's tests).
3. If a test fails, fix or undo that one step.
4. If everything passes, commit and take the next step.

Small commits make a bad step easy to find and easy to revert. They also make the final diff easy to read. A diff is the line-by-line list of what changed.

## Tune a slow path: measure first

Don't let anyone guess, you or the agent, which part is slow. Run a **profiler**, a tool that records how long each function takes. In Python, the built-in `cProfile` module does this:

```bash
python3 -m cProfile -s cumtime app.py
```

The output lists functions sorted by cumulative time. The few functions at the top are the **hot path**. Give that report to the agent. Ask it to propose an optimisation for that path only, and to explain why the change is faster. If it can't point to the profiler output, treat the idea as a guess.

Then profile again with the same input. The change counts only if the numbers improve and the tests still pass.

## Patch vulnerabilities, then re-scan

Application-layer vulnerabilities usually come in two forms.

| Problem | Typical fix | Proof |
|---|---|---|
| Vulnerable dependency (a library with a known flaw) | Upgrade that one library to the fixed version | Tests pass and the scanner no longer reports it |
| Injection bug (user input treated as code) | Parameterised query or proper escaping | A test with malicious input fails before and passes after |

For Python dependencies, `pip-audit` is one open scanner:

```bash
python3 -m pip install --user pip-audit
pip-audit -r requirements.txt
```

It lists each vulnerable package with the versions that fix it. Ask the agent to upgrade one package at a time and run the tests, because a new version can change behaviour. Then re-run the scan. The patch is finished only when the scan is clean for that issue and the tests are green.

## Worked example: an injection bug

This function pastes user input straight into SQL:

```python
def find_ticket(conn, ticket_id):
    sql = f"SELECT * FROM tickets WHERE id = '{ticket_id}'"
    return conn.execute(sql).fetchone()
```

If a user sends `x' OR '1'='1`, the query matches every row. The agent's fix uses a parameterised query, so the database receives the id as data and never as part of the command:

```python
def find_ticket(conn, ticket_id):
    sql = "SELECT * FROM tickets WHERE id = ?"
    return conn.execute(sql, (ticket_id,)).fetchone()
```

The test that proves it:

```python
import sqlite3
from app import find_ticket

def test_injection_returns_nothing():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tickets (id TEXT, subject TEXT)")
    conn.execute("INSERT INTO tickets VALUES ('T-1', 'Login fails')")
    assert find_ticket(conn, "T-1")[1] == "Login fails"
    assert find_ticket(conn, "x' OR '1'='1") is None
```

The test fails on the old code and passes on the new code.

## Review the diff: what stays with you

The agent can write the change, run the tests and explain its reasoning. You still review the diff. Check three things:

- **Behaviour:** Is it unchanged where it should be? Was any test edited or deleted just to make it pass?
- **Security:** Did a new risk appear, such as a logged secret, a widened permission or a disabled check?
- **Licences:** If the agent added a library or copied code, does the licence fit your project?

The accountability for a merged change stays with the person who approves it.

## Try it

1. Open Cloud Shell in your lab project and create a folder:

   ```bash
   mkdir agent-patch-demo && cd agent-patch-demo && git init
   ```

2. Save the vulnerable `find_ticket` function above as `app.py`. Save the test above as `test_app.py`. Use the Cloud Shell Editor or `nano`.
3. Install pytest and run the tests:

   ```bash
   python3 -m pip install --user pytest
   python3 -m pytest -q
   ```

   You should see one failed test: the injection test.
4. Commit the starting point:

   ```bash
   git add . && git -c user.name=lab -c user.email=lab@example.com commit -m "start"
   ```

5. Start your coding agent, for example with `gemini` for Gemini CLI. Give it the task brief shown earlier. Approve its edits only after reading them.
6. Run `python3 -m pytest -q` yourself. You should see the test pass. Read `git diff` and confirm that only `app.py` changed.
7. Clean up: `cd .. && rm -rf agent-patch-demo`.

## Exam tips

- When a scenario asks how to prove a refactor kept behaviour, look for existing tests passing after each small step. The agent's own summary is not proof.
- For a slow-path question, the first step is to measure with a profiler, not to rewrite code the team guesses is slow.
- A dependency patch is complete when the tests pass and the re-run scan is clean for that issue.
- Injection bugs are fixed with parameterised queries and proven with a malicious-input test.
- The human who approves the diff is accountable for behaviour, security and licence questions, not the agent.

## Key terms

- **Refactoring:** changing the structure of code without changing its behaviour.
- **Test suite:** all the automated tests for a project.
- **Profiler:** a tool that measures where a program spends its time.
- **Hot path:** the small part of the code where most of the time goes.
- **Injection bug:** user input that is treated as part of a command, such as SQL.
- **Parameterised query:** a query where input is passed separately as data.
- **Diff:** the line-by-line list of changes between two versions.
