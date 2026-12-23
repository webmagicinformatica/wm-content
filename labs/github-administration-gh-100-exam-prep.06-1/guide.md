# Lab: Investigate a change with the organization audit log

**Goal:** use the audit log of your practice organization to find out who changed the `critical-main` ruleset on `payments-api`, when, and how you can prove it, then export the evidence and write a short incident note.

**Where and cost:** your free organization `<your-handle>-admin-lab` in the browser. About 12 minutes. Free: the organization audit log, its search and its export are available on the free plan.

## Before you start

- You need to be an owner of the organization: only owners can open its audit log.
- This lab uses the `critical-main` ruleset you created on `payments-api` in the rulesets lab. If you skipped that lab, create any ruleset now (`payments-api` > **Settings** > **Rules** > **Rulesets** > **New ruleset** > **New branch ruleset**, name it `critical-main`, target the default branch, select **Block force pushes**, **Create**) so there is an event to find.
- Note two dates in the form `YYYY-MM-DD`: today's date, and roughly the date you did the rulesets lab. Replace `<your-handle>`, `<today>` and `<lab-date>` below with your own values.

## 1. Open the audit log and filter by actor and date

1. Go to your organization's main page and select **Settings**.
2. In the sidebar, in the **Archive** section, select **Logs** > **Audit log**.
3. In the search box, replace any text with:

   ```text
   actor:<your-handle> created:>=<today>
   ```

   and press Enter. You see only events you caused today, newest first. If you have done nothing else today, the list may be short or empty.

4. Widen the date to reach the day you created the ruleset:

   ```text
   actor:<your-handle> created:>=<lab-date>
   ```

   Expect more events: repositories created, settings changed, custom property values, and so on. By default the page shows recent months only, which is why the `created:` qualifier matters for older events.

## 2. Narrow to repository events, then to ruleset events

5. Add a category filter for repository events:

   ```text
   actor:<your-handle> created:>=<lab-date> action:repo
   ```

   Every event now starts with `repo.`, for example `repo.create` from the first lab. This shows how `action:` with only a category matches every action in it.

6. Switch to the ruleset category:

   ```text
   actor:<your-handle> created:>=<lab-date> action:repository_ruleset
   ```

   Expect at least one `repository_ruleset.create` event, and a `repository_ruleset.update` event for every later change you saved (for example switching from Evaluate to Active). If you built the organization ruleset on a paid plan, the event belongs to the organization rather than to `payments-api`, so it may show no repository.

7. Try a negation to see how it works. Exclude updates:

   ```text
   actor:<your-handle> action:repository_ruleset -action:repository_ruleset.update
   ```

   Only the create event remains.

## 3. Read one event and export the evidence

8. Go back to the search from step 6 and select the `repository_ruleset.create` event to expand it.
9. Note these fields:
   - **Actor:** your handle
   - **Action:** `repository_ruleset.create`
   - **Time:** the date and time shown (hover over it to see the full timestamp)
   - **Repository:** `<org>/payments-api`
   - any ruleset details shown, such as its name `critical-main`
10. With the step 6 search still applied, open the **Export** menu (top right of the results) and select **JSON**. A file such as `export-<org>-....json` downloads.
11. Open the file in a text editor, or in a terminal with `jq`:

    ```bash
    jq '.[] | {action, actor, repo, created_at, "@timestamp"}' export-*.json
    ```

    Expect one object per event with the action, actor and repository you saw on the page. Time fields in the export can be in milliseconds since 1970 (UTC), so the numbers look different from the page; they describe the same moment.

On GitHub Enterprise Cloud you could also turn on source IP disclosure to see where a change to a private or internal repository came from, and fetch the same events with `gh api "orgs/<org>/audit-log?phrase=action:repository_ruleset"`. On a free organization the audit log API is not available, so the web export is your evidence.

## 4. Write the incident note

12. In `org-handbook`, open a new file `incidents/ruleset-change.md` (select **Add file** > **Create new file**) and write three lines, for example:

    ```markdown
    Who: <your-handle> created the ruleset critical-main on <org>/payments-api.
    When: <date and time from the event>, as recorded in the organization audit log.
    How we know: audit log event repository_ruleset.create, found with action:repository_ruleset, exported as JSON on <today>.
    ```

13. Select **Commit changes**. Because `org-handbook` has no ruleset requiring pull requests, you can commit straight to `main`.

## Check your work

- You have a JSON export that contains your `repository_ruleset.create` event, with your handle as actor and `<org>/payments-api` as repository.
- `org-handbook` holds `incidents/ruleset-change.md` with three lines that cite the event's action and time.
- You can explain what `actor:`, `created:`, `action:` and the `-` negation each did in your searches.

## Clean up

- Delete the downloaded export file once you have read it: it contains your account details.
- Keep the `critical-main` ruleset and the incident note: they are part of your lab organization's history.
