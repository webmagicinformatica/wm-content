# Ansible in CI/CD: lint, test and deploy from a pipeline

Linting and testing on your own machine is good; making them happen for **every** change is better. A pipeline runs the same checks on each pull request and, once a change is merged, can run the playbooks too. Think of an airport security line: every bag goes through the same checks before it can board.

## What to run on a pull request

From fastest to slowest:

1. **yamllint**: YAML formatting.
2. **ansible-lint**: rules and the required profile.
3. **ansible-playbook --syntax-check site.yml**: the playbooks load.
4. **Molecule**: each role's `molecule test`.
5. Optionally, **`--check --diff` against staging**: what the change would do to real servers, shown in the job log for reviewers.

Fast checks first, so a typo fails in seconds rather than after a ten-minute Molecule run.

## A GitHub Actions workflow

```yaml
name: CI
on:
  push:
  pull_request:

jobs:
  lint:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.13"
      - run: pip install -r requirements.txt
      - run: yamllint .
      - run: ansible-lint
      - run: ansible-playbook site.yml --syntax-check

  molecule:
    needs: lint
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.13"
      - run: pip install -r requirements.txt
      - run: molecule test
        working-directory: roles/nginx
```

The same `requirements.txt` you use locally pins the tools, so CI runs the same versions you do. Alternatively, run the jobs **inside your execution environment image**, which pins everything at once. The ansible-lint project also publishes a ready-made GitHub Action if you only need linting.

## Secrets in the pipeline

Anything that decrypts or connects is a **pipeline secret**: the vault password, the SSH private key, cloud credentials. Store them in the CI system's encrypted secrets, never in the repository:

```yaml
      - name: Write the vault password from a repository secret
        run: printf '%s\n' "$VAULT_PASSWORD" > ~/.vault_pass_lab && chmod 600 ~/.vault_pass_lab
        env:
          VAULT_PASSWORD: ${{ secrets.VAULT_PASSWORD }}
```

- Pass secrets through environment variables, not on the command line.
- Write files with `0600` permissions, and remove them at the end of the job.
- CI systems mask known secret values in logs, but don't print them on purpose.
- Pull requests from forks don't get your secrets, by design; plan checks that work without them.
- Prefer short-lived credentials, such as OpenID Connect from the pipeline to your cloud, over long-lived keys.

## Deploying on merge

A typical flow:

1. A pull request runs lint, syntax and Molecule.
2. A merge to `main` runs the playbook against **staging**.
3. A job for **production** waits for an approval. In GitHub, a protected **environment** with required reviewers does this; GitLab and Azure DevOps have the same idea.
4. The production job runs, with `serial` and health checks in the playbook doing the rest.

Keep production credentials attached to the production environment only, so staging jobs can't use them.

## ansible-pull: the pull model

Instead of a central machine pushing changes, each node can pull them:

```bash
ansible-pull -U https://github.com/example/fleet-config.git local.yml
```

Run from a timer on each server, `ansible-pull` clones the repository and runs the playbook against `localhost`. It suits large numbers of similar machines that may be offline at times, such as branch office servers or laptops. You lose the central view of results, so collect logs elsewhere.

## When to move to a controller

A pipeline is enough for many teams. When you need schedules, credentials that people can use without seeing, role-based access, an audit trail, and self-service buttons for other teams, a **controller** such as AWX or Red Hat Ansible Automation Platform's automation controller is the better fit. Your playbooks, roles, collections and execution environments move across unchanged.

## Try it

1. Add a workflow that runs `ansible-lint` on every push.
2. Make a lint error on a branch, open a pull request and watch the check fail.
3. Fix it and watch the check pass.

## Common mistakes

- Running Molecule before cheap checks.
- A vault password committed "just for CI".
- Production credentials available to every job.
- Tools installed without versions, so CI and laptops drift apart.

## Key terms

- **Pipeline secret**: an encrypted value the CI system gives to jobs.
- **Environment approval**: a manual gate before a job runs.
- **ansible-pull**: each node clones the repository and runs a playbook itself.
