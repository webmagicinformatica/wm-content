# What the assistant actually sees: context, indexing and retrieval

You ask an assistant why an order total is one cent off. It answers with general advice about floating point numbers and never mentions your code, because it never saw your code. Once you know what an assistant can see, you can make sure it sees the right things.

## What the model knows

A language model has two sources of information when it answers:

- **Its training data.** Languages, libraries and common patterns, learned before a cut-off date. This is general knowledge, and it does not include your private repository.
- **The context window for this request.** The context window is all the text the model reads before it answers: your message, the earlier chat, and whatever the tool adds. It has a limit, measured in tokens.

Nothing else reaches the model. If the tool did not put a file into the context, the model cannot read it, however capable the model is. Asking about code it cannot see is like asking a colleague on the phone to fix a bug in a file you haven't sent them: you get sensible general advice that may not fit your code at all.

## Where context comes from

The tool (the IDE extension, the terminal agent or the web app around the model) builds the context. Common sources:

| Source | How it gets in |
|---|---|
| Current file and cursor | IDE assistants usually include the open file and the code around the cursor |
| Your selection | Selected lines are sent with the request |
| Open tabs | Some tools include related code from other open files |
| Files you mention | You attach them: in VS Code type `#` and pick a file or symbol; many terminal agents use `@` before a file name |
| Workspace or codebase search | The tool searches your files and includes the best matches |
| A remote index | For repositories hosted on GitHub, Copilot can search an index of the repository |
| Terminal output and tool results | The error from the last command, test results, a web page the tool fetched |

All of this must fit into one context window, so the tool chooses what to include and what to leave out. Many chat views show a **references** list under the answer: it tells you which files were actually used.

## Agents gather their own context

An agent works differently. Instead of waiting for you to attach files, it decides what it needs and fetches it with tools: it lists folders, searches for a function name, opens files, runs the tests and reads the output.

This is powerful, but it has a cost. Every file it reads and every command output it sees uses **tokens** (on plans that count usage, that is your allowance or your bill), takes **time**, and fills the context window. A precise request saves the agent from exploring.

## Why answers go wrong

Most poor answers come from one of three context problems:

1. **The right file was not in context.** The model guessed from general patterns.
2. **Stale context.** In a long chat, messages about an old approach or an old version of the code are still in the window and pull the answer back towards them.
3. **Too much irrelevant context.** Very large files and dozens of search hits bury the few lines that matter.

## Habits that help

- **Point at the exact files and symbols.** Name the function, attach the file, paste the failing test or the error.
- **Start a new chat for a new task.** A fresh chat drops old, misleading messages.
- **Keep files small and well named.** Short, clearly named files are easy to find and cheap to include.
- **Summarise long sessions.** When a useful session is getting long, ask for a short summary of decisions and open questions, then start a new chat with it.

## Keeping files out of context

Sometimes you want files kept out.

- **Ignore files.** Many tools skip files listed in `.gitignore` when they search, and some tools have their own ignore file. The names and rules differ, so check your tool's documentation.
- **Deny rules.** Claude Code can block reading files such as `.env` with deny rules in `.claude/settings.json`.
- **Copilot content exclusion.** Admins can exclude paths from Copilot in repository or organisation settings. This is a feature of the Copilot Business and Enterprise plans.

Know the limits. GitHub states that content exclusion is not a security boundary, and the same is true of ignore files: an agent that can run shell commands may still read a file another way. Keep real secrets out of the repository and out of the agent's environment.

## Worked example

The `shoplite` project has a failing test: `money(Decimal("2.675"))` returns `2.67` instead of `2.68`. Compare two prompts in Copilot Chat:

```text
Why is the total wrong?
```

```text
In #file:shoplite/pricing.py, money(Decimal("2.675")) returns 2.67,
but test_money_rounds_half_up in tests/test_pricing.py expects 2.68.
Explain the cause first. Don't change the tests.
```

The first gives the model nothing to read, so the answer is generic. The second names the file, the function, the input, the failing test and the expected value. The tool attaches the file, the model reasons about the real code, and the limit ("don't change the tests") is part of the context too. Check the references list under the answer to confirm `pricing.py` was used.

## Try it

1. Open any small project in VS Code with Copilot Chat (or your usual assistant).
2. Close all editor tabs and ask a question about one function without naming its file. Note the answer and its references.
3. Start a new chat, open the file, select the function and ask again. Compare the two answers and the references lists.
4. Ask once more, this time attaching the file with `#` and pasting an error or test result.
5. Clean up: nothing was created; close the chats if you like.

## Common mistakes

- Assuming the assistant "knows the repository" because it is open in the editor.
- Correcting the same long chat again and again instead of starting a fresh one.
- Attaching every file "just in case", which hides the important lines.
- Treating an ignore file or content exclusion as protection for secrets.

## Key terms

- **Context window:** the text a model reads for one request, limited in tokens.
- **Retrieval:** finding relevant code by search or an index and adding it to the context.
- **Index:** a prepared, searchable copy of a codebase, kept locally or on a server.
- **Content exclusion:** a Copilot Business and Enterprise setting that hides chosen paths from Copilot; not a security boundary.
