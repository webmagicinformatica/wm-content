# Lab: Write a SECURITY.md, open a draft advisory and plan the response

**Goal:** put the first pieces of a security response plan into your practice organization: a security policy that every repository shows, a draft repository security advisory, and a short written plan that names an owner and a fix date for each open alert.

**Where and cost:** your free practice organization (`<org>`) in the browser. About 15 minutes. Free: everything here works on public repositories in a free organization. Nothing is published, and no CVE is requested.

## Before you start

- You are an owner of `<org>`, and the repositories `org-handbook` and `payments-api` exist, with the `lab-baseline` security configuration attached (it turns on private vulnerability reporting).
- From the earlier alerts lab, `org-handbook` still has open alerts: a Dependabot alert for `lodash` 4.17.15 and a code scanning alert from `lab-samples/orders.js`. If you dismissed them, the plan step still works with whatever is open.
- The teams `platform` and `payments` exist from the teams lab.
- Menu names change from time to time. If a label below differs, look for the same idea and check the current GitHub documentation.

## 1. Add a SECURITY.md to org-handbook

1. Open `https://github.com/<org>/org-handbook` and select **Add file > Create new file**.
2. Name: `SECURITY.md`. Content:

```markdown
# Security policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.x     | Yes       |
| < 1.0   | No        |

## Reporting a vulnerability

Please do not open a public issue. Open the repository's **Security and quality** tab and
select **Report a vulnerability** (private vulnerability reporting). Only the
maintainers and you can see the report.

## Our response targets

- We acknowledge a report within 2 working days.
- Critical: fixed within 2 days. High: 7 days. Medium: 30 days. Low: next release.
- We publish a security advisory, with a CVE where needed, when the fix is released.
```

3. Select **Commit changes**, keep **Commit directly to the `main` branch**, and select **Commit changes** again.
4. Open the **Security and quality** tab and select **Security policy** (or **Policy**). Your file is shown, and **Report a vulnerability** is available because private vulnerability reporting is on.

The response targets in the file are example values for this practice organization; a real organization chooses its own.

## 2. Make it the organization default with a `.github` repository

A `SECURITY.md` in a public repository named `.github` is used for every repository in the organization that has none of its own.

1. Open `https://github.com/<org>`, select **Repositories > New repository** and fill in:
   - **Repository name:** `.github`
   - **Visibility:** **Public**
   - **Add a README file:** on
2. Select **Create repository**.
3. In `.github`, select **Add file > Create new file**. Name: `SECURITY.md`. Paste the same content as in step 1 and select **Commit changes** twice.
4. Open `https://github.com/<org>/payments-api`, select the **Security and quality** tab, then **Security policy**. The policy from `.github` is shown, because `payments-api` has no `SECURITY.md` of its own. It can take a minute to appear.

Keep the `.github` repository: later labs add organization-wide defaults to it.

## 3. Open a draft security advisory in payments-api

1. In `payments-api`, select **Security and quality > Advisories > New draft security advisory**.
2. Fill in:
   - **Title:** `Practice advisory: outdated lodash dependency`
   - **CVE identifier:** leave the default; do **not** request a CVE.
   - **Description:** `Practice only, not a real vulnerability. The lab/security-findings branch of payments-api pins lodash 4.17.15, which has a known advisory (the same version as the Dependabot alert in org-handbook from the alerts lab). Fixed by upgrading lodash.`
   - **Affected products > Ecosystem:** `npm`
   - **Package name:** `payments-api`
   - **Affected versions:** `< 1.1.0`
   - **Patched versions:** `1.1.0`
   - **Severity:** choose to set it manually and select **High** (or use the CVSS calculator if that is the only option).
   - **Weaknesses (CWE):** leave empty.
3. Select **Create draft security advisory**.
4. Read the draft page. Note the **Collaborators** section and the option to start a **temporary private fork**, where a fix would be built privately. Do **not** select **Publish advisory** or **Request CVE**.

Only repository admins, security managers, collaborators you add and a reporter (if there is one) can see this draft.

## 4. Filter open alerts and write the plan

1. Open `https://github.com/<org>` and select the **Security and quality** tab (security overview). If your plan does not show it, open the **Security and quality** tab of `org-handbook` instead.
2. Open the alerts view for **Dependabot**, then **Code scanning**. Use the filter bar to filter by **repository** and by **severity** (the bar suggests the qualifiers it supports). Note each open alert, its severity and its repository.
3. In `org-handbook`, select **Add file > Create new file**. Name: `security/response-plan.md`. Write one line per open alert, naming the owner and the fix date, for example:

```markdown
# Security response plan: open alerts

- org-handbook, Dependabot, lodash 4.17.15 (high): owner @<org>/platform, fix by <date in 7 days>, upgrade lodash.
- org-handbook, code scanning, SQL query from user input (high): owner @<org>/platform, fix by <date in 7 days>, use a parameterized query.
```

Replace the severities with the ones you saw, and each date with a real date that matches your targets in `SECURITY.md`.

4. Select **Commit changes** twice.

## Check your work

- `.github` contains `SECURITY.md`, and `payments-api` shows it under **Security and quality > Security policy**.
- `payments-api` lists a **draft** advisory under **Security and quality > Advisories**, not published and with no CVE requested.
- `org-handbook/security/response-plan.md` names an owner and a fix date for every open alert.

## Clean up

- Leave `SECURITY.md` in place in both `org-handbook` and `.github`, and keep the `.github` repository.
- Either keep the draft advisory as a draft, or close it: open it and select **Close security advisory** at the bottom of the page.
- Keep `security/response-plan.md`; it is part of your organization's handbook.
