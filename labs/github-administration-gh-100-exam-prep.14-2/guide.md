# Lab: Measure API and Actions usage from the command line

**Goal:** answer the monitoring questions an administrator gets asked, with the REST API instead of clicking through pages. How close is this token to its rate limit? Which call cost nothing? Which workflow runs take the longest? Which repositories has nobody touched? You finish with a small usage report saved in `org-handbook`.

**Where and cost:** your free organization `<org>` and the admin Codespace from the first lab. Free. About 25 minutes.

## Before you start

- Your admin Codespace's `gh` login has the `admin:org` scope (from the first lab). In each new terminal run `unset GITHUB_TOKEN`, so `gh` uses your own login rather than the Codespace's token; `gh auth status` then shows your account.
- Your organization has some workflow runs from the earlier labs (for example the Actions policy and secrets labs). Replace `<org>` everywhere with your organization's name.
- Watch the lessons "Analyzing audit logs and API usage" and "Monitoring and auditing Actions" first.

## 1. Read your rate limit

1. Ask the API how much of your hourly budget you've used:

   ```bash
   gh api rate_limit --jq '.resources | {core, search, graphql}'
   ```

   Each block shows `limit`, `used`, `remaining` and `reset` (a Unix time). An authenticated user gets 5,000 core requests an hour; search has its own, much smaller limit per minute. Calling `rate_limit` doesn't count against the limit.

2. Every response carries the same numbers in headers. Show them for a normal call:

   ```bash
   gh api -i orgs/<org> | grep -i '^x-ratelimit'
   ```

   You see `X-Ratelimit-Limit`, `X-Ratelimit-Remaining`, `X-Ratelimit-Used`, `X-Ratelimit-Reset` and `X-Ratelimit-Resource: core`. Scripts should read these and slow down before `remaining` reaches zero.

3. Compare an anonymous call:

   ```bash
   curl -sS https://api.github.com/rate_limit | jq .resources.core
   ```

   The limit is `60`, counted per IP address. That's why a script that forgets to send its token breaks after a few dozen calls, and in a Codespace or CI it shares those 60 with everyone on the same address.

## 2. Make a call that costs nothing

4. Fetch the organization and keep its `ETag` header:

   ```bash
   ETAG=$(gh api -i orgs/<org> | grep -i '^etag:' | cut -d' ' -f2- | tr -d '\r')
   echo "$ETAG"
   gh api rate_limit --jq .resources.core.used
   ```

5. Ask again, sending the ETag back. If nothing changed, GitHub answers `304 Not Modified` with no body:

   ```bash
   gh api -i -H "If-None-Match: $ETAG" orgs/<org> 2>&1 | head -1
   gh api rate_limit --jq .resources.core.used
   ```

   The first line shows `HTTP/2.0 304 Not Modified` (gh may also print a short error, because a 304 has no JSON to show). `used` didn't go up for this call: a conditional request that returns 304 doesn't count against your primary rate limit when it's sent with authorization. Polling scripts and integrations should always do this.

## 3. Find the slow and failing workflow runs

6. List the recent runs in `payments-api` with their result and how long each took:

   ```bash
   gh api "repos/<org>/payments-api/actions/runs?per_page=20" \
     --jq '.workflow_runs[] | [.id, .name, .event, .conclusion, ((.updated_at | fromdate) - (.run_started_at | fromdate) | tostring) + "s"] | @tsv'
   ```

   One line per run: id, workflow name, event, conclusion (`success`, `failure`, `cancelled` and so on) and an approximate duration in seconds. The policy-test runs from the Actions policy lab show as `failure` (or `startup_failure`) with a duration of a few seconds.

7. Pick the id of a successful run and read its timing:

   ```bash
   gh api repos/<org>/payments-api/actions/runs/<run-id>/timing
   ```

   `run_duration_ms` is the wall-clock time of the run. The `billable` object is empty here: billable minutes apply only to private repositories on GitHub-hosted runners, which is why 14-1's usage page showed a zero net amount. GitHub is closing this endpoint down, so for billing use the usage page from 14-1, and compute run durations from the runs list as in step 6.

8. Count failures per workflow across the organization's repositories, the first thing to look at when someone says "Actions is flaky":

   ```bash
   for r in $(gh api "orgs/<org>/repos?per_page=100" --jq '.[].name'); do
     gh api "repos/<org>/$r/actions/runs?per_page=100" --jq ".workflow_runs[] | \"$r \(.name) \(.conclusion)\""
   done | sort | uniq -c | sort -rn | head
   ```

   Each line is a count, the repository, the workflow and the conclusion. Large `failure` or `cancelled` counts are where to look first.

## 4. Find unused repositories

9. List every repository with the date of its last push, oldest first:

   ```bash
   gh api "orgs/<org>/repos?per_page=100" --jq 'sort_by(.pushed_at) | .[] | [.name, .pushed_at, .visibility, (.archived|tostring)] | @tsv'
   ```

   In a real organization, repositories with no push for a year are candidates to archive: an archived repository is read-only, runs no workflows and is easy to find again. In your lab organization every repository is recent; note which is the oldest.

## 5. Save a usage report

10. Put the numbers in one file and commit it to `org-handbook`, so next month's report has something to compare with. Your admin Codespace is a checkout of `org-handbook`, so work there:

    ```bash
    cd /workspaces/org-handbook && git pull
    mkdir -p reports
    {
      echo "# Usage report $(date +%Y-%m)"
      echo
      echo "## API rate limit at $(date -u +%H:%MZ)"
      gh api rate_limit --jq '.resources.core | "core: \(.used) used of \(.limit)"'
      echo
      echo "## Workflow runs by result"
      for r in $(gh api "orgs/<org>/repos?per_page=100" --jq '.[].name'); do
        gh api "repos/<org>/$r/actions/runs?per_page=100" --jq ".workflow_runs[] | \"$r \(.conclusion)\""
      done | sort | uniq -c | sed 's/^/- /'
      echo
      echo "## Repositories by last push"
      gh api "orgs/<org>/repos?per_page=100" --jq 'sort_by(.pushed_at) | .[] | "- \(.name): \(.pushed_at)"'
    } > reports/usage-$(date +%Y-%m).md
    cat reports/usage-$(date +%Y-%m).md
    git add reports && git commit -m "Usage report $(date +%Y-%m)" && git push
    ```

    The file shows the rate-limit line, run counts by repository and result, and the repositories by last push. `org-handbook` has no ruleset that requires pull requests, so the push to `main` works.

## Check your work

- You can read your core rate limit and explain why the anonymous limit was `60`.
- The conditional request returned `304 Not Modified` and `used` didn't increase for it.
- You found the workflow with the most failures and read a run's `timing`.
- `reports/usage-<year>-<month>.md` is in `org-handbook` on github.com.

## Clean up

1. Keep the report in the repository; nothing else was created.
2. Stop the Codespace.

## Troubleshooting

- **`gh api` returns `403` or `404` for organization endpoints.** You're using the Codespace's token: run `unset GITHUB_TOKEN`. If it still fails, run `gh auth login --hostname github.com --git-protocol https --web --scopes admin:org` as in the first lab.
- **`fromdate` fails with `date ... does not match format`.** A run that hasn't started has no `run_started_at`. Add `select(.run_started_at != null) |` after `.workflow_runs[] |`.
- **The 304 call printed `200`.** The organization changed between the calls (for example a new member), so the ETag no longer matched. Run step 4 again and then step 5 straight away.
- **`used` went up by one or two in step 5.** Every token of your account shares the limit, so another tool used some in between. Run steps 4 and 5 again back to back.
- **`git pull` or `git push` asks for a username or fails authentication.** The Codespace's git login uses the token you unset. Run the git commands in a new terminal (where the Codespace token is set; it can write to `org-handbook`), or run `gh auth setup-git` and retry.
- **`git push` is rejected.** Someone added a rule to `main` in `org-handbook`. Push to a branch instead (`git push origin HEAD:usage-report`) and open a pull request.
