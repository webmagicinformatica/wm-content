# Lab: Trigger and triage Dependabot, secret scanning and CodeQL results

**Goal:** feed the `lab-baseline` configuration something to find. You will open a pull request with a vulnerable dependency and unsafe code, read the CodeQL and dependency results, get a Dependabot alert and security update, and review who can bypass push protection and dismiss each kind of alert.

**Where and cost:** your free practice organization `<org>` in the browser, with a Codespace as an optional command-line route. About 15 minutes. Free: both repositories are public, so Dependabot, code scanning and secret scanning use no licence. If you open a Codespace, it uses your personal free quota; stop it at the end.

**Before you start**

- Continue from the previous lab: `lab-baseline` is attached to `payments-api` and `org-handbook` and enforced.
- `payments-api` is protected by the `critical-main` ruleset from lab 05-2: nobody can push directly to its `main`, and changes go through a pull request (you could merge one yourself with the Repository admin bypass for pull requests that lab 05-2 set up). In this lab you leave the pull request unmerged, so its findings stay on the branch, and you use `org-handbook`, which has no ruleset, for the steps that need code on the default branch.
- Never use a real key, token or password anywhere in this lab.

## 1. Open a pull request with a vulnerable dependency and unsafe code

1. Open `https://github.com/<org>/payments-api`, select **Add file > Create new file**.
2. Name: `package.json`. Content:

```json
{
  "name": "payments-api",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "lodash": "4.17.15"
  }
}
```

3. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, Branch name: `lab/security-findings`, then **Propose changes**. Do not create the pull request yet.
4. On the new branch, select **Add file > Create new file** again. Name: `src/orders.js`. Content (it builds an SQL query from user input on purpose):

```javascript
const express = require("express");
const mysql = require("mysql");

const app = express();
const db = mysql.createConnection({ host: "localhost", user: "app", database: "shop" });

app.get("/orders", (req, res) => {
  const sql = "SELECT * FROM orders WHERE customer = '" + req.query.customer + "'";
  db.query(sql, (err, rows) => res.json(rows));
});

app.listen(3000);
```

5. Commit it to `lab/security-findings`, then select **Compare & pull request** (or **Pull requests > New pull request**, base `main`, compare `lab/security-findings`). Title: `Lab: security findings`. Select **Create pull request**.

CLI fallback in a Codespace on `payments-api`: create the two files with the content above, then run `git switch -c lab/security-findings`, `git add package.json src/orders.js`, `git commit -m "Lab: security findings"`, `git push -u origin lab/security-findings` and `gh pr create --fill`.

## 2. Read the code scanning check on the pull request

1. In the pull request, scroll to the checks. Look for **CodeQL** (from default setup) and wait for it to finish, usually a few minutes.
2. Open **Files changed**. A finding such as "Database query built from user-controlled sources" is shown as an annotation on the `sql` line.
3. If no CodeQL check appears, default setup has not yet seen JavaScript on the default branch. You will get a full analysis in step 3.
4. Note the dismissal reasons for a code scanning alert: **False positive**, **Used in tests** and **Won't fix**.

## 3. Get a Dependabot alert and a security update

Dependabot scans the **default branch** only, so the package in your pull request does not raise an alert while it stays unmerged. `org-handbook` has no ruleset, so use it to see the alert.

1. In `org-handbook`, create `lab-samples/package.json` and `lab-samples/orders.js` with the same content as above, and select **Commit directly to the `main` branch**.
2. After a few minutes, open **Security and quality > Dependabot**. Open the lodash alert and read the advisory, its **severity**, the affected versions and the **patched version**.
3. Open **Pull requests**. Dependabot should open a security update pull request that raises lodash to the first fixed version (this can take a little longer than the alert). Read it, but do not merge it. If none appears, open the alert and look for the option to create a Dependabot security update.
4. Open **Security and quality > Code scanning**. The push to `main` brought JavaScript into the repository, so default setup analyses it and the SQL injection alert appears. Open **Tools** or the alert's details to see the CodeQL analysis.
5. Note the Dependabot dismissal reasons: a fix has already been started, no bandwidth to fix this, risk is tolerable, the alert is inaccurate, vulnerable code is not actually used.

## 4. Review push protection controls

1. Open organization **Settings > Advanced Security > Configurations** and open `lab-baseline`. Find **Bypass privileges** next to push protection. Read the choices: by default, anyone with write access who is blocked can bypass with a reason; if you name specific roles or teams, everyone else must send a bypass request that those reviewers approve or deny. Do not change it.
2. Open **Settings > Advanced Security > Global settings**. Under push protection, find **Add a resource link in the CLI and web UI when a commit is blocked**. This is where your internal guidance URL would go, for example `https://example.com/secrets-guide`. Read it and leave it off, or save that example link.
3. Note who can dismiss each alert type:

| Alert | Who can dismiss |
|---|---|
| Dependabot | Write, maintain and admin roles |
| Code scanning | Write, maintain and admin roles |
| Secret scanning | Admins see the full list; writers and maintainers see only alerts for their own commits |

Organization owners and security managers can act on all three.

## Check your work

- The `payments-api` pull request shows the CodeQL check (or you know why it did not run there).
- `org-handbook` **Security and quality** shows at least one Dependabot alert and a CodeQL analysis with an SQL injection alert.
- You can name the dismissal reasons for Dependabot and code scanning alerts, who can dismiss each type, and where push protection bypass and the block-message link are set.

## Clean up

1. In `payments-api`, close `Lab: security findings` without merging and select **Delete branch**.
2. In `org-handbook`, close the Dependabot pull request without merging.
3. Leave the alerts open: the security response plan lab uses them. If you prefer, dismiss the code scanning alert as **Used in tests** instead.
4. Keep `lab-baseline` and the `lab-samples` folder for now. Stop the Codespace if you opened one.
