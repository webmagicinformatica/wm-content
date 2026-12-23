# Lab: Protect every main branch with a ruleset targeted by a custom property

**Goal:** label `payments-api` as a critical repository with a custom property, protect its default branch with a ruleset (targeted by that property where your plan allows it), watch a direct push to `main` get refused, and find the refusal in Rule insights.

**Where and cost:** your free practice organization (`<org>`) in the browser, plus a Codespace on `payments-api`. About 15 minutes. Free, but the Codespace uses your personal free Codespaces quota, so stop it at the end.

**Before you start**

- You are an owner of `<org>`, and `payments-api` is a public repository with a README on `main` (from the first lab).
- Know your plan. Organization rulesets need GitHub Team or GitHub Enterprise; **Evaluate** mode needs GitHub Enterprise Cloud. On a free organization you will build a repository ruleset instead; the steps say where the paths differ.
- You work alone in this organization, so nobody else can approve your pull requests. Step 2 adds a bypass that lets you merge pull requests later without allowing direct pushes.

## 1. Create the custom property `tier`

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, in the **Repository** section, select **Custom properties** (if your layout differs, look for it under **Repository** settings).
3. Select **New property** and fill in:
   - **Name:** `tier`
   - **Description:** `How critical the service is`
   - **Type:** **Single select**
   - **Allowed values:** `critical`, then `standard`
   - Leave **Require this property for all repositories** off.
4. Select **Save property**.
5. Set the value: on the same page, open the **Set values** view (or open `payments-api` > **Settings** and its custom properties section), select `payments-api`, choose `tier` = `critical` and save.
6. Open `https://github.com/<org>/payments-api`. The repository's About area or settings now shows `tier: critical`.

## 2. Create the ruleset

Pick the path for your plan.

**Free organization (repository ruleset):**

1. Open `payments-api` > **Settings**. In the sidebar, under **Code and automation**, select **Rules** > **Rulesets**.
2. Select **New ruleset** > **New branch ruleset**.
3. Fill in:
   - **Ruleset Name:** `critical-main`
   - **Enforcement status:** **Active** (Evaluate is not offered on this plan)
4. Under **Bypass list**, select **Add bypass**, choose the **Repository admin** role, then set it to **For pull requests only**. You can now merge your own pull requests, but you still cannot push directly.
5. Under **Target branches**, select **Add target** > **Include default branch**.
6. Under **Rules**, select:
   - **Require a pull request before merging**, with **Required approvals:** `1`
   - **Block force pushes** (keep **Restrict deletions** selected too)
7. Select **Create**.

**GitHub Enterprise Cloud or Team (organization ruleset targeted by the property):**

1. Open the organization's **Settings** > **Repository** > **Rulesets** > **New ruleset** > **New branch ruleset**.
2. **Ruleset Name:** `critical-main`. **Enforcement status:** **Evaluate** where offered.
3. Under **Target repositories**, choose to target by property and add `tier` is `critical`.
4. Bypass, target branches and rules: as in steps 4 to 6 above. Select **Create**.
5. After step 4 of this lab, edit the ruleset and change the status to **Active**.

## 3. Try a direct push to `main`

1. Open `payments-api`, select **Code** > **Codespaces** > **Create codespace on main**.
2. In the terminal, make a commit on `main` and push it:

   ```bash
   echo "Direct push test" >> README.md
   git commit -am "Test a direct push to main"
   git push origin main
   ```

3. Expect the push to be refused with lines like:

   ```text
   remote: error: GH013: Repository rule violations found for refs/heads/main.
   remote: - Changes must be made through a pull request.
   ```

   Nothing reaches `main`. If you are on the Evaluate path, the push succeeds instead and is only recorded; that is what Evaluate means. Switch the ruleset to **Active** and repeat to see the refusal.

4. Throw the test commit away so your Codespace matches GitHub again:

   ```bash
   git reset --hard origin/main
   ```

## 4. Read Rule insights

1. Open `payments-api` > **Settings** > **Rules** > **Insights** (on the organization path, also try the organization's **Settings** > **Repository** > **Rule insights**).
2. Find your push. It is listed as **Fail** (or as a failed **evaluate** result on the Evaluate path), with your account, the branch `main` and the ruleset `critical-main`.
3. Use the filters at the top (ruleset, branch, actor, time) to show only your attempt.

The same data is available from the rule suites API, for example `gh api repos/<org>/payments-api/rulesets/rule-suites --jq '.[] | {actor_name, result}'`.

## Check your work

- `payments-api` has the custom property `tier` set to `critical`.
- The ruleset `critical-main` is **Active**, targets the default branch (and, on the organization path, repositories where `tier` is `critical`), requires a pull request with one approval and blocks force pushes.
- Your direct push to `main` was refused with a repository rule violation message.
- Rule insights lists the attempt as failed.

## Clean up

- Keep the custom property and the ruleset: later labs open pull requests against `payments-api`.
- Stop the Codespace: Codespaces menu at the bottom left > **Stop Current Codespace**, or github.com/codespaces > **...** > **Stop codespace**.
