# Lab: Fix a broken container and a failing health check

**Goal:** Start a small Docker Compose stack that has two faults: one container keeps exiting and restarting, and another runs but fails its health check. You find each cause with `docker compose ps`, `docker compose logs` and `docker inspect`, fix the wrong environment variable and the wrong port, check that both services are healthy, and add both cases to `docs/troubleshooting-notes.md`.

**Where and cost:** Continue in your `devops-portfolio-app` Codespace from the previous lab. Allow about 15 minutes. It uses two small public images (`postgres:16-alpine` and `nginx:1.28-alpine`) and counts against your personal account's free Codespaces allowance; stop the Codespace when you finish.

## Before you start

- Open a terminal in the Codespace (**Terminal > New Terminal**) and check that Docker works:

  ```bash
  docker compose version
  ```

  You should see a Docker Compose version line.
- This lab uses its own folder, `~/lab-compose`, so it doesn't touch the project's own `docker-compose.yml`. If the project's monitoring stack is running, that's fine: this stack uses host port 8081 only.

## Step 1: Create and start the broken stack

1. Create the folder and the broken Compose file:

   ```bash
   mkdir -p ~/lab-compose && cd ~/lab-compose
   cat > docker-compose.yml <<'EOF'
   name: lab08

   services:
     db:
       image: postgres:16-alpine
       restart: unless-stopped
       environment:
         POSTGRES_USER: postgres
         POSTGRES_PASSWD: lab-only-password   # lab value only, never a real password
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U postgres"]
         interval: 5s
         timeout: 3s
         retries: 5

     web:
       image: nginx:1.28-alpine
       restart: unless-stopped
       ports:
         - "8081:80"
       healthcheck:
         test: ["CMD-SHELL", "wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1"]
         interval: 5s
         timeout: 3s
         retries: 3
   EOF
   ```

   The top-level `name: lab08` fixes the project name, so the containers are called `lab08-db-1` and `lab08-web-1`.

2. Start the stack in the background:

   ```bash
   docker compose up -d
   ```

   Docker pulls both images the first time, then prints `Started` for both containers. Wait about 30 seconds before the next step, so the health checks have time to run.

## Step 2: Read the symptoms

1. List the containers, including any that are not running:

   ```bash
   docker compose ps -a
   ```

   You should see two different problems:
   - `lab08-db-1` with a status such as `Restarting (1) 5 seconds ago`. The container exits with code 1, and the `unless-stopped` restart policy starts it again.
   - `lab08-web-1` with `Up ... (unhealthy)`. The container runs, but its health check fails.

2. Clarify before you fix: two services, two different symptoms, both since the stack started. Nothing has changed apart from the Compose file, so the file is the first suspect.

## Step 3: Find why the database keeps restarting

1. Read the database container's logs:

   ```bash
   docker compose logs db --tail 20
   ```

   The output repeats a block that starts with `Error: Database is uninitialized and superuser password is not specified.` and says you must set `POSTGRES_PASSWORD` to a non-empty value.

2. Check how many times it has restarted and its last exit code:

   ```bash
   docker inspect --format '{{.RestartCount}} restarts, last exit code {{.State.ExitCode}}' lab08-db-1
   ```

   You see a restart count that keeps growing and exit code `1`.

3. Compare with the Compose file: the variable is spelled `POSTGRES_PASSWD`. The image ignores that name, so it sees no password and exits. **Cause: a wrong environment variable name.**

## Step 4: Find why the web health check fails

1. Read the health check results:

   ```bash
   docker inspect --format '{{json .State.Health}}' lab08-web-1 | python3 -m json.tool
   ```

   `Status` is `unhealthy`, `FailingStreak` keeps rising, and each `Log` entry has `ExitCode: 1` and the output `wget: can't connect to remote host (127.0.0.1): Connection refused`.

2. Check which port nginx really listens on inside the container:

   ```bash
   docker compose exec web netstat -tln
   docker compose exec web grep listen /etc/nginx/conf.d/default.conf
   ```

   `netstat` shows a `LISTEN` line for `0.0.0.0:80`, and the config says `listen 80;`. (A warning about `/proc/net/tcp6` can appear; you can ignore it.)

3. The health check calls port 8080, but nginx listens on port 80. The site works for users (try `curl -sI http://localhost:8081` and you see `200 OK`), yet anything that trusts the health status, such as a load balancer or an orchestrator, would treat the service as down. **Cause: a wrong port in the health check.**

## Step 5: Fix both faults and restart

1. Correct the variable name and the health check port. You can edit `~/lab-compose/docker-compose.yml` in the editor (**File > Open File...**), or run:

   ```bash
   sed -i 's/POSTGRES_PASSWD:/POSTGRES_PASSWORD:/; s#127.0.0.1:8080/#127.0.0.1:80/#' docker-compose.yml
   grep -n -E "POSTGRES_PASSWORD|127.0.0.1" docker-compose.yml
   ```

   The `grep` output should show `POSTGRES_PASSWORD: lab-only-password` and `http://127.0.0.1:80/`.

   The fixed parts of the file look like this:

   ```yaml
       environment:
         POSTGRES_USER: postgres
         POSTGRES_PASSWORD: lab-only-password   # lab value only, never a real password
   ```

   ```yaml
       healthcheck:
         test: ["CMD-SHELL", "wget -q -O /dev/null http://127.0.0.1:80/ || exit 1"]
   ```

2. Apply the changes. Compose recreates both containers because their configuration changed:

   ```bash
   docker compose up -d
   ```

3. Wait about 20 seconds, then check:

   ```bash
   docker compose ps
   ```

   Both containers show `Up ... (healthy)`.

4. Confirm each service from its own angle:

   ```bash
   docker compose logs db --tail 3
   curl -sI http://localhost:8081 | head -n 1
   ```

   The database log ends with `database system is ready to accept connections`, and `curl` prints `HTTP/1.1 200 OK`.

## Step 6: Add both cases to your notes

1. Open `docs/troubleshooting-notes.md` in `devops-portfolio-app` (from the previous lab) and add the two cases below. They use a shorter layout (symptom, cause, the command that found it, fix, prevent), which suits a single fault; Cases 1 and 2 kept the full clarify, isolate, fix, prevent steps. Both layouts are fine in one notes file:

   ```markdown
   ## Case 3: database container keeps restarting
   - Symptom: docker compose ps -a showed "Restarting (1)"
   - Cause: POSTGRES_PASSWORD was misspelled as POSTGRES_PASSWD, so the image saw no password and exited
   - Found with: docker compose logs db ("superuser password is not specified")
   - Fix: corrected the variable name, ran docker compose up -d
   - Prevent: validate required settings at start-up; review Compose changes in pull requests

   ## Case 4: web container unhealthy
   - Symptom: docker compose ps showed "(unhealthy)" while the site answered
   - Cause: the health check called port 8080, but nginx listens on 80
   - Found with: docker inspect (.State.Health log: connection refused) and netstat inside the container
   - Fix: changed the health check to port 80, ran docker compose up -d
   - Prevent: take the port from one setting; test health checks when ports change
   ```

2. Commit and push:

   ```bash
   cd /workspaces/devops-portfolio-app
   git add docs/troubleshooting-notes.md
   git commit -m "Add troubleshooting notes: restarting container and failing health check"
   git push
   ```

## Check your work

- `docker compose ps` in `~/lab-compose` shows both `lab08-db-1` and `lab08-web-1` as `Up ... (healthy)`.
- `docs/troubleshooting-notes.md` on github.com describes both faults with the symptom, the cause and the command that found it.

## Clean up

1. Stop and remove the lab stack, then delete its folder:

   ```bash
   cd ~/lab-compose && docker compose down && cd ~ && rm -rf ~/lab-compose
   ```

   `docker compose down` removes both containers and the `lab08_default` network. To free the image space as well, you can run `docker image rm postgres:16-alpine nginx:1.28-alpine`.

2. Keep `docs/troubleshooting-notes.md` in your repository as interview material.
3. Stop the Codespace: on github.com go to **Your codespaces**, click **...** next to it and choose **Stop codespace**.
