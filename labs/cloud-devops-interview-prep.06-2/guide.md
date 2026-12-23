# Lab: Break the app, then write a runbook and a postmortem

**Goal:** Cause a controlled outage by stopping the app container, watch Prometheus (and optionally Grafana) show it, restore the service, and write a runbook and a blameless postmortem from what you saw. Link both from the README.

**Where and cost:** Your `devops-portfolio-app` Codespace. Allow about 20 minutes. Everything runs inside the codespace, so it uses only Codespaces hours from your free allowance.

## Before you start

Continue in your `devops-portfolio-app` Codespace from the previous lab, with `docker-compose.yml` and `prometheus.yml` on `main`. Create a branch for this lab:

```bash
git switch main && git pull
git switch -c incident-docs
```

Open a scratch file for notes, `notes.txt`, in the editor. You will paste times into it. Don't commit it.

## Step 1: Start the stack and send traffic

1. Start the stack and check it:

   ```bash
   docker compose up -d --build
   docker compose ps
   ```

   All three services are running, and the app shows `(healthy)` after about 10 seconds.

2. In a second terminal (the **+** icon in the terminal panel), keep traffic flowing for the whole lab. This loop prints the time and the status code of each health check, so you can see the outage from the user's side:

   ```bash
   while true; do
     echo "$(date -u +%H:%M:%S) $(curl -s -o /dev/null -w '%{http_code}' http://localhost:8000/healthz)"
     curl -s -o /dev/null http://localhost:8000/
     sleep 2
   done
   ```

   Each line ends in `200`.

3. Open port `9090` from the **Ports** tab. In Prometheus, open **Query**, enter `up{job="devops-portfolio-app"}`, click **Execute** and switch to the **Graph** tab. Set the range to `15m`. The line sits at `1`.

4. Optional: open Grafana on port `3000` and add a panel with the same `up` query (the steps are in the previous lab). The dashboard from the previous lab was removed with its container.

## Step 2: Cause the outage

1. In the first terminal, record the time and stop the app:

   ```bash
   date -u +%H:%M:%S
   docker compose stop app
   ```

   Paste the time into `notes.txt` as "app stopped".

2. Watch the signals and note the time you first see each one:
   - **The traffic loop:** the status code changes from `200` to `000`, which means curl got no answer at all.
   - **Prometheus targets:** **Status > Target health** shows the target as **DOWN**, with an error saying it can't reach `app:8000`. Because the container is stopped, the error mentions that the name `app` can't be found.
   - **The `up` graph:** the line drops from `1` to `0` within one or two scrape intervals (the interval is 5 seconds). Click **Execute** again to refresh.

3. Wait about two minutes, so the outage is clearly visible on the graph.

## Step 3: Restore the service and verify

1. Record the time and start the app again:

   ```bash
   date -u +%H:%M:%S
   docker compose start app
   ```

2. Verify, and note the time of each result:
   - The traffic loop shows `200` again.
   - `docker compose ps` shows the app as `(healthy)` after about 10 seconds.
   - The target is **UP** and the `up` graph is back at `1`.

3. Stop the traffic loop with Ctrl+C. Your notes should now hold five or six times: stopped, first `000`, target DOWN, restart, first `200`, target UP.

## Step 4: Write the runbook

Create `docs/runbook-app-down.md`. Use your own observations where they differ:

```markdown
# Runbook: devops-portfolio-app is down

## Symptom
`/healthz` does not answer, or Prometheus shows `up{job="devops-portfolio-app"} == 0`
and the target as DOWN on Status > Target health.

## Impact
Every request to the app fails. Users see errors or timeouts.

## Checks (in order)
1. Is the app container running?
   `docker compose ps app`
2. Why did it stop? Read the last log lines:
   `docker compose logs --tail 50 app`
3. Does the app answer from the host?
   `curl -sS http://localhost:8000/healthz`
4. Did anything change recently? Check the latest commits and the Actions runs.

## Fix
- Container stopped: `docker compose start app`
- Container keeps crashing: read the logs, then roll back to the last known-good
  image tag (the previous commit SHA or release tag).

## Verify
- `curl -sS http://localhost:8000/healthz` returns `{"status":"ok"}`.
- `docker compose ps` shows the app as healthy.
- Prometheus shows the target UP and `up` back at 1.

## Escalate
If service is not restored within 15 minutes, contact the project owner
(in a team: the on-call lead for this service).
```

## Step 5: Write the blameless postmortem

Create `docs/postmortem-001.md`. Fill the timeline with the times from your notes (UTC):

```markdown
# Postmortem 001: app unavailable after its container was stopped

## Summary
The app container was stopped during a planned exercise. The app returned no
responses for about N minutes until the container was started again.

## Impact
All requests to `/` and `/healthz` failed for about N minutes. No data was lost.

## Timeline (UTC)
- HH:MM:SS  App container stopped (`docker compose stop app`)
- HH:MM:SS  First failed health check in the traffic loop (status 000)
- HH:MM:SS  Prometheus target DOWN, `up` dropped to 0
- HH:MM:SS  Container started (`docker compose start app`)
- HH:MM:SS  Health check returned 200 again
- HH:MM:SS  Target UP, `up` back at 1: fixed and verified

## Root cause and contributing factors
- Root cause: the only app container was stopped.
- Contributing: a single container, so there was no second copy to keep serving.
- Contributing: no alert rule, so the outage was only seen by someone watching.

## What went well
- `up` and the target page showed the outage within seconds.
- The runbook's first check found the cause straight away.

## Action items
| Action | Owner | Due |
|---|---|---|
| Add a Prometheus alert rule for `up == 0` for 1 minute | <your name> | <date> |
| Add `restart: unless-stopped` to the app service so crashes recover automatically | <your name> | <date> |
```

Replace `N`, the times, the owner and the dates. Keep the language about the system, not about a person: "the container was stopped", not "I made a mistake". Note your time to detect (from "stopped" to the first signal) and time to restore (from the first signal to "verified").

## Step 6: Link both from the README and commit

1. In `README.md`, add a section near the end:

   ```markdown
   ## Operations
   - [Runbook: app down](docs/runbook-app-down.md)
   - [Postmortem 001: app unavailable](docs/postmortem-001.md)
   ```

2. Commit and push, then open a pull request and merge it after **ci / test** passes:

   ```bash
   git add docs/runbook-app-down.md docs/postmortem-001.md README.md
   git commit -m "Add runbook and postmortem"
   git push -u origin incident-docs
   ```

## Check your work

- `docs/runbook-app-down.md` has a symptom, checks, a fix and a verify step, each with a real command.
- `docs/postmortem-001.md` is blameless and has a timeline with the times you recorded and two action items with owners.
- The README links to both files on `main`.

## Clean up

- Stop and remove the containers:

  ```bash
  docker compose down
  ```

- Delete `notes.txt` if you created it in the repository folder (`rm notes.txt`), and delete the merged branch on github.com.
- Stop the codespace: **Code > Codespaces**, **...** menu, **Stop codespace**.
- Keep the repository, the image and the documents. They are part of your portfolio.
