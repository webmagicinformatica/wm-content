# Lab: Turn on secret scanning, Dependabot and CodeQL on a public repository

## Goal

Turn on GitHub's free security features for a public repository, then watch each one catch a problem: a vulnerable dependency, a secret in a push and code scanning results.

## Where and cost

- Your public `az401-app` repository on GitHub, in the browser (plus Git on your computer or a codespace for the push test).
- About 30 minutes. These features are free on public repositories.

## Before you start

You need admin rights on `az401-app`. Work from an up-to-date clone of `main`.

## Turn on the features

1. In `az401-app`, go to **Settings > Advanced Security** (on some accounts the page is **Code security**).
2. Select **Enable** for:
   - **Dependency graph** (if it isn't already on)
   - **Dependabot alerts**
   - **Dependabot security updates**
   - **Secret scanning**, then **Push protection**
3. Under **Code scanning > CodeQL analysis**, select **Set up > Default**, check that JavaScript is listed and select **Enable CodeQL**. A first analysis starts in the **Actions** tab.

## Add a vulnerable dependency

1. Create a branch and add an old version of lodash that has a known vulnerability:

   ```bash
   git switch -c old-lodash
   npm install lodash@4.17.15 --save --registry=https://registry.npmjs.org/
   git add package.json package-lock.json
   git commit -m "Add lodash 4.17.15 for the security lab"
   git push -u origin old-lodash
   gh pr create --fill
   ```

   The `--registry` option skips the `az401-feed` entry in `.npmrc` from the packages lab, so your computer doesn't need to sign in to the feed. `gh pr create` needs the GitHub CLI; you can also open the pull request in the browser.

2. On the pull request, open **Files changed** and select **Display the rich diff** on `package.json` (or `package-lock.json`). The dependency review shows lodash with its known vulnerabilities and severity.
3. Merge the pull request (approve it with a second account if your ruleset needs one, or use **Merge without waiting for requirements** if you are an admin and the option is offered).
4. After a few minutes, open the **Security and quality** tab, then under **Findings** select **Dependabot > Vulnerabilities**. An alert for lodash is listed. Because security updates are on, Dependabot also opens a pull request that upgrades lodash.

## Test push protection

Use a real token that can do nothing and expires quickly, and delete it straight after:

1. In GitHub, open **Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**. Name it `push-protection-test`, set **Expiration** to 1 day, choose **Public repositories (read-only)** and add no permissions. Select **Generate token** and copy it.
2. In your clone:

   ```bash
   git switch main && git pull
   git switch -c token-test
   echo "token=<paste the token here>" > token.txt
   git add token.txt
   git commit -m "Push protection test"
   git push -u origin token-test
   ```

3. The push is rejected. The message says push protection found a GitHub personal access token, names the file and commit, and explains how to remove it or how to request a bypass. Don't bypass it.
4. Delete the token now: **Settings > Developer settings > Personal access tokens > Fine-grained tokens > push-protection-test > Delete**.
5. Remove the local commit:

   ```bash
   git switch main
   git branch -D token-test
   ```

## Read the code scanning results

1. Open **Security and quality > Code scanning**. The CodeQL default setup run has finished, and the page lists any alerts (a small app may have none, which is a valid result).
2. Select **Tool status** (or the CodeQL entry) to see when the last analysis ran and which languages it covered.

## Check your work

- Dependabot raised an alert for lodash.
- Push protection blocked the test token.
- CodeQL completed at least one analysis visible in the **Security and quality** tab.

## Clean up

Merge Dependabot's upgrade pull request, or revert the lodash change on `main`. Make sure the test token is deleted. Keep the security features turned on; they are free on public repositories.
