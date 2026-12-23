# Hallucinated packages and the software supply chain

You ask an assistant how to speed up JSON parsing in a Python service. It answers confidently: "Run `pip install fastjson-utils`." The name sounds reasonable. You are one keystroke away from installing it. But does that package exist? And if it does, who put it there? This page explains why assistants invent package names, how attackers use that, and the checks that keep your dependencies safe.

## Why assistants invent packages

A language model predicts likely text. A package name that *sounds* right, such as a familiar word plus `-utils`, can be very likely text even when no such package exists. This is called a **package hallucination**.

It is not rare. A USENIX Security 2025 study of 16 code-generating models found hallucinated packages in at least 5.2% of samples from commercial models and 21.7% of samples from open-source models. The same invented names often came back when the question was asked again, which makes them predictable.

## Slopsquatting: turning hallucinations into attacks

Public package registries such as PyPI (for Python) and npm (for JavaScript) let anyone publish a package under an unused name. An attacker can:

1. collect package names that assistants often invent,
2. register those names with malicious code inside,
3. wait for a developer, or an agent, to install one.

This is called **slopsquatting**. It is a close relative of **typosquatting**, where attackers register misspellings of popular packages. Installing a package can run code on your machine straight away, so one careless install can expose your files, tokens and network.

## Check before you install

Before you install any package an assistant suggests, ask five questions. On PyPI, the project page answers most of them; npm package pages have the same information.

| Question | Where to look |
|---|---|
| Does it exist? | Search the registry for the exact name |
| Is it the one you meant? | Compare the name with the official docs of the library you want; watch for small spelling differences |
| Who maintains it? | Maintainers, project links and the source repository |
| How widely is it used? | Dependents, stars and downloads; a well-known project with real users |
| When was it last released? | Release history: a long history is reassuring; one brand-new release is a warning |

From the terminal, `pip index versions <name>` lists the published versions of a Python package, and `npm view <name>` shows a JavaScript package's details. If the name does not exist, `pip` prints `ERROR: No matching distribution found`.

## Worked example

Back to `fastjson-utils`. Imagine you check it on the package index and see:

- one release, published a few days ago,
- no link to a source repository,
- a maintainer with no other projects.

That is three warnings. You refuse the install. Then you ask a better question: do you need a new package at all? Python's standard library already includes `json`, and for most services it is enough. If you really need faster parsing, pick a well-known library that your team has approved, after the same checks.

## Agents that install packages on their own

An agent in a terminal can run `pip install` or `npm install` itself. If it hallucinates a name, the malicious package runs before you see it. So:

- **Require approval for install commands.** Don't put package managers on an agent's auto-approve list.
- **Read the package name** in every approval prompt as carefully as you would read a command that deletes files.
- **Run agents in a sandbox or container** where an unexpected install cannot reach your real credentials.

## Controls that protect the whole team

- **Lock files and pinned versions.** A lock file records the exact version of every dependency, so everyone installs the same thing and a new release cannot slip in unnoticed. In Python, `pip freeze > requirements.txt` pins what is installed; in JavaScript, `npm ci` installs exactly what `package-lock.json` says.
- **A private mirror or allow list.** Many companies route installs through an internal registry that only serves approved packages. Use it where your company has one.
- **Dependency scanning and alerts.** Tools such as Dependabot, `pip-audit` and `npm audit` compare your dependencies with databases of known vulnerabilities and warn you, often with the version that fixes the problem.
- **Prefer what you already have.** The standard library or an already-approved dependency is usually the safest choice when it is enough.

```bash
# Python: pin what you installed, then audit it
pip freeze > requirements.txt
pip-audit -r requirements.txt

# JavaScript: install exactly what the lock file says, then audit
npm ci
npm audit
```

Each audit prints the packages with known vulnerabilities, or reports that it found none.

## Try it

1. Ask your assistant for a package to do a small task, such as parsing dates or reading YAML files.
2. Before installing it, look it up on pypi.org or npmjs.com. Answer the five questions from the table.
3. Run `pip index versions` with a made-up name such as `fastjson-utils`, and note the error.
4. Ask the assistant whether the standard library can do the same task.
5. If you install anything for practice, do it in a virtual environment (`python -m venv .venv`), then clean up by deleting the `.venv` folder.

## Common mistakes

- Installing a package because the name sounds right.
- Letting an agent auto-approve `pip install` or `npm install`.
- Checking only that a package exists. A slopsquatted package exists too.
- Adding a new dependency for something the standard library already does.
- Skipping the lock file, so each install can pull a different version.

## Key terms

- **Package hallucination**: an assistant suggests a package that does not exist.
- **Slopsquatting**: registering names that assistants hallucinate, with malicious code inside.
- **Typosquatting**: registering misspellings of popular package names.
- **Lock file**: a file that records the exact version of every dependency.
- **Software supply chain**: everything your code depends on to build and run, including third-party packages.
