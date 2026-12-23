# Lab: Run a terminal agent with approvals on

**Goal:** Install GitHub Copilot CLI in your Codespace, ask it a read-only question, then have it add input validation to `Line` with a test, approving every edit and command yourself.

**Where and cost:** GitHub Codespaces in your browser, on your own private `ai-assist-lab` repository. About 15 minutes. Copilot CLI is included in Copilot Free, which has monthly limits, so keep prompts focused. It uses your personal free Codespaces allowance (check the current GitHub billing docs); no step needs a credit card.

**Before you start:** Continue in your `ai-assist-lab` Codespace on `main`, with the rounding fix from the agent-mode lab merged. If you already use Claude Code or Codex CLI, you may use it instead of Copilot CLI: the prompts and the approval habits are the same, only the install and sign-in differ (see that tool's docs).

## Step 1: Install and start Copilot CLI

1. Open your Codespace and a terminal (**Terminal > New Terminal**).
2. Get up to date, check the tree is clean and create a short branch:

   ```bash
   git switch main
   git pull
   python -m pytest
   git status
   git switch -c feat/validate-quantity
   ```

   Expect all tests to pass and `nothing to commit, working tree clean`.
3. Copilot CLI needs Node.js 22 or later. Check your version:

   ```bash
   node --version
   ```

   If it prints `v22` or higher, go on. If it is older, install Node 22 with nvm (it is part of the default Codespaces image) and check again:

   ```bash
   nvm install 22
   nvm alias default 22
   node --version
   ```

   `nvm alias default 22` keeps Node 22 in new terminals too.

4. Install Copilot CLI and check it:

   ```bash
   npm install -g @github/copilot
   copilot --version
   ```

   You should see a version number. If npm doesn't work for you, use the install script instead: `curl -fsSL https://gh.io/copilot-install | bash`.
5. Start it in the repository root (`/workspaces/ai-assist-lab`):

   ```bash
   copilot
   ```

6. Copilot CLI asks whether you trust the files in this folder. Choose the option that trusts the folder **for this session only**, not the one that remembers it for future sessions.
7. Sign in: type `/login` and press Enter. If it asks which kind of account, choose **GitHub.com**. In a Codespace it uses the device code flow: it shows a one-time code and a github.com address. Open the address in a new browser tab, enter the code and authorise GitHub Copilot CLI. Back in the terminal, it confirms you are signed in.
8. Check which account it uses: type `/user` and press Enter. It should show your own GitHub account.

   Why this matters: a Codespace sets a `GITHUB_TOKEN` environment variable for its own use, and Copilot CLI normally prefers a token from an environment variable over your `/login`. In a Codespace, GitHub's docs make an exception for that built-in token, so your `/login` account wins. If `/user` shows something unexpected, or Copilot CLI reports that it has no Copilot access, exit with `/exit`, check `echo $GH_TOKEN $COPILOT_GITHUB_TOKEN`, and if either is set, run `unset GH_TOKEN COPILOT_GITHUB_TOKEN` in that terminal before you start `copilot` again.

The menus and wording in Copilot CLI change between versions; if what you see differs, check the GitHub Copilot CLI documentation.

## Step 2: Ask a read-only question first

A read-only question shows you how the agent explores the repository before you let it change anything. Type:

```text
How does CSV import work in this repository, and which tests cover it?
Don't change any files.
```

AI output varies. What to look for:

- It finds `parse_csv` in `shoplite/csv_import.py`, which reads rows with `csv.DictReader` (comma-separated only) and builds `Line` objects with `Decimal` prices.
- It names `tests/test_csv_import.py` and its single test.
- It follows `AGENTS.md`: for example, it says tests run with `python -m pytest` and that money stays `Decimal`.

If it asks to run a command (for example to list or search files), read it first. Approve read-only commands once; refuse anything that writes.

## Step 3: Ask for the validation, approving each step

1. Type:

   ```text
   Make Line in shoplite/pricing.py reject a quantity of zero or less
   with a ValueError and a clear message. Add a test for 0 and -1 in
   tests/test_pricing.py. Don't change existing tests. Follow AGENTS.md,
   then run python -m pytest.
   ```

2. Each time it wants to edit a file or run a command, Copilot CLI stops and shows what it will do, with a short list of choices. Read it, then:
   - choose the option that approves **this one action** (usually the first, "Yes");
   - never choose the option that approves the tool for the rest of the session, and never start Copilot CLI with `--allow-all`;
   - refuse (the "No" option, or Esc) anything unexpected, such as installing a package, `git push` or editing other files, and tell it what to do instead.
3. Expect two edits (`shoplite/pricing.py` and `tests/test_pricing.py`) and one or more `python -m pytest` runs. A typical result in the code:

   ```python
   @dataclass
   class Line:
       sku: str
       unit_price: Decimal
       quantity: int

       def __post_init__(self) -> None:
           if self.quantity <= 0:
               raise ValueError(f"quantity must be at least 1, got {self.quantity}")
   ```

   and in the tests:

   ```python
   @pytest.mark.parametrize("quantity", [0, -1])
   def test_line_rejects_zero_or_negative_quantity(quantity):
       with pytest.raises(ValueError):
           Line("A1", Decimal("2.50"), quantity)
   ```

4. When it has finished, exit Copilot CLI: type `/exit` (or press Ctrl+C until you are back at the shell prompt).

## Step 4: Review, test yourself and commit

1. Review every change:

   ```bash
   git diff
   ```

   Check that only `shoplite/pricing.py` and `tests/test_pricing.py` changed, that no existing test was edited, and that the new check uses `ValueError`.
2. Run the tests yourself:

   ```bash
   python -m pytest
   python -m shoplite.csv_import data/orders.csv
   ```

   Every test passes, with one or two more than before (two for the parametrised test above). The import still prints `3 lines, total 24.97`, which shows valid quantities still work.
3. Commit, merge into `main` and push:

   ```bash
   git add shoplite/pricing.py tests/test_pricing.py
   git commit -m "Reject zero or negative quantities in Line"
   git switch main
   git merge feat/validate-quantity
   python -m pytest
   git push
   ```

   The merge is a fast-forward, the tests pass on `main`, and the push sends the commit to GitHub. You can also do the commit in the Source Control view, as in the agent-mode lab.

## Check your work

- `git log -1 --stat main` shows your commit with `shoplite/pricing.py` and `tests/test_pricing.py`.
- `python -m pytest` passes on `main`, including the new test for zero and negative quantities.
- You approved every edit and command the agent ran yourself, one at a time, and never chose an "allow for the session" or "allow all" option.

## Clean up

Exit Copilot CLI if it is still running (`/exit`); nothing else to clean up. Keep Copilot CLI installed, because later labs use it again. You may delete the merged branch with `git branch -d feat/validate-quantity`. Stop the Codespace if you take a break: github.com/codespaces > the **...** menu next to your Codespace > **Stop codespace**.
