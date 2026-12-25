# Lab: Inhibit, time-limit and silence alerts with Alertmanager and amtool

**Goal:** reduce alert noise with Alertmanager features beyond routing: an inhibition rule that hides tickets while the same job's instance is down, a time interval that sends tickets only during office hours, and silences created and expired from the command line with `amtool`, using test alerts you fire by hand.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Write alerting rules and route them with Alertmanager", with the stack running, including `alertmanager` (`docker compose ps`). Watch the lesson "Alertmanager: inhibition, silences, mute timings and high availability" first.

## 1. Extend the configuration

1. Replace `alertmanager/alertmanager.yml` with this. The root route and the `pager` route are as before; three things are new: a `tickets` route that is active only in office hours, a `time_intervals` definition, and an `inhibit_rules` entry:

   ```yaml
   route:
     receiver: default
     group_by: [alertname, job]
     group_wait: 10s
     group_interval: 1m
     repeat_interval: 1h
     routes:
       - matchers:
           - severity="page"
         receiver: pager
       - matchers:
           - severity="ticket"
         receiver: tickets
         active_time_intervals: [office-hours]

   time_intervals:
     - name: office-hours
       time_intervals:
         - weekdays: ["monday:friday"]
           times:
             - start_time: "09:00"
               end_time: "17:00"
           location: "Asia/Kolkata"

   inhibit_rules:
     - source_matchers:
         - alertname="InstanceDown"
       target_matchers:
         - severity="ticket"
       equal: [job]

   receivers:
     - name: default
     - name: pager
     - name: tickets
   ```

   - `active_time_intervals` means the `tickets` route sends notifications only inside the interval; outside it, alerts still match the route but no notification goes out. `mute_time_intervals` is the opposite. Use your own time zone name in `location` if you like.
   - The inhibition rule says: while an `InstanceDown` alert is firing, suppress every `severity="ticket"` alert with the **same `job`**. A ticket about errors is noise while the instance is down anyway.
2. Check it, test the routing, and reload Alertmanager:

   ```bash
   docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
   docker compose exec alertmanager amtool config routes --config.file=/etc/alertmanager/alertmanager.yml
   docker compose exec alertmanager amtool config routes test --config.file=/etc/alertmanager/alertmanager.yml severity=ticket job=demo
   curl -X POST localhost:9093/-/reload
   ```

   `check-config` prints `SUCCESS` with `1 inhibit rules` and `3 receivers`. `config routes` draws the tree with `default-route`, `{severity="page"}` and `{severity="ticket"}`. The test prints `tickets`.

## 2. Fire test alerts and watch inhibition

3. `amtool` can post alerts straight to Alertmanager, which is the quickest way to test a configuration. Fire a page and a ticket for the same job:

   ```bash
   AM="docker compose exec alertmanager amtool --alertmanager.url=http://localhost:9093"
   $AM alert add InstanceDown job=demo instance=demo:8000 severity=page
   $AM alert add DemoHighErrorRatio job=demo severity=ticket
   sleep 5
   $AM alert query
   $AM alert query --inhibited
   ```

   `alert query` lists only `InstanceDown` as `active`. `--inhibited` lists `DemoHighErrorRatio` as `suppressed`: the inhibition rule hid it. Open the Alertmanager UI on port 9093: `InstanceDown` shows; tick **Inhibited** in the filter to see the ticket.
4. Fire a ticket for another job:

   ```bash
   $AM alert add DemoHighErrorRatio job=shop severity=ticket
   sleep 5
   $AM alert query
   ```

   The `shop` ticket is `active`: `equal: [job]` limits the inhibition to alerts with the same job.

## 3. Silences from the command line

5. Silence `InstanceDown` for 30 minutes with a comment, as you would before planned maintenance:

   ```bash
   $AM silence add alertname=InstanceDown --duration=30m --author=lab --comment="planned maintenance"
   $AM silence query
   $AM alert query
   ```

   `silence add` prints the silence's ID. `silence query` lists it with its matcher and end time. `alert query` no longer shows `InstanceDown` as active; `$AM alert query --silenced` lists it.
6. Expire every silence:

   ```bash
   $AM silence expire $($AM silence query -q)
   $AM silence query
   ```

   `-q` prints only IDs, so this expires them all; the query now returns no silences. A silence matches by labels at notification time and has an end; inhibition is a rule; a time interval is a schedule. Prefer silences for one-off maintenance, inhibition for known cause-and-effect, and time intervals for working hours.

## Check your work

- `amtool config routes test ... severity=ticket` printed `tickets`.
- With `InstanceDown` firing for `job=demo`, the `demo` ticket was suppressed but the `shop` ticket was active.
- You created a silence with `amtool`, saw it hide `InstanceDown`, and expired it.

## Clean up

The test alerts you added end on their own after a few minutes (Alertmanager resolves alerts that aren't sent again). Keep the new `alertmanager.yml`; it works with the next lab. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **`check-config` reports `unknown time interval "office-hours"`.** The name in `active_time_intervals` must match the `name` under `time_intervals` exactly.
- **The ticket isn't suppressed.** Both alerts need the same `job` label, and the source alert must have `alertname="InstanceDown"`. Run `$AM alert query -o extended` to see every label.
- **`amtool alert add` fails with `connection refused`.** Check the `--alertmanager.url` value: inside the container Alertmanager is `http://localhost:9093`.
