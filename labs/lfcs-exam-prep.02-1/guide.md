# Lab: Find, archive and report files like an exam task

**Goal**

You will solve three exam-style tasks on `node1`: report large files owned by a user, report setuid programs, and archive a folder with its permissions, then restore it somewhere else. Each answer goes into a file at an exact path, the way exam tasks ask.

**Where and cost**

- **Environment:** `node1`, one of your Multipass lab servers. Start them with `multipass start node1 node2` if they are stopped.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- You built `node1` and `node2` in the lab on building your servers. Open a shell from your computer's terminal with `multipass shell node1`.
- Every command below runs on `node1` as root. Become root once:

  ```bash
  sudo -i
  ```

  The prompt changes to `root@node1:~#`.

## Build the practice tree

1. Create folders and files of different sizes. `head -c` copies an exact number of random bytes, so the sizes are real:

   ```bash
   mkdir -p /srv/data/{docs,logs,media}
   head -c 2M /dev/urandom > /srv/data/media/video1.bin
   head -c 3M /dev/urandom > /srv/data/media/video2.bin
   head -c 1500K /dev/urandom > /srv/data/logs/app.log
   head -c 10K /dev/urandom > /srv/data/logs/old.log
   echo "meeting at ten" > /srv/data/docs/notes.txt
   head -c 2M /dev/urandom > "/srv/data/docs/team plan.txt"
   ```

2. Give most of it to `ubuntu`, but keep one large file owned by root:

   ```bash
   chown -R ubuntu:ubuntu /srv/data
   chown root:root /srv/data/media/video2.bin
   chmod 640 /srv/data/logs/app.log
   ```

3. Look at the result:

   ```bash
   ls -lR /srv/data
   ```

   You see three folders and six files. `video2.bin` belongs to `root`, everything else to `ubuntu`, and `app.log` shows `-rw-r-----`. Note that one name, `team plan.txt`, contains a space.

## Task 1: large files owned by ubuntu

The task: "Find every file under `/srv/data` larger than 1 MB that is owned by user `ubuntu`, and write their full paths, one per line, to `/root/big-files.txt`."

1. Run the search without saving first, and read the list:

   ```bash
   find /srv/data -type f -user ubuntu -size +1M
   ```

   You see three paths: `video1.bin`, `app.log` and `team plan.txt`. `video2.bin` is large but owned by root, and `old.log` and `notes.txt` are too small.
2. Save it:

   ```bash
   find /srv/data -type f -user ubuntu -size +1M > /root/big-files.txt
   ```

3. Check it like a grader would:

   ```bash
   wc -l /root/big-files.txt
   cat /root/big-files.txt
   ```

   `wc` prints `3 /root/big-files.txt`, and each line starts with `/srv/data/`. Full paths appear because the starting path is absolute.

## Task 2: setuid programs

The task: "Find every file with the setuid bit under `/usr/bin` and save the list to `/root/suid.txt`."

1. Search with `-perm -4000`, which means "at least the setuid bit":

   ```bash
   find /usr/bin -type f -perm -4000 > /root/suid.txt
   cat /root/suid.txt
   ```

   You see programs such as `/usr/bin/passwd`, `/usr/bin/sudo` and `/usr/bin/su`. The exact list depends on the installed packages.
2. Prove one of them really has the bit:

   ```bash
   ls -l /usr/bin/passwd
   ```

   The permissions start with `-rwsr-xr-x`: the `s` in the owner part is the setuid bit.
3. See the trap for yourself. Without the minus, `find` wants the exact mode 4000:

   ```bash
   find /usr/bin -type f -perm 4000 | wc -l
   ```

   It prints `0`.

## Task 3: archive and restore

The task: "Archive `/srv/data` into `/root/data.tar.gz`, keeping permissions. Then extract it into `/tmp/restore`."

1. Create the archive. `-c` creates, `-z` compresses with gzip, `-f` names the file, and `-C /srv` stores paths starting at `data/` instead of the full path:

   ```bash
   tar -czf /root/data.tar.gz -C /srv data
   ```

   tar always records each file's owner and mode in the archive.
2. List it without extracting. `-t` lists and `-v` shows details:

   ```bash
   tar -tzvf /root/data.tar.gz
   ```

   You see `data/` and every folder and file, with `ubuntu/ubuntu` or `root/root` and the modes you set while building the practice tree.
3. Extract into a new folder. `-x` extracts and `-p` keeps the recorded permissions (root does this by default, but saying it makes the intent clear):

   ```bash
   mkdir -p /tmp/restore
   tar -xzpf /root/data.tar.gz -C /tmp/restore
   ls -l /tmp/restore/data/logs /tmp/restore/data/media
   ```

   `app.log` still shows `-rw-r-----` and owner `ubuntu`, and `video2.bin` is still owned by `root`. Owners are restored because you extracted as root.

**Check your work**

```bash
cat /root/big-files.txt
cat /root/suid.txt
tar -tzf /root/data.tar.gz
```

- `/root/big-files.txt` holds exactly the three paths from task 1.
- `/root/suid.txt` holds setuid programs from `/usr/bin`, including `/usr/bin/passwd`.
- `tar -tzf` lists `data/` and all six files of `/srv/data`, including `data/docs/team plan.txt`.

**Clean up**

Delete the test restore, and keep everything else. Nothing runs in the background.

```bash
rm -r /tmp/restore
exit
```

Keep `/srv/data`, `/root/big-files.txt`, `/root/suid.txt` and `/root/data.tar.gz`. `exit` leaves the root shell.
