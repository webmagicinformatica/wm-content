# Lab: Fix the failing test with agent mode in VS Code

**Goal:** Let the Copilot agent in VS Code find and fix the rounding bug behind the one failing test, while you approve each command, review every change and prove the fix with your own test run.

**Where and cost:** GitHub Codespaces in your browser, on your own private `ai-assist-lab` repository. About 15 minutes. It uses GitHub Copilot Free and your personal free Codespaces allowance (check the current GitHub billing docs for the allowance); no step needs a credit card. Copilot Free has monthly limits on agent use, so keep the prompt focused and don't re-run it many times.

**Before you start:** Continue in your `ai-assist-lab` Codespace on `main`, as the bulk-discount lab left it. `AGENTS.md` and `.github/copilot-instructions.md` are in the repository, and `test_money_rounds_half_up` still fails: that is the bug you fix now.

## Step 1: Create the branch and see the failing test

1. Open your Codespace (github.com > your `ai-assist-lab` repository > **Code > Codespaces**, then click its name).
2. Open a terminal: **Terminal > New Terminal** (or the menu icon at the top left, then **Terminal > New Terminal**).
3. Make sure you are up to date and the working tree is clean:

   ```bash
   git switch main
   git pull
   git status
   ```

   `git status` should say `nothing to commit, working tree clean`. If it lists changes, commit or discard them first, so that every change you see later comes from the agent.
4. Create the branch and run the tests:

   ```bash
   git switch -c fix/total-rounding
   python -m pytest
   ```

   Expect one failure, `tests/test_pricing.py::test_money_rounds_half_up`, with a message showing `Decimal('2.67') == Decimal('2.68')`. All other tests pass (the exact count depends on how many tests you added in the bulk-discount lab).

## Step 2: Ask the agent to find and fix the cause

1. Open Copilot Chat: click the chat icon in the title bar (or press Ctrl+Alt+I; on a Mac, Ctrl+Cmd+I).
2. In the mode picker at the bottom of the chat box, choose **Agent**.
3. Start a new chat (the **+** icon at the top of the Chat view), so earlier conversations don't add noise.
4. Send this prompt:

   ```text
   One test fails: tests/test_pricing.py::test_money_rounds_half_up.
   Find and fix the cause in the code under shoplite/. Do not change any test.
   Follow AGENTS.md. Run python -m pytest to check your fix,
   then explain the cause of the bug in one sentence.
   ```

AI output varies, so your run will not match anyone else's word for word. What to look for: the agent reads `tests/test_pricing.py` and `shoplite/pricing.py`, then proposes a change to `money()`.

## Step 3: Approve or refuse each command

1. When the agent wants to run a terminal command, the chat shows the exact command with an **Allow** button (some versions say **Continue**) and a **Skip** button.
2. Read the command before you click. `python -m pytest` is safe: click **Allow**. Use the plain button, not the options in its drop-down that allow the command for the whole session or always.
3. Click **Skip** for anything you don't expect, such as installing a package (AGENTS.md says no new dependencies without asking), `git push`, or deleting files. You can then tell the agent in chat why you refused.
4. When it finishes, read its explanation. A good one says something like: `money()` converts the value to a float, and 2.675 cannot be stored exactly as a float (it becomes slightly less than 2.675), so `round()` gives 2.67; rounding the `Decimal` directly with `ROUND_HALF_UP` gives 2.68.

If the agent edits a test or adds a dependency, that breaks your prompt and AGENTS.md: undo that change in the next step.

## Step 4: Review file by file, test yourself, commit and push

1. Above the chat box, the agent lists the files it changed. Click a file to open its diff. Only `shoplite/pricing.py` should have changed.
2. Check the diff. The fix should look like this (the agent may write it slightly differently):

   ```python
   from decimal import ROUND_HALF_UP, Decimal
   ...
   def money(value) -> Decimal:
       """Round a value to cents, half up (0.005 -> 0.01)."""
       return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)
   ```

3. Click **Keep** for each file you accept and **Undo** for any you don't. Undo any change to a file under `tests/`.
4. Run the tests yourself in the terminal:

   ```bash
   python -m pytest
   git diff --stat
   ```

   Every test should pass, for example `7 passed` if you added two bulk-discount tests. `git diff --stat` should list only `shoplite/pricing.py`.
5. Commit in the Source Control view: click the **Source Control** icon in the left bar (or press Ctrl+Shift+G), type the message `Fix money() rounding: quantize Decimal half up`, then click **Commit**. If VS Code asks to stage all changes, choose **Yes**.
6. Click **Publish Branch** to push `fix/total-rounding` to GitHub.

Command-line fallback for steps 5 and 6:

```bash
git add shoplite/pricing.py
git commit -m "Fix money() rounding: quantize Decimal half up"
git push -u origin fix/total-rounding
```

## Step 5: Merge into main

The next lab starts on an up-to-date `main`, so merge the fix now:

```bash
git switch main
git merge fix/total-rounding
python -m pytest
git push
```

The merge is a fast-forward (no merge commit) because `main` has not changed. The tests pass on `main`, and `git push` sends the fix to GitHub.

## Check your work

- `python -m pytest` passes on `fix/total-rounding` and on `main`, with no failures.
- The fix is in the code, not in the test: `git log -p -1 fix/total-rounding` changes only `shoplite/pricing.py`, and `tests/test_pricing.py` is unchanged.
- You can explain the bug in one sentence, for example: "`money()` rounded through a float, and 2.675 is stored as a float just below 2.675, so it rounded down to 2.67 instead of up to 2.68."
- On GitHub, your repository shows the fix commit on both `main` and `fix/total-rounding`.

## Clean up

Nothing to clean up. Keep the `fix/total-rounding` branch (it is merged, so it does no harm), and stay on `main` for the next lab. Stop the Codespace if you take a break: github.com/codespaces > the **...** menu next to your Codespace > **Stop codespace**.
