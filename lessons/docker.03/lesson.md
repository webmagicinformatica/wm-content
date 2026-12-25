# The container lifecycle: create, start, stop, kill, restart policies and exit codes

You stop a container and the terminal hangs for ten seconds before anything happens. Another container keeps restarting every few seconds, and `docker ps` shows `Restarting (1)`. A third one shows `Exited (137)`. All three are the container lifecycle talking to you, and once you can read it, these puzzles take minutes instead of hours.

## The states of a container

A container moves through a small set of states:

| State | Meaning |
|---|---|
| `created` | Made by `docker create` (or the first half of `docker run`), not started yet |
| `running` | Its main process is alive |
| `paused` | Its processes are frozen with `docker pause` |
| `restarting` | Docker is starting it again because of a restart policy |
| `exited` | The main process ended; the container and its files still exist |
| `dead` | Docker failed to remove it; rare |

`docker create` makes a container without starting it, and `docker start` starts a created or exited one. A container lives exactly as long as its **main process**, the one with PID 1 inside it. When that process ends, the container exits.

## Stopping politely and stopping hard

`docker stop` asks first:

1. It sends **SIGTERM** to PID 1, the signal that means "please shut down".
2. It waits, **10 seconds** by default (change it with `-t`, for example `docker stop -t 30 web`).
3. If the process is still running, it sends **SIGKILL**, which the kernel enforces immediately.

`docker kill` skips the asking and sends SIGKILL straight away, or another signal with `--signal`, for example `docker kill --signal HUP web` to ask some servers to reload.

## PID 1 and the ten-second wait

The ten-second hang usually means PID 1 ignored SIGTERM. Two common causes:

- **Shell form commands.** If an image's command is written as a plain string, Docker runs it as `sh -c "..."`. The shell becomes PID 1, and the shell does not always pass SIGTERM on to your program.
- **PID 1 is special.** The Linux kernel does not apply a signal's default action to PID 1. A program that never set up a SIGTERM handler simply doesn't react.

The fix is either an exec-form command in the image, or `--init`. With `docker run --init`, Docker starts a tiny init process (tini) as PID 1. It forwards signals to your program and reaps zombie processes, the finished child processes that nobody collected.

## Reading exit codes

When a container exits, Docker records the main process's exit code. `docker ps -a` shows it as `Exited (code)`, and `docker inspect --format '{{.State.ExitCode}}' name` prints it.

| Code | Usual meaning |
|---|---|
| 0 | Success: the process finished normally |
| 1 | An application error |
| 125 | `docker run` itself failed, for example an unknown option |
| 126 | The command was found but is not executable |
| 127 | The command was not found in the image |
| 137 | 128 + 9: killed by SIGKILL, often by the out-of-memory killer or `docker kill` |
| 143 | 128 + 15: ended by SIGTERM, a clean `docker stop` |

The rule behind the last two: a code above 128 means "killed by signal number code minus 128".

## Restart policies

A restart policy tells Docker what to do when a container exits. Set it with `--restart`:

| Policy | Restarts when |
|---|---|
| `no` | Never (the default) |
| `on-failure[:N]` | The exit code is not 0, optionally at most N times |
| `always` | Always; after a daemon restart it starts again even if you had stopped it by hand |
| `unless-stopped` | Like `always`, but a container you stopped stays stopped after a daemon restart |

Docker waits a little longer between each restart to avoid hammering the host. A restart policy keeps a service up after a rare crash. It is **not a fix** for a crash loop: if the app fails at start every time, restarting just repeats the failure. Read the logs and fix the cause.

## Removing containers

- `docker rm name` removes a stopped container and its writable layer.
- `docker rm -f name` stops it with SIGKILL first, then removes it.
- `docker container prune` removes **all** stopped containers; it asks for confirmation.
- `docker run --rm` removes the container automatically when it exits.

## Worked example

```bash
docker run -d --name sleeper alpine sleep 300
time docker stop sleeper                       # about 10 seconds
docker inspect --format '{{.State.ExitCode}}' sleeper    # 137

docker run -d --init --name sleeper2 alpine sleep 300
time docker stop sleeper2                      # well under a second
docker inspect --format '{{.State.ExitCode}}' sleeper2   # 143
```

`sleep` as PID 1 has no SIGTERM handler, so the first stop waits the full ten seconds and ends with SIGKILL: exit 137. With `--init`, tini receives SIGTERM, passes it on, and `sleep` ends at once: exit 143.

## Try it

1. Run the worked example and compare the two times and exit codes.
2. Run `docker run --name oops alpine nosuchcommand`, then `echo $?`: it prints 127, because the command was not found. `docker ps -a` lists the container as `Created`, since its process never started.
3. Run `docker run -d --name flaky --restart on-failure:3 alpine sh -c 'exit 1'`, wait a few seconds, and check `docker inspect --format '{{.RestartCount}}' flaky`.
4. Clean up: `docker rm -f sleeper sleeper2 oops flaky`.

## Common mistakes

- Treating `always` as a cure for a crash loop instead of reading the logs.
- Using a shell-form command and wondering why every stop takes ten seconds.
- Reading 137 as "the app crashed": check `OOMKilled` and whether someone ran `docker kill`.
- Running `docker container prune` on a shared host and removing other people's stopped containers.

## Key terms

- **PID 1**: the container's main process; the container lives as long as it does.
- **SIGTERM / SIGKILL**: the polite stop signal and the forced one.
- **Exit code**: the number a process returns; above 128 means killed by a signal.
- **Restart policy**: the rule Docker follows when a container exits.
- **tini**: the small init process that `--init` adds.
