# Rolling updates: serial, failure limits, delegate_to and run_once

By default, Ansible runs each task on every host in the play before moving to the next task. For an update behind a load balancer, that means every server restarts at about the same moment, and the site goes down. A **rolling update** works through the fleet in batches, like repainting a busy road one lane at a time: traffic keeps flowing while each lane is done.

## serial

```yaml
- name: Roll out a new release
  hosts: web
  serial: 1          # or 2, or "25%", or [1, "25%", "100%"]
```

With `serial`, Ansible runs the **whole play** on one batch of hosts, then the whole play on the next batch. A number is a batch size; a percentage is a share of the play's hosts; a **list** changes the size as it goes. `[1, "25%", "100%"]` updates one canary host first, then a quarter of the fleet, then everything that's left, so a problem shows up while it affects one server.

Handlers run at the end of each batch, and the recap counts all batches together.

## Stopping a bad change

- With `serial`, Ansible stops the play when **every** host in a batch fails. That alone won't stop a bad release if a batch has several hosts and only some fail.
- **max_fail_percentage** sets the limit for each batch: `max_fail_percentage: 0` stops after any failure. With `serial: 4` and `max_fail_percentage: 25`, a batch may lose one host but not two. The test is "more than", so the limit itself is allowed.
- **any_errors_fatal: true** stops the whole play, on all hosts, the moment any task fails anywhere.

When a rolling update stops, the hosts already updated stay updated and the rest keep the old version. The failed host is usually out of the load balancer, which is where you want it while you investigate.

## delegate_to

`delegate_to` runs a task on **another** host, on behalf of the current one. Variables such as `inventory_hostname` still refer to the host the play is working on:

```yaml
- name: Take this server out of the load balancer
  community.general.haproxy:
    state: disabled
    host: "{{ inventory_hostname }}"
    backend: web
    drain: true
    wait: true
  delegate_to: "{{ groups['lb'][0] }}"
```

`delegate_to: localhost` runs a task on the control node, typically to call an API such as a cloud load balancer or a chat webhook. `local_action` is an older shorthand for the same thing.

## run_once

`run_once: true` runs a task once, on the first host of the batch, instead of on every host. Use it for steps that must happen exactly once, such as a database migration or a notification. With `serial`, "once" means once **per batch**; combine with `when: inventory_hostname == ansible_play_hosts_all[0]` if you need once for the whole play.

## throttle and order

- **throttle** limits how many hosts run one task at the same time, even when `forks` is higher: `throttle: 1` for a task that calls a rate-limited API.
- **order** sorts hosts before batching: `inventory` (the default), `sorted`, `reverse_sorted`, `reverse_inventory` or `shuffle`.

## The pattern

1. **Drain**: take the server out of the load balancer, letting current requests finish.
2. **Update**: change packages, files or containers, and restart what needs it.
3. **Check**: confirm the server answers correctly, with `uri` and `until`.
4. **Enable**: put it back in the load balancer.
5. Move to the next batch.

Put the drain in `pre_tasks` and the enable in `post_tasks`, so the roles in between can be the same ones you use for a normal deployment.

## Try it

1. Add `serial: 1` to a play that targets two hosts and watch the output: one `PLAY` header per batch.
2. Add a task with `run_once: true` and see it run once per batch.
3. Add `delegate_to: localhost` to a debug task and see `web1 -> localhost` in the output.

## Common mistakes

- A rolling play without a health check: you'll roll a broken release onto every server, one at a time.
- Expecting `serial` alone to stop the play when one host in a larger batch fails.
- `run_once` for a migration with `serial`, which runs it once per batch.
- Forgetting that the drained host stays out of rotation when the play stops.

## Key terms

- **serial**: the batch size for running a whole play.
- **max_fail_percentage**: the share of a batch allowed to fail before the play stops.
- **delegate_to**: run a task on another host on behalf of the current one.
- **run_once**: run a task on one host only.
