# Performance: forks, strategies, pipelining, async and fact caching

A playbook that takes a minute on three servers can take an hour on three hundred. Most of that time is waiting: for connections, for facts, for the slowest host. A few settings change that a lot. Think of **forks** as checkout lanes: more lanes serve more shoppers at once, as long as the shop has staff.

## Forks

`forks` is how many hosts Ansible works on at the same time. The default is **5**, so with 100 hosts each task runs in 20 rounds. Raise it in `ansible.cfg` or with `-f`:

```ini
[defaults]
forks = 50
```

Each fork is a process on the control node, using memory and CPU, and opening connections. Raise forks step by step and watch the control node; 50 to 100 is common for large fleets on a reasonable machine.

## Strategies

The **strategy** decides how hosts move through the tasks:

- **linear** (default): every host finishes a task before any host starts the next one. Output is easy to follow, but the slowest host sets the pace.
- **free**: each host runs through the play as fast as it can, without waiting for the others. Faster on mixed fleets; output is interleaved.
- **host_pinned**: like free, but a fork stays with one host until it finishes, which suits hosts with slow connections.

```yaml
- name: Patch everything
  hosts: all
  strategy: free
```

`serial` still applies: each batch uses the chosen strategy.

## Pipelining and connection reuse

For each task, Ansible normally copies the module to a temporary file over SSH and then runs it. **Pipelining** sends the module straight into Python's input instead, saving round trips:

```ini
[ssh_connection]
pipelining = True
```

If sudo on your servers has `requiretty` set, pipelining with `become` fails until that setting is removed; most current distributions don't set it. **ControlPersist** keeps each SSH connection open for 60 seconds by default, so tasks reuse it instead of logging in again.

## Facts: skip, limit or cache

Gathering facts costs a few seconds per host per play.

- `gather_facts: false` on plays that don't use facts.
- `gather_subset: [min]` or `[network]` when you need only some.
- Cache facts between runs:

```ini
[defaults]
gathering = smart
fact_caching = jsonfile
fact_caching_connection = .facts_cache
fact_caching_timeout = 86400
```

With `gathering = smart`, a play gathers facts only for hosts that aren't in the cache. Cached facts can be out of date: run `ansible all -m ansible.builtin.setup` to refresh them, or use `--flush-cache`.

## async and poll

A task that takes a long time, such as a big package upgrade, can hit SSH timeouts or block the play. Run it **asynchronously**:

```yaml
- name: Upgrade all packages in the background
  ansible.builtin.package:
    name: "*"
    state: latest
  async: 1800        # allow up to 30 minutes
  poll: 0            # don't wait; move on
  register: upgrade_job

- name: Wait for the upgrade to finish
  ansible.builtin.async_status:
    jid: "{{ upgrade_job.ansible_job_id }}"
  register: upgrade_result
  until: upgrade_result.finished
  retries: 60
  delay: 30
```

With `poll: 0` the task is fire and forget; `async_status` checks on it later. With `poll: 15` Ansible waits and checks every 15 seconds, which avoids SSH timeouts but still blocks.

## Finding slow tasks

Before tuning, measure. Two callbacks in the `ansible.posix` collection help:

```ini
[defaults]
callbacks_enabled = ansible.posix.profile_tasks, ansible.posix.timer
```

`profile_tasks` prints how long each task took and lists the slowest at the end; `timer` prints the total run time. Often one task, such as a package install or an apt cache update, takes most of the time.

## Lists instead of loops

Many modules accept a list. One package task with a list installs everything in one transaction; a loop runs the module once per item:

```yaml
- name: Tools are installed
  ansible.builtin.package:
    name: [git, tree, rsync]
    state: present
```

## Try it

1. Turn on `profile_tasks` and run a playbook; note the three slowest tasks.
2. Run it again with `pipelining = True` and compare the total.
3. Set `gathering = smart` with a fact cache and run twice: the second run skips gathering.

## Common mistakes

- Raising forks far beyond what the control node can handle.
- Using `free` and then expecting output in order.
- Forgetting that cached facts can be stale after a change.
- Looping over packages one by one.

## Key terms

- **forks**: hosts worked on in parallel.
- **strategy**: how hosts move through tasks (linear, free, host_pinned).
- **pipelining**: running modules without copying them to a temporary file.
- **async**: running a long task in the background.
