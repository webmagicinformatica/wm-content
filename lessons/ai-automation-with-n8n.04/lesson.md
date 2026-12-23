# Run n8n on your computer with Docker

You want to try n8n today, with no sign-up, no trial clock and nothing leaving your laptop. Two commands give you exactly that: a private n8n running on your own computer, open in your browser. This page explains each part of those commands, so you know what you are running and why your work survives a restart.

## Docker in one line

**Docker** runs an app in a **container**: a sealed package that holds the app and everything it needs, so it runs the same way on any computer. From n8n 3.0, Docker is the supported way to self-host n8n.

- **Windows or macOS**: install **Docker Desktop** from docker.com and start it. Wait until it says Docker is running.
- **Linux**: install **Docker Engine** for your distribution.

You type the commands below in a terminal: **Terminal** on macOS and Linux, **PowerShell** on Windows.

## The two commands

First, create a **volume**, a named storage area that Docker keeps outside the container:

```bash
docker volume create n8n_data
```

Then start n8n:

```bash
docker run -it --rm --name n8n -p 5678:5678 -e GENERIC_TIMEZONE="Asia/Kolkata" -e TZ="Asia/Kolkata" -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true -v n8n_data:/home/node/.n8n n8nio/n8n
```

Replace `Asia/Kolkata` with your own time zone, such as `Europe/London` or `America/New_York`. The first run downloads the n8n image, which can take a few minutes. When the logs say the editor is accessible, n8n is ready.

## What each part does

| Part | What it does |
|---|---|
| `docker run` | Starts a new container |
| `-it` | Keeps it attached to your terminal, so you see the logs and can stop it |
| `--rm` | Removes the container when it stops (your data is safe in the volume) |
| `--name n8n` | Gives the container a name |
| `-p 5678:5678` | Connects port 5678 on your computer to n8n's port inside the container |
| `-e GENERIC_TIMEZONE=...` | The time zone n8n uses for schedule-based nodes, such as the Schedule Trigger |
| `-e TZ=...` | The container's system time zone |
| `-e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true` | Makes n8n keep its settings file readable only by its own user |
| `-v n8n_data:/home/node/.n8n` | Mounts the volume where n8n keeps its data |
| `n8nio/n8n` | The official n8n image |

## Why the volume matters

The container is rebuilt from the image every time you start it, and `--rm` throws it away when you stop it. Anything saved only inside the container would be lost.

The volume is mounted at `/home/node/.n8n`, the folder where n8n keeps its data. By default, n8n stores your workflows, credentials and past executions there in a small **SQLite** database. The folder also holds the **encryption key** that n8n uses to protect your saved credentials. Because the volume lives outside the container, all of it survives.

A helpful picture: the container is a rented flat that is rebuilt each time you arrive, and the volume is your storage locker. Your things wait in the locker, whatever happens to the flat.

## First start

1. Open **http://localhost:5678** in your browser. `localhost` means your own computer.
2. Create the **owner account**: your name, email and a password. This account lives only in your n8n, on your computer.
3. n8n may offer a **free licence key** if you register your instance with an email address. It is optional. It unlocks a few extra features, such as folders, debugging past executions in the editor and custom execution data.
4. You arrive at an empty canvas, ready to build.

## Stop and start again

- **Stop**: press **Ctrl+C** in the terminal where n8n is running. The container stops and is removed.
- **Start again**: run the same `docker run` command. Your owner account and workflows are still there, because they live in the volume.

Don't delete the `n8n_data` volume unless you want to lose everything in it.

## Docker Compose for a longer-running setup

A long command is fine for learning. For an n8n that runs for weeks, the documented way is **Docker Compose**: you write the settings in a file once, then start n8n with one short command. Check the current n8n documentation for its Compose setup.

## Worked example: Priya's laptop

Priya works in Bengaluru. She installs Docker Desktop, creates `n8n_data` and runs the command with `Asia/Kolkata`. She opens localhost:5678, creates her owner account and builds a small workflow with a Schedule Trigger set to 9:00. Because `GENERIC_TIMEZONE` is `Asia/Kolkata`, it means 9:00 in India, not 9:00 in another time zone. In the evening she presses Ctrl+C. Next morning she runs the same command, and her workflow is still there.

## Try it

1. Install Docker Desktop (or Docker Engine on Linux) and make sure it is running.
2. Run `docker volume create n8n_data`.
3. Run the `docker run` command with your own time zone.
4. Open http://localhost:5678 and create the owner account.
5. Press Ctrl+C, run the command again and sign in. Your account is still there.
6. Clean up: stop n8n with Ctrl+C. Keep the volume if you will use n8n again.

## Common mistakes

- **Forgetting the `-v` part.** Without the volume, everything is lost when the container stops.
- **Port already in use.** If another app uses 5678, the command fails. Close that app, or change the left number, for example `-p 5679:5678`, and open localhost:5679.
- **Wrong time zone.** Schedules run at the wrong hour if `GENERIC_TIMEZONE` is not your time zone.
- **Docker Desktop not running.** Start it before you run the commands.

## Key terms

- **Docker**: a tool that runs apps in containers.
- **Container**: a sealed, disposable package running an app.
- **Image**: the template a container is built from, here `n8nio/n8n`.
- **Volume**: storage that Docker keeps outside the container, so data survives restarts.
- **Port**: a numbered door on your computer that an app listens on; n8n uses 5678.
- **Encryption key**: the secret n8n uses to protect saved credentials; it is kept in the volume.
- **Owner account**: the first user of a self-hosted n8n.
