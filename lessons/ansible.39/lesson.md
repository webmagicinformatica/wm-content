# Event-Driven Ansible: rulebooks that react to events

Usually a person, a schedule or a pipeline starts a run. **Event-Driven Ansible (EDA)** starts automation when something happens: a monitoring alert, a webhook from another tool, a message on a queue. Think of a smoke alarm wired to a sprinkler: the event triggers the rule, and the rule runs the response.

## Rulebooks

A **rulebook** is a YAML file with three parts:

- **sources**: where events come from;
- **rules**: each with a **condition** on the event;
- **actions**: what to do when a condition matches.

```yaml
---
- name: React to web alerts
  hosts: web
  sources:
    - ansible.eda.webhook:
        host: 127.0.0.1
        port: 5000
  rules:
    - name: Restart nginx when a web node is down
      condition: event.payload.status == "down" and event.payload.service == "nginx"
      action:
        run_playbook:
          name: restart-nginx.yml
          extra_vars:
            target: "{{ event.payload.host }}"
```

It looks like a play on purpose: a name, the `hosts` actions may target, then sources and rules in place of tasks.

## Sources

Event sources are plugins in collections, mostly **ansible.eda**:

| Source | Events from |
|---|---|
| `ansible.eda.webhook` | HTTP POST requests from any tool |
| `ansible.eda.alertmanager` | Prometheus Alertmanager alerts |
| `ansible.eda.kafka` | messages on a Kafka topic |
| `ansible.eda.url_check` | a URL it polls, reporting up or down |
| `ansible.eda.range` | numbers, for testing rules |

Vendors publish sources for their own tools too, such as cloud event services and monitoring products.

## Conditions

A condition is an expression on the event. A webhook event's JSON body is in `event.payload`:

```yaml
condition: event.payload.status == "down"
condition: event.payload.severity in ["critical", "high"]
condition: event.payload.host is defined
```

Conditions can combine with `and` and `or`, and a rule can wait for several events with `all` or `any`. Rules are checked in order, and by default only the first rule that matches an event fires; set `match_multiple_rules: true` on the ruleset to let every matching rule fire. Keep them specific: a rule that matches too much runs automation you didn't intend.

## Actions

- `run_playbook`: run a playbook, passing event data as `extra_vars`.
- `run_job_template`: launch a job template on a controller.
- `run_module`: run one module.
- `debug`, `print_event`: show the event, useful while you build rules.
- `set_fact`, `post_event`: feed facts or new events back into the rule engine.

## Running rulebooks

On the command line, **ansible-rulebook** runs a rulebook:

```bash
ansible-rulebook -r rulebooks/web-alerts.yml -i inventory/ --print-events
```

- It needs a **Java runtime** (version 17 or later) for its rules engine, plus the `ansible-rulebook` Python package and the `ansible.eda` collection.
- It keeps running and listening; it prints nothing until an event arrives.
- `run_playbook` runs a copy of the playbook from a temporary folder, where Ansible doesn't find your `ansible.cfg` and the `group_vars/` beside your playbooks aren't loaded. Point `ANSIBLE_CONFIG` at your `ansible.cfg`, and give connection settings such as the user as environment variables or in the inventory.

In Ansible Automation Platform, the **Event-Driven Ansible controller** runs rulebooks as a service, in decision environments (EEs for rulebooks), and usually launches job templates on automation controller, so RBAC, credentials and logs apply to every response.

## Good first uses

- Restart a service when monitoring says it's down, then check it answers.
- Gather diagnostics and attach them to an incident ticket.
- Open a ticket, or post to chat, when an alert fires.
- Run a compliance check when a new server appears.

Keep a person in the loop for risky actions: let EDA collect information and propose a fix, and use a workflow approval before anything destructive. Make the response idempotent, and limit how often a rule can fire so a flapping alert doesn't restart a service every few seconds.

## Try it

1. Write a rulebook with the `ansible.eda.range` source and a `debug` action.
2. Change it to a webhook source and send a test event with `curl`.
3. Add a `run_playbook` action for a harmless playbook.

## Common mistakes

- Conditions so broad that every event matches.
- Destructive actions with no human approval.
- Forgetting that `run_playbook` runs from a temporary copy.
- A webhook listening on all interfaces with no authentication.

## Key terms

- **Rulebook**: sources, rules and actions in YAML.
- **Event source**: a plugin that turns alerts, webhooks or messages into events.
- **ansible-rulebook**: the command that runs rulebooks; it needs Java.
