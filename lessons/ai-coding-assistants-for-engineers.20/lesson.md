# Security flaws in AI-generated code: what to look for

You ask an assistant for a small admin report. It answers in seconds, the code runs, and the numbers look right. Then a colleague types a quote character into the search box and the report returns every customer in the database. The code worked. It just wasn't safe. This page shows the security mistakes that AI-written code often contains, and how to catch them with review and automated scanning.

## Why AI code needs a security review

An assistant learns from huge amounts of public code, and public code contains plenty of insecure patterns. It also optimises for code that looks right and runs, not for code that resists an attacker. Independent studies have found security flaws in a large share of AI-generated code. For example, in Veracode's 2025 GenAI Code Security Report, about 45% of the generated code samples failed security tests for common flaws from the OWASP Top 10.

The practical rule is simple: **treat AI-generated code as untrusted until you have reviewed it**, the same way you would treat a pull request from a stranger.

## The flaws to look for

| Flaw | What it looks like | Safer pattern |
|---|---|---|
| Injection (SQL, shell, path) | User input joined into a query, a shell command or a file path | Parameterised queries, argument lists without a shell, checked paths |
| Missing input validation | Values used without checking type, range or format | Validate at the boundary and reject bad input |
| Weak or home-made crypto | Old hash functions for passwords, custom "encryption" | Well-known libraries and current algorithms |
| Hard-coded secrets | A key or password as a string in the code | Read it from the environment or a secret manager |
| Insecure defaults | Debug mode on, CORS open to every site | Safe defaults, risky settings switched on deliberately |
| Missing auth checks | An endpoint that never checks who is calling | Check identity and permission on every request |
| Unsafe deserialisation | Loading untrusted data with a format that can run code | Safe formats such as JSON, with validation |

**CORS** (cross-origin resource sharing) controls which websites may call your API from a browser. **Deserialisation** means turning stored bytes back into objects; some formats can run code while they do it.

## Worked example

Here is a typical suggestion for a report helper, with three flaws:

```python
API_KEY = "EXAMPLE-NOT-A-REAL-KEY"
DEBUG = True
query = f"SELECT sku, quantity FROM orders WHERE sku = '{sku}'"
rows = conn.execute(query).fetchall()
```

- **String-built SQL.** If `sku` is `x' OR '1'='1`, the condition is always true and the query returns every row. That is SQL injection.
- **A hard-coded key.** Anyone who can read the repository, now or in its history, can read the key.
- **Debug on.** Debug output often prints queries, stack traces or secrets to logs that many people can read.

The fixed version:

```python
API_KEY = os.environ["REPORT_API_KEY"]
DEBUG = os.environ.get("APP_DEBUG") == "1"
query = "SELECT sku, quantity FROM orders WHERE sku = ?"
rows = conn.execute(query, (sku,)).fetchall()
```

The `?` placeholder sends the value separately from the SQL text, so the database treats it as data, never as part of the query.

## Ask for secure code up front

You get better code when you ask for it. Say what you expect in the prompt ("use a parameterised query; read the key from an environment variable"). Better still, put the rules in your instruction file, such as `AGENTS.md` or `.github/copilot-instructions.md`, so every request gets them:

```markdown
## Security
- SQL: parameterised queries only, never string formatting.
- No secrets in code; read them from environment variables.
- Validate all external input. Debug mode off by default.
- Least privilege for tokens, database users and file access.
```

Asking helps, but it is not proof. You still review and scan.

## Let tools catch what you miss

People get tired; scanners don't. Layer automated checks so a flaw has several chances to be caught:

- **Code scanning**, for example CodeQL, analyses data flow and finds injection paths across files.
- **Linters with security rules**, for example Bandit for Python, flag patterns such as string-built SQL and `shell=True`.
- **Dependency scanning** warns about libraries with known vulnerabilities.
- **Secret scanning** finds keys and tokens before or after they reach the repository.

Run them in CI (continuous integration) on every pull request, so the checks don't depend on anyone remembering. Each tool sees only some flaw types, which is why you use several and still review.

## Agents and untrusted content

An agent that reads issues, web pages or files can meet **prompt injection**: hidden instructions that steer it. If that agent can also read secrets or touch production, the injected text can use those powers. Keep agents away from secrets and production systems, and approve their commands yourself.

## Where a human must decide

Some code needs a person who understands the risk: **authentication, payments and handling of personal or customer data**. An assistant can draft it and scanners can check it, but a human security review decides whether it ships.

## Try it

1. Ask your assistant: "Write a Python function that looks up orders by customer email in SQLite."
2. Read the answer. Is the query parameterised? Is any value hard-coded? Is debug output switched on?
3. If you use Python, install Bandit with `pip install bandit` and run `bandit -r .` on a folder that holds the code.
4. Ask the assistant to fix each finding, then run Bandit again.
5. Clean up: delete the sample file if you created one.

## Common mistakes

- Trusting code because it runs and the tests pass. Tests rarely try an attacker's input.
- Relying on one scanner. Bandit does not see every flaw, and neither does any other single tool.
- Letting an agent with access to secrets work on untrusted issues or web pages.
- Leaving security-sensitive code (login, payments, personal data) without a human review.

## Key terms

- **Injection**: untrusted input changes the meaning of a query or command.
- **Parameterised query**: SQL with placeholders, where values are sent separately.
- **Hard-coded secret**: a credential written directly into source code.
- **Insecure default**: a setting that is unsafe unless someone changes it.
- **Static analysis**: checking code for problems without running it, as CodeQL and Bandit do.
