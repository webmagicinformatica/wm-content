# Writing and tuning Falco rules: conditions, macros, lists and outputs

A task says: "Raise an alert whenever a package manager runs inside a container, and include the pod name." Falco is already installed and its default rules are running. You need to write one rule in the right file, with the right fields, and then prove it fires. Knowing the shape of a Falco rule makes this a few minutes' work.

## What a rule is made of

Falco reads system call events from the kernel (with the modern eBPF driver by default) and checks each against its rules. A rule is a YAML item with:

| Key | Purpose |
|---|---|
| `rule` | A unique name |
| `desc` | What it detects |
| `condition` | A filter expression over event fields; when it is true, the rule fires |
| `output` | The alert text, with `%field` placeholders filled from the event |
| `priority` | `EMERGENCY`, `ALERT`, `CRITICAL`, `ERROR`, `WARNING`, `NOTICE`, `INFORMATIONAL` or `DEBUG` |
| `tags` | Labels for grouping and filtering rules |

## Condition fields

| Field | Meaning |
|---|---|
| `evt.type` | The system call, such as `execve` or `openat` |
| `proc.name`, `proc.cmdline` | The process name and full command line |
| `fd.name` | The file or connection a call is about, such as `/etc/shadow` |
| `container.id` | The container (`host` for processes outside containers) |
| `k8s.pod.name`, `k8s.ns.name` | The pod and namespace |
| `user.name` | The user the process runs as |

Operators include `=`, `!=`, `in`, `startswith`, `contains`, `and`, `or` and `not`.

## Macros and lists

- A **list** is a named set of values: `- list: package_managers` with `items: [apt, apt-get, dpkg, yum, dnf, apk, pip]`.
- A **macro** is a named piece of condition. The default rules already define useful ones, such as `spawned_process` (a new program started), `container` (the event is inside a container) and `open_read` (a file opened for reading).

They keep conditions short and let you change one definition used by many rules.

## Where rules live

- `/etc/falco/falco_rules.yaml`: the default rules. **Do not edit it**; upgrades replace it.
- `/etc/falco/falco_rules.local.yaml`: your own rules and changes to default rules.
- `/etc/falco/rules.d/`: more rule files, loaded after the others.

Files are loaded in that order, so a later file can change a rule from an earlier one. Falco reloads changed rule files automatically by default; restarting the service also works.

## Changing an existing rule

Do not copy a default rule to change it. Use `override`, which says how each key changes:

```yaml
- rule: Terminal shell in container
  condition: and not k8s.ns.name = debug-tools
  override:
    condition: append
```

`append` adds to the existing condition; `replace` swaps it. The same works for `output`, `priority`, `desc` and `tags`, and `enabled: false` with `override: {enabled: replace}` turns a rule off. Older guides show `append: true` on the rule itself; current Falco versions use `override`. Check the Falco documentation for your version.

## A worked example

In `/etc/falco/falco_rules.local.yaml`:

```yaml
- list: package_managers
  items: [apt, apt-get, dpkg, yum, dnf, apk, pip, pip3]

- rule: Package manager in container
  desc: A package manager was run inside a container
  condition: spawned_process and container and proc.name in (package_managers)
  output: >-
    Package manager run in container (user=%user.name pod=%k8s.pod.name
    ns=%k8s.ns.name container=%container.id cmd=%proc.cmdline)
  priority: WARNING
  tags: [container, software_mgmt]
```

Trigger it with `kubectl exec <pod> -- apt-get update` (in an image that has apt), then read the alert.

A rule for reads of `/etc/shadow` follows the same pattern: `condition: open_read and container and fd.name = /etc/shadow`.

## Reading the alerts

- Installed as a package on the node: `journalctl -u` with the Falco service name. With the modern eBPF driver the unit is usually `falco-modern-bpf.service`; `systemctl list-units | grep falco` shows the name.
- Installed with Helm in Kubernetes: `kubectl logs -n falco -l app.kubernetes.io/name=falco`.
- Other outputs, such as a file, a program or an HTTP endpoint, are set in `/etc/falco/falco.yaml`.

Each alert line starts with the time and priority, followed by your output text with the fields filled in.

## Try it

1. On a test node with Falco, add the rule above to `falco_rules.local.yaml`.
2. Run a package manager in a test pod and find the alert with `journalctl` or `kubectl logs`.
3. Add an override that appends `and not k8s.ns.name = build` to your rule's condition, and check that runs in a `build` namespace are now ignored.
4. Clean up: remove your rule and override, delete the test pods, and let Falco reload.

## Exam tips

- Put new rules and overrides in `falco_rules.local.yaml` or `rules.d`, never in `falco_rules.yaml`.
- Copy field names from the task or from the Falco docs; a misspelt field stops the rules from loading.
- If the task asks for a specific output format, match it exactly, including field order.
- After a change, check Falco's own log for rule loading errors before you trigger the event.

## Key terms

- **Rule**: a condition, an output and a priority that together describe a behaviour to alert on.
- **Macro**: a reusable named condition.
- **List**: a reusable named set of values.
- **Override**: how a later rules file changes a key of an existing rule.
- **Output field**: a `%field` placeholder filled from the event.
