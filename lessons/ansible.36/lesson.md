# Testing roles with Molecule

A linter reads your code; it can't tell you whether nginx actually starts. **Molecule** tests a role by running it against a real, throwaway instance: a container, a VM or a cloud machine. It's a test kitchen: cook the dish on a fresh stove, cook it again to check nothing changes, taste it, then wash up.

## Scenarios

Tests live in the role, in `molecule/<scenario>/`. Most roles have one scenario called `default`:

```text
roles/nginx/molecule/default/
  molecule.yml        # settings and the test sequence
  create.yml          # start the test instance
  destroy.yml         # remove it
  converge.yml        # apply the role
  verify.yml          # check the result
  inventory/hosts.yml # how Ansible reaches the instance
  Dockerfile          # the test image (optional)
```

`molecule init scenario` scaffolds the files, and `ansible-creator` adds a scenario when it scaffolds a collection.

Because the instance is new every time, a passing test proves the role works from scratch, not just on a server that already has half of it in place. That is exactly the situation a rebuilt server, a new data centre or a disaster recovery puts your role in, and it's where untested roles fail.


## Ansible-native create and destroy

Current Molecule doesn't need a special driver plugin for each platform. `create.yml` and `destroy.yml` are ordinary playbooks that run on your machine, here with `community.docker`:

```yaml
- name: The test instance is running
  community.docker.docker_container:
    name: nginx-ubuntu
    image: molecule-ubuntu-systemd:24.04
    state: started
    privileged: true
    cgroupns_mode: host
    volumes: [/sys/fs/cgroup:/sys/fs/cgroup:rw]
    tmpfs: [/run, /run/lock]
```

The container runs systemd as its first process, so services can start just as on a server. A small inventory tells Ansible to reach it with the `community.docker.docker` connection, which runs commands with `docker exec` and needs no SSH. For a VM or cloud machine, `create.yml` uses that platform's modules instead.

The test image can come from a registry or be built by `create.yml` from a small Dockerfile in the scenario, using `community.docker.docker_image_build`. A built image is cached, so only the first run pays for the build; later runs start a container in a second or two.


## The test sequence

`molecule test` runs a fixed sequence of stages. You choose the stages in `molecule.yml`:

```yaml
scenario:
  test_sequence:
    - destroy       # remove anything left from a previous run
    - syntax        # ansible-playbook --syntax-check on converge.yml
    - create        # start a fresh instance
    - converge      # apply the role
    - idempotence   # apply it again: nothing may change
    - verify        # run the checks
    - destroy       # clean up
```

The full default list also has `dependency` (install required collections), `prepare` (set up the instance before the role, for example install a database the role needs), `side_effect` and `cleanup`.

The **idempotence** stage is the one people remember. It runs the role a second time and fails if any task reports `changed`. A task that always changes, such as a `command` without `changed_when`, is caught here.

## Developing with Molecule

```bash
molecule create      # start the instance
molecule converge    # apply the role; run again after each edit
molecule verify      # run the checks
molecule destroy     # remove the instance
molecule test        # the whole sequence, as CI runs it
```

While you work, keep the instance and run `converge` after each change, which takes seconds. To look around inside, `molecule login` works when the create playbook records how to connect; with a plain container, `docker exec -it nginx-ubuntu bash` does the same job.

## Verifying

`verify.yml` is a playbook too, so you check results with Ansible itself:

```yaml
- name: Fetch the home page
  ansible.builtin.uri:
    url: http://localhost/
    return_content: true
  register: nginx_test_home

- name: The page names this server and the app
  ansible.builtin.assert:
    that:
      - nginx_test_home.status == 200
      - "'Hello from nginx-ubuntu' in nginx_test_home.content"
```

`ansible.builtin.assert`, `uri`, `stat`, `command` with `changed_when: false` and `service_facts` cover most checks. **Testinfra**, a Python library, is an alternative if your team prefers writing tests in Python.

Good checks test **behaviour**, not just files: a page that answers with the right text tells you more than a configuration file that exists. Aim for a handful of assertions that would fail if the role stopped doing its job, such as the service answering, a port listening, or a setting showing up in the application's own status output.


## Several platforms

List more than one instance, such as Ubuntu and Rocky Linux, in `create.yml` and the inventory, and every stage runs on all of them. That's how you catch a package name that only exists on one family.

## Try it

1. Add a `default` scenario to a small role.
2. Run `molecule converge` twice and watch the second run report no changes.
3. Add one `assert` to `verify.yml` and run `molecule test`.

## Common mistakes

- Tests that pass on the second run only because the first run left state behind: always finish with `destroy`.
- A verify stage that checks nothing.
- Ignoring an idempotence failure.
- Building a large test image on every run when a cached one would do.

## Key terms

- **Scenario**: one set of Molecule tests for a role.
- **Converge**: apply the role to the test instance.
- **Idempotence stage**: a second run that must report no changes.
