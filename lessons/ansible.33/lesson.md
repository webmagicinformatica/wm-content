# ansible-navigator: run, explore and replay playbooks

`ansible-navigator` is a command-line tool that runs Ansible **inside an execution environment**. It replaces `ansible-playbook`, `ansible-doc`, `ansible-inventory` and `ansible-config` with subcommands, and adds two things they don't have: an interactive text interface for exploring results, and a saved record of every run. Think of it as a cockpit plus a flight recorder: you fly the same plane every time, and you can replay any flight afterwards.

## Running a playbook

```bash
ansible-navigator run site.yml
```

By default this opens the **interactive** text interface. You see a numbered list of plays with counts of ok, changed and failed tasks. Type a row's number to open it: a play shows its tasks, a task shows each host's result, and a result shows the full return data. Press `Esc` to go back up a level, and `:q` to leave. For row numbers above 9, type a colon first, such as `:12`.

For scripts, CI and anyone who prefers the usual output:

```bash
ansible-navigator run site.yml --mode stdout
```

Options after the playbook name are passed to Ansible: `--limit web1`, `--tags nginx`, `--check`, `-e app_version=2.0` all work as before.

The interactive view earns its keep after a failure. Instead of scrolling back through hundreds of lines, open the failed play, then the failed task, then the one host's result, and read the full return data, including `stderr`, `rc` and the module's arguments.


## Choosing the execution environment

| Option | Short | Purpose |
|---|---|---|
| `--execution-environment-image` | `--eei` | which image to run, such as `fleet-ee:1.0` |
| `--pull-policy` | `--pp` | `always`, `missing`, `never` or `tag` (the default: pull when the tag is `latest`) |
| `--container-engine` | `--ce` | `podman`, `docker` or `auto` |
| `--execution-environment` | `--ee` | `false` runs Ansible from your local install, without a container |

The default image is `ghcr.io/ansible/community-ansible-dev-tools:latest`.

Pin a tag in shared settings. With the default `tag` policy and an image tagged `latest`, navigator pulls a new image whenever one is published, so two runs a week apart can use different tools.


## ansible-navigator.yml

Put the settings in the project, so everyone runs with the same image and options:

```yaml
---
ansible-navigator:
  execution-environment:
    image: fleet-ee:1.0
    pull:
      policy: missing
    container-engine: docker
    volume-mounts:
      - src: ~/.vault_pass_lab
        dest: /root/.vault_pass_lab
        options: ro
  mode: stdout
  playbook-artifact:
    enable: true
    save-as: .artifacts/{playbook_name}-{time_stamp}.json
```

Navigator looks for `ansible-navigator.yml` in the current folder, then for `.ansible-navigator.yml` in your home folder, unless the `ANSIBLE_NAVIGATOR_CONFIG` environment variable points elsewhere. Command-line options override the file.

## Getting keys and secrets in

The project folder is mounted into the container at the same path, so relative paths in `ansible.cfg`, such as an SSH key file in the project, keep working. Navigator also passes your SSH agent in. For anything outside the project, such as a vault password file in your home folder, add a **volume mount**. Mount secrets read-only, and never copy them into the project.

If your servers are only reachable on your machine's own loopback address, as in a lab, add `container-options: ["--network=host"]` so the container shares the host's network.

## Playbook artifacts and replay

Every run can save a **playbook artifact**: a JSON file with every play, task and result. Open it later, even on another machine:

```bash
ansible-navigator replay .artifacts/site-2026-12-25T06:19:41.123437+00:00.json
```

Replay opens the same interactive view as the original run, without connecting to any server. Attach an artifact to a ticket and a colleague can see exactly what happened. Artifacts can contain sensitive values that weren't masked, so keep them out of Git (`.artifacts/` in `.gitignore`) and treat them like logs.

## Other subcommands

```bash
ansible-navigator collections            # collections in the image, and their docs
ansible-navigator images                 # local EE images and what's in them
ansible-navigator doc ansible.posix.authorized_key
ansible-navigator inventory --graph
ansible-navigator config                 # effective Ansible settings inside the EE
ansible-navigator settings --effective   # navigator's own settings
ansible-navigator exec -- ansible --version
```

`collections` and `images` are the quickest way to answer "what's actually in this EE?".

## Try it

1. Run `ansible-navigator run site.yml` and open one task's result for one host.
2. Run it again with `--mode stdout`.
3. Replay the artifact from the first run.

## Common mistakes

- Expecting files outside the project, such as `~/.vault_pass`, to be visible inside the container without a mount.
- Committing playbook artifacts.
- `--pull-policy always` on a slow connection, pulling a large image on every run.
- Testing with `--ee false` and assuming the EE behaves the same.

## Key terms

- **ansible-navigator**: runs Ansible commands inside an execution environment.
- **Playbook artifact**: a saved JSON record of a run.
- **Pull policy**: when navigator pulls the image.
