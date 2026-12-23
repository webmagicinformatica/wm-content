# Lab: Write an AGENTS.md and Copilot instructions, and see the answers change

**Goal:** ask Copilot Chat two questions about `shoplite`, add a project instruction file (`AGENTS.md`) and a Copilot instructions file that points to it, then ask again in a new chat and see the answers use your project's own commands and rules.

**Where and cost:** GitHub Codespaces in your browser, on your own `ai-assist-lab` repository, about 12 minutes. It uses GitHub Copilot Free (monthly limits apply; a few chat questions are plenty) and a little of your free monthly Codespaces allowance for personal accounts (check GitHub's current billing docs). Nothing here needs a credit card.

**Before you start:** continue in your `ai-assist-lab` Codespace from the lab where you created the repository. Open it from github.com/codespaces if it is stopped. In the terminal (**Terminal > New Terminal** if none is open), make sure you are on an up-to-date `main` with no uncommitted changes:

```bash
git switch main
git pull
git status
```

`git status` should say `nothing to commit, working tree clean`.

## Step 1: Ask before the project has instructions

1. Open Copilot Chat: click the **Copilot** icon at the top of the window and choose **Open Chat**, or press `Ctrl+Alt+I` (`Ctrl+Cmd+I` on a Mac).
2. In the mode picker under the chat box, choose **Ask**.
3. Type this question and press Enter:

   ```text
   How do I run the tests in this project, and how should I add a new discount rule to the pricing code?
   ```

4. Save the answer so you can compare later. In the terminal run `code /tmp/answer-before.md`, paste the whole answer into the new editor tab and save it (`Ctrl+S`). The file is outside the repository, so it will not be committed.

Read the answer critically. AI output varies, but without instructions it is often generic: it may suggest plain `pytest` or `unittest`, use `float` for prices, skip `money()`, or not mention where tests go. Don't apply any code it suggests; a later lab builds a discount rule step by step.

## Step 2: Create AGENTS.md

Make sure the terminal is in the repository root (the prompt shows `/workspaces/ai-assist-lab`), then paste this whole block:

```bash
cat > AGENTS.md <<'EOF'
# AGENTS.md

Instructions for AI coding assistants working on `shoplite`, a small Python package (standard library only) for order pricing and CSV import.

## Setup
- Python 3.10 or later. The package has no runtime dependencies.
- Install the test tool: `pip install pytest`

## Test
- Run all tests from the repository root: `python -m pytest`
- Run one file: `python -m pytest tests/test_pricing.py -q`
- Tests live in `tests/`, one file per module (`tests/test_<module>.py`).
- Before you say a change is done, run `python -m pytest` and report the result.

## Layout
- `shoplite/pricing.py`: `Line`, `money()`, `line_total()`, `apply_discount()`, `order_total()`
- `shoplite/csv_import.py`: `parse_csv()` and the `python -m shoplite.csv_import FILE` command
- `data/`: sample CSV files

## Style
- Money is always `Decimal`, never `float`, and every money result goes through `money()`.
- Keep functions small, with type hints on parameters and return values.
- Use only the standard library and follow the existing code style.

## Don't
- Don't add new dependencies without asking first.
- Never edit or delete tests to make them pass; fix the code instead.
- Never put secrets, keys or passwords in code, tests or this file.
EOF
```

Prefer the editor? In the **Explorer** view, click **New File...**, name it `AGENTS.md`, and paste everything between the `cat` line and the final `EOF` line.

Every line is a fact about this project that an assistant could not guess. That is the test for anything you add later.

## Step 3: Create the Copilot instructions file

Copilot reads `.github/copilot-instructions.md` with every chat request in this repository. Keep the facts in `AGENTS.md` and let this file point there, repeating only the key rules:

```bash
mkdir -p .github
cat > .github/copilot-instructions.md <<'EOF'
# Copilot instructions for shoplite

Follow the project rules in `AGENTS.md` at the repository root. The key rules:

- Run the tests with `python -m pytest` from the repository root; tests live in `tests/`.
- Money is `Decimal`, never `float`, and goes through `money()` in `shoplite/pricing.py`.
- Don't add dependencies without asking. Never edit tests to make them pass.
- Keep functions small, with type hints.
EOF
```

Editor alternative: **Explorer > New File...**, type `.github/copilot-instructions.md` as the name (VS Code creates the folder), and paste the content.

Check both files and that nothing else changed:

```bash
cat .github/copilot-instructions.md
git status
python -m pytest
```

`git status` lists `AGENTS.md` and `.github/` as untracked. pytest still shows `1 failed, 4 passed`: you changed no code, and the rounding bug is fixed in a later lab.

## Step 4: Ask again in a new chat

1. In the Chat view, click **New Chat** (the **+** icon at the top). A new chat matters: the old one still holds the first answer in its context.
2. Check the mode is still **Ask**, and send exactly the same question as in Step 1.
3. Under the answer, expand the **references** line (for example "Used 1 reference") and look for `copilot-instructions.md` in the list.
4. Compare with your saved answer: run `cat /tmp/answer-before.md` in the terminal.

What to look for in the new answer: it uses `python -m pytest`, puts tests in `tests/test_pricing.py`, keeps prices as `Decimal` and routes results through `money()`, and mentions not adding dependencies or changing tests. The wording will differ from run to run; the project's facts should not.

If `copilot-instructions.md` is not in the references, open **Settings** (`Ctrl+,`), search for `instruction files`, and make sure the option to use instruction files in chat is turned on. Setting names change; see the VS Code docs on custom instructions.

If you use Claude Code or Codex CLI instead of Copilot, ask the same question there: Codex reads `AGENTS.md`, and Claude Code reads it when the project has no `CLAUDE.md`.

## Step 5: Commit and push

1. Open the **Source Control** view (the branch icon in the left bar).
2. Hover over **Changes** and click **+** (**Stage All Changes**). Only `AGENTS.md` and `.github/copilot-instructions.md` should be staged.
3. Message: `Add AGENTS.md and Copilot instructions`, then click **Commit**.
4. Click **Sync Changes** to push to `main`.

Terminal fallback:

```bash
git add AGENTS.md .github/copilot-instructions.md
git commit -m "Add AGENTS.md and Copilot instructions"
git push
```

The push output ends with a line like `main -> main`.

## Check your work

- On github.com, your `ai-assist-lab` repository shows `AGENTS.md` at the root and `.github/copilot-instructions.md` on `main`.
- The second answer uses the project's own test command (`python -m pytest`) and conventions (`Decimal` through `money()`, tests in `tests/`), and its references list the instructions file.
- `git status` is clean, and `python -m pytest` still shows `1 failed, 4 passed`.

## Clean up

Nothing to clean up; keep both files for the next labs, because the agents you use later will read them. The saved answer in `/tmp` is outside the repository and can stay or go. Stop the Codespace if you take a break: on github.com/codespaces, click **...** next to it and choose **Stop codespace**.
