# Lab: Build a custom execution environment

**Goal:** build an execution environment that holds exactly what your project needs: a pinned ansible-core, the four collections in your requirements file, the `requests` library for the Docker inventory plugin and an SSH client. You'll write `execution-environment.yml` (version 3), build it with ansible-builder, check its contents with ansible-navigator, and switch the project to it, so the Docker inventory source works inside the container and the project no longer needs its own copy of the collections.

**Where and cost:** your `ansible-lab` Codespace with the navigator settings from the previous lab. The build downloads a Fedora base image and packages, a few hundred megabytes, and takes about two minutes. No cloud account, no cost beyond the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-navigator run site.yml --mode stdout
  ```

  The run ends with `changed=0` and `failed=0` for all four hosts, after warnings about the Docker inventory source.
- `ansible-builder --version` prints a version number (3.x). It came with the development tools.

## 1. Add the Docker collection to your requirements

1. The Docker inventory plugin comes from `community.docker`. Add it to `collections/requirements.yml`, so the file lists everything the project uses:

   ```yaml
     - name: community.docker
       version: ">=5.0.0,<6.0.0"
   ```

   The file now pins four collections: `community.general`, `ansible.posix`, `ansible.mariadb` and `community.docker`.

## 2. The definition

2. Create a folder for the EE's files:

   ```bash
   mkdir ee
   ```

3. `ee/requirements.txt`, the Python libraries:

   ```text
   requests
   # Avoids a noisy deprecation warning from ansible-core 2.22 with cryptography 50.
   cryptography<50
   ```

4. `ee/bindep.txt`, the system packages:

   ```text
   openssh-clients [platform:rpm]
   ```

   `[platform:rpm]` means "on RPM-based systems such as Fedora". Ansible needs an SSH client to reach the fleet.
5. `ee/execution-environment.yml`:

   ```yaml
   ---
   version: 3

   images:
     base_image:
       name: quay.io/fedora/fedora:45

   dependencies:
     python_interpreter:
       package_system: python3
       python_path: /usr/bin/python3
     ansible_core:
       package_pip: ansible-core==2.22.1
     ansible_runner:
       package_pip: ansible-runner
     galaxy: ../collections/requirements.yml
     python: requirements.txt
     system: bindep.txt

   options:
     package_manager_path: /usr/bin/dnf
     tags:
       - fleet-ee:1.0
   ```

   - The base image is pinned to Fedora 45, which doesn't include Python, so `python_interpreter` installs it.
   - `galaxy` points at the requirements file your project already uses. Paths are relative to the definition file, hence `../`.
   - `tags` names the image and gives it a version.

## 3. Build it

6. First, see what ansible-builder will do without building anything:

   ```bash
   cd ee
   ansible-builder create
   ls context
   head -40 context/Dockerfile
   ```

   `context/` holds a generated Dockerfile and a `_build` folder with your three files and helper scripts. The Dockerfile has stages named `base`, `galaxy`, `builder` and `final`.
7. Build the image:

   ```bash
   ansible-builder build --container-runtime docker -v 2
   cd ..
   ```

   You see the stages run: installing Python and ansible-core, installing your collections from Galaxy, working out Python and system dependencies, and assembling the final image. It ends with `Complete! The build context can be found at: .../ee/context`.
8. Keep the generated context out of Git; it's rebuilt every time:

   ```bash
   echo "ee/context/" >> .gitignore
   ```

## 4. Check what's inside

9. List local execution environments:

   ```bash
   docker images fleet-ee
   ansible-navigator images --mode stdout | grep -E "full_name|execution_environment"
   ```

   `fleet-ee:1.0` is listed at roughly 550 MB, a quarter of the community image, and navigator marks it as an execution environment.
10. Check its versions:

    ```bash
    docker run --rm fleet-ee:1.0 ansible --version | head -1
    docker run --rm fleet-ee:1.0 ansible-galaxy collection list
    ```

    `ansible [core 2.22.1]`, and exactly your four collections, plus `community.library_inventory_filtering_v1`, which `community.docker` depends on.

## 5. Switch the project to your EE

11. In `ansible-navigator.yml`, change the image and the pull policy, and give the container the Docker socket so the inventory plugin can ask Docker for the fleet:

    ```yaml
    ---
    ansible-navigator:
      execution-environment:
        image: fleet-ee:1.0
        pull:
          policy: never
        container-engine: docker
        container-options:
          - --network=host
        volume-mounts:
          - src: ~/.vault_pass_lab
            dest: /root/.vault_pass_lab
            options: ro
          - src: /var/run/docker.sock
            dest: /var/run/docker.sock
      playbook-artifact:
        enable: true
        save-as: .artifacts/{playbook_name}-{time_stamp}.json
      logging:
        file: .artifacts/ansible-navigator.log
    ```

    `policy: never` because the image only exists on this machine; there's nothing to pull. Mounting the Docker socket gives the container control of Docker: fine for a lab, but think twice before doing it with real systems.
12. The collections now live in the image, so the project's own copies aren't needed. Remove the `collections_path = ./collections` line from `ansible.cfg`, and delete the installed copies (the requirements file stays):

    ```bash
    sed -i '/^collections_path/d' ansible.cfg
    rm -rf collections/ansible_collections
    ```

    Local runs with `ansible-playbook` keep working: they use the same collections bundled with the `ansible` package.
13. Check the collections navigator sees now:

    ```bash
    ansible-navigator collections --mode stdout | grep -E "^  (name|path):"
    ```

    Every collection except `ansible.builtin`, which comes with ansible-core itself, is under `/usr/share/ansible/collections/` inside the image: the project brings no collections of its own.
14. Check the inventory:

    ```bash
    ansible-navigator inventory --graph --mode stdout
    ```

    No warnings this time, and `role_web`, `role_db` and `role_lb` are back: the Docker source works inside the container.
15. Run the stack:

    ```bash
    ansible-navigator run site.yml --mode stdout
    ansible-playbook site.yml
    ```

    Both report `changed=0` and `failed=0` for web1, web2, db1 and lb1: the same result from your EE and from your local install.

## 6. A new version

16. Suppose you add a collection next month. You'd change the requirements file, then build with a new tag and switch the settings to it:

    ```bash
    (cd ee && ansible-builder build --container-runtime docker -t fleet-ee:1.1)
    docker images fleet-ee
    ```

    Both `1.0` and `1.1` are listed. Keep `ansible-navigator.yml` on `fleet-ee:1.0` for now; a team would push both tags to a registry and move everyone to `1.1` when it's tested.

## Troubleshooting

- **`unknown plugin 'community.docker.docker_containers'` inside the EE:** `collections_path = ./collections` is still in `ansible.cfg`; it replaces the default search path, so the collections in the image are hidden.
- **`Error while fetching server API version` from the Docker source:** the Docker socket mount is missing from `ansible-navigator.yml`.
- **The build fails at the `dnf` step:** check `package_manager_path`, and that the base image name and tag are spelled exactly.
- **`pull policy never` and `image not found`:** the tag in `ansible-navigator.yml` doesn't match the tag you built; compare with `docker images fleet-ee`.

## Check your work

- `docker run --rm fleet-ee:1.0 ansible-galaxy collection list` shows exactly your pinned collections and their dependency.
- `ansible-navigator inventory --graph --mode stdout` shows the `role_` groups with no warnings.
- `ansible-navigator run site.yml --mode stdout` reports `changed=0` with `fleet-ee:1.0`.

## Clean up

Remove the test tag, keep `fleet-ee:1.0`, and commit the definition:

```bash
docker rmi fleet-ee:1.1
git add -A && git commit -m "Custom execution environment fleet-ee 1.0"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
