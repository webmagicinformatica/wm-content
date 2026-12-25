# Lab: Set up the Docker lab in a Codespace and run your first containers

**Goal:** create your own private repository `docker-lab` with a dev container that runs Docker Engine 29 and Docker Compose v5, open it in a GitHub Codespace, and run your first containers: `hello-world` and an nginx web server you open in the browser. Every later lab continues in this repository, one folder per lab.

**Where and cost:** a GitHub Codespace in your browser, with Docker running inside it (Docker-in-Docker). You install nothing on your computer and need no card. Personal GitHub accounts get a free monthly Codespaces allowance; check the current GitHub Codespaces billing page, and stop the Codespace when you take a break. About 25 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic terminal skills: `cd`, `ls`, `cat`.

## 1. Create the repository and its dev container

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `docker-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select **Add file > Create new file**. In the name box, type `.devcontainer/devcontainer.json` (typing the `/` creates the folder).
5. Paste this into the editor:

   ```json
   {
     "name": "docker-lab",
     "image": "mcr.microsoft.com/devcontainers/base:ubuntu-24.04",
     "features": {
       "ghcr.io/devcontainers/features/docker-in-docker:2": {
         "moby": false,
         "dockerDashComposeVersion": "none"
       }
     }
   }
   ```

   The file asks for an Ubuntu 24.04 image with one extra: a Docker Engine running inside the Codespace. `"moby": false` installs Docker's own packages (Docker Engine, the CLI, Buildx and the Compose plugin) instead of the Moby builds, and `"dockerDashComposeVersion": "none"` stops the feature from copying an older standalone `docker-compose` binary over that plugin, so `docker compose` is the current Compose v5.
6. Select **Commit changes...**, keep **Commit directly to the main branch**, and select **Commit changes**.

## 2. Open the Codespace and check the versions

7. Select the green **Code** button, open the **Codespaces** tab and select **Create codespace on main**. VS Code opens in the browser after two or three minutes while the dev container is built.
8. If no terminal is open, open one with **Terminal > New Terminal** from the menu (the three-line icon at the top left). Check where you are and what is installed:

   ```bash
   pwd
   docker version
   ```

   `pwd` prints `/workspaces/docker-lab`. `docker version` prints two parts. **Client: Docker Engine - Community** is the `docker` command, with `Version: 29.10.x`. **Server: Docker Engine - Community** is the engine, with `Engine Version: 29.10.x` and, under it, `containerd` and `runc` versions. The Server part proves the CLI can reach a running engine. If you see `Cannot connect to the Docker daemon` instead, wait a minute (the engine starts with the Codespace) and run it again.
9. Read the engine's own view and the Compose version:

   ```bash
   docker info
   docker compose version
   docker buildx version
   ```

   In `docker info`, find **Server Version** (`29.10.x`), **Storage Driver**, **Cgroup Version** and **Operating System**, and note that **Containers** and **Images** are both 0. `docker compose version` prints `Docker Compose version v5.8.x`, and `docker buildx version` prints a `v0.39.x` version.

## 3. Run hello-world

10. Run the test image:

    ```bash
    docker run hello-world
    ```

    The first lines are `Unable to find image 'hello-world:latest' locally` and the pull progress, then `Hello from Docker!` and a numbered list. Match each line to what happened:

    | Output line | What the engine did |
    |---|---|
    | 1. The Docker client contacted the Docker daemon. | Your `docker` command sent the request to the engine |
    | 2. The Docker daemon pulled the "hello-world" image from the Docker Hub. | The image wasn't local, so the engine downloaded it (the `Pulling from library/hello-world` lines) |
    | 3. The Docker daemon created a new container from that image... | It made a container and started its one program |
    | 4. The Docker daemon streamed that output to the Docker client... | The program's output came back to your terminal, then the program ended |

11. See what is left behind:

    ```bash
    docker ps
    docker ps -a
    ```

    `docker ps` shows only running containers, so its list is empty. `docker ps -a` shows the hello-world container with the status `Exited (0)`: its program finished successfully, and the stopped container still exists.

## 4. Run a web server and open it in the browser

12. Start nginx in the background, publishing host port 8080 to the container's port 80:

    ```bash
    docker run -d --name web -p 8080:80 nginx:1.30
    ```

    Docker pulls `nginx:1.30` and prints a long container ID. `-d` runs it in the background, `--name web` gives it a name, and `-p 8080:80` forwards port 8080 of the Codespace to port 80 inside the container.
13. Check it from the terminal:

    ```bash
    docker ps
    curl -s localhost:8080 | head -n 4
    ```

    `docker ps` shows one row: the container ID, the image `nginx:1.30`, the command, when it was created, a status such as `Up 5 seconds`, the ports `0.0.0.0:8080->80/tcp` and the name `web`. `curl` prints the start of an HTML page with `<title>Welcome to nginx!</title>`.
14. Open it in the browser. A notification usually appears at the bottom right: **Your application running on port 8080 is available**; select **Open in Browser**. If you missed it:
    - Open the **Ports** tab in the bottom panel (next to **Terminal**).
    - Find port **8080** in the list. If it isn't there, select **Forward a Port**, type `8080` and press **Enter**.
    - Hover over the **Forwarded Address** and select the globe icon (**Open in Browser**).

    A new tab shows the nginx welcome page, headed `Welcome to nginx!`. The request travelled from your browser to the Codespace's forwarded port, then through the published port into the container. The port stays private to your GitHub account unless you change its visibility.
15. Read the server's log of your visit:

    ```bash
    docker logs web
    ```

    The last lines include a `GET / HTTP/1.1` request with status `200`.

## 5. Stop, remove and record

16. Stop and remove the web server and the hello-world container:

    ```bash
    docker stop web
    docker rm web
    docker rm $(docker ps -aq --filter ancestor=hello-world)
    docker ps -a
    ```

    `docker stop` and `docker rm` each print the name `web`. The last command prints only the column headings: no containers are left.
17. List the images you downloaded:

    ```bash
    docker images
    ```

    You see `hello-world:latest` and `nginx:1.30`. Images stay after their containers are removed, so the next run starts without a download.
18. Record what you ran in the repository's README and commit it:

    ```bash
    cat >> README.md <<'EOF'

    ## Lab notes: first containers

    - `docker version`: Client and Server both Docker Engine 29.10
    - `docker run hello-world`: client -> daemon -> pull -> container -> output
    - `docker run -d --name web -p 8080:80 nginx:1.30`: nginx on port 8080, opened from the Ports tab
    - Cleaned up with `docker stop`, `docker rm`; `docker ps -a` is empty
    EOF
    git add README.md
    git commit -m "Docker lab: first containers"
    git push
    ```

    The commit appears on your repository's page on GitHub.

## Check your work

- `docker version` shows a **Server** section with Engine 29.x.
- `docker run hello-world` printed `Hello from Docker!` with its four steps.
- The nginx welcome page opened in the browser through the forwarded port 8080.
- `docker ps -a` is empty after the clean-up, and `README.md` on GitHub has your lab notes.

## Clean up

- The containers were removed in step 16. Keep the images; later labs use nginx again.
- Keep the repository and the Codespace: every later lab continues in them.
- Stop the Codespace when you take a break (**Code > Codespaces**, **...** next to it, **Stop codespace**, or let it time out): it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
