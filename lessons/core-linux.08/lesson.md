# Processes, signals and resource usage

A server feels slow. The fan on your laptop is loud. A script you started ten minutes ago is still running and you don't know why. Each of these is a question about **processes**: which programs are running, who started them, and how much CPU and memory they use. Once you can find a process and stop it cleanly, a runaway program stops being a mystery.

## What a process is

A program is a file on disk. A **process** is one running copy of a program. Run `sleep 60` in two terminals and you have two processes of the same program. Every process has:

- a **PID** (process ID): a number that identifies it while it runs
- a **parent** (PPID): the process that started it, usually your shell
- an **owner**: the user it runs as, which decides what files it can touch
- a **state**: running (`R`), sleeping and waiting for something (`S`), stopped (`T`), or a zombie (`Z`), a finished process whose parent has not collected it yet

Processes form a tree. The first process the kernel starts has PID 1, and every other process descends from it. When you log in, you get a shell, and each command you type in it becomes a child of that shell. `pstree` draws that tree, and `pstree -p` adds the PIDs.

## Listing processes: ps and pgrep

`ps` takes a snapshot of the processes at one moment.

| Command | What it shows |
|---|---|
| `ps` | Processes in your current terminal only |
| `ps aux` | Every process, with owner, `%CPU`, `%MEM`, state and the full command (BSD-style options, no dash) |
| `ps -ef` | Every process, with UID, PID and PPID, so you can see parents (System V style) |
| `pgrep name` | Only the PIDs of processes whose name matches |
| `pgrep -a name` | The PIDs and the full command lines |

`ps aux` and `ps -ef` both list everything; pick `-ef` when you care about parents and `aux` when you care about CPU and memory. A common pattern is `ps aux | grep nginx`, but `pgrep` is cleaner because it doesn't match its own `grep` line.

## Watching live: top and htop

`top` refreshes every few seconds. The top lines summarise the whole machine: uptime, load average, task counts, CPU use and memory. Below them is the process list, sorted by CPU use by default.

Useful keys in `top`:

- `P` sorts by CPU, `M` sorts by memory
- `k` asks for a PID and sends it a signal
- `1` shows each CPU separately
- `q` quits

`htop` is a friendlier version with colours, scrolling and mouse support. It is often not installed; on Ubuntu or Debian, `sudo apt install htop` adds it. It also quits with `q` (or F10).

## Signals: asking and forcing

You stop a process by sending it a **signal**, a small numbered message from the kernel. Three matter most:

| Signal | Number | Meaning |
|---|---|---|
| SIGTERM | 15 | "Please finish up and exit." The process can save its work, close files and clean up. This is the default. |
| SIGKILL | 9 | "Stop now." The kernel ends the process at once. It cannot be caught or ignored, so nothing gets cleaned up. |
| SIGHUP | 1 | "Hang up." Sent when a terminal closes; many services treat it as "reload your configuration". |

Think of a party. SIGTERM is asking a guest to leave: they find their coat and say goodbye. SIGKILL is the bouncer carrying them out: fast, but they leave their things behind. Always ask first, and send SIGKILL only when a process ignores SIGTERM.

The commands that send signals:

- `kill 4321` sends SIGTERM to PID 4321; `kill -9 4321` (or `kill -KILL 4321`) sends SIGKILL
- `pkill name` sends a signal to every process whose name matches
- `killall name` does the same with an exact name match

You can only signal your own processes. Signalling another user's process needs `sudo`.

## Foreground and background jobs

A command you type normally runs in the **foreground**: the shell waits until it finishes. Add `&` and it runs in the **background**, and you get your prompt back at once. The shell prints a job number and a PID, such as `[1] 4321`.

- `jobs` lists the jobs started from this shell
- **Ctrl+Z** pauses (stops) the foreground job
- `bg` lets a stopped job carry on in the background
- `fg` brings a job back to the foreground (`fg %2` for job 2)
- `kill %1` sends SIGTERM to job 1

Last, `nice` starts a command with a lower priority, so it gets CPU time only when others don't need it: `nice -n 10 tar -czf backup.tar.gz data/`.

## Worked example: stopping a runaway process

Something is using all of one CPU. Start a stand-in for it, find it and stop it:

```text
$ yes > /dev/null &
[1] 4321
$ pgrep -a yes
4321 yes
$ ps -o pid,ppid,user,stat,%cpu,cmd -p 4321
  PID  PPID USER     STAT %CPU CMD
 4321  4100 asha     R    99.0 yes
$ kill 4321
$ jobs
[1]+  Terminated              yes > /dev/null
```

`yes` prints "y" forever, and `> /dev/null` throws the output away, so it only burns CPU. `ps` shows it running (`R`) at nearly 100% of one CPU, owned by `asha`, with the shell as its parent. A plain `kill` sends SIGTERM, and `jobs` confirms it ended. If it had ignored SIGTERM, `kill -9 4321` would end it, and `jobs` would say `Killed`.

## Try it

1. Start a background job: `sleep 300 &`. Note the job number and PID.
2. List it with `jobs` and find it with `pgrep -a sleep`.
3. Start another one in the foreground: `sleep 400`. Press **Ctrl+Z**, then run `jobs`. You should see it as `Stopped`.
4. Run `bg`, then `jobs` again: both jobs are now `Running`.
5. Open `top`, press `M` to sort by memory, then `q` to quit.
6. Clean up: `kill %1 %2`, then `jobs` to check that both are gone.

## Common mistakes

- Reaching for `kill -9` first. The process gets no chance to save data or remove lock files.
- Killing the wrong process because a name matched more than you expected. Run `pgrep -a name` before `pkill name`.
- Thinking `kill` only kills. It sends a signal; SIGTERM is just the default.
- Closing a terminal and expecting background jobs to keep running. The terminal's SIGHUP usually ends them.
- Reading `%CPU` over 100% as an error. On a machine with several CPUs, one process can use more than one.

## Key terms

- **Process**: a running copy of a program, with its own PID.
- **PID / PPID**: the process ID, and the ID of the parent that started it.
- **Signal**: a numbered message sent to a process, such as SIGTERM (15) or SIGKILL (9).
- **Job**: a process started from your shell, which `jobs`, `fg` and `bg` manage.
- **Foreground / background**: whether the shell waits for a command or gives the prompt back at once.
