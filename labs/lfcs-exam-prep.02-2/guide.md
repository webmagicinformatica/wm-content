# Lab: Answer five questions using only man pages

**Goal**

You will answer five exam-style questions with no web search at all: only `man`, `apropos` and the documents under `/usr/share/doc` on `node1`. Then you will write the five answers to `/root/answers.txt`. The point is speed at finding things, so time yourself.

**Where and cost**

- **Environment:** `node1`, one of your Multipass lab servers. Start it with `multipass start node1` if it is stopped.
- **Time:** about 10 minutes.
- **Cost:** free.

**Before you start**

- Continue on `node1` from the previous lab: `multipass shell node1`.
- Close any browser tab that could give you the answers. Start a timer for 10 minutes.
- Keep a scratch note of each answer as you find it; you write the file at the end.
- Inside `man`: type `/word` and press Enter to search, `n` for the next match, `N` for the previous one, `g` for the top and `q` to quit.

## Make sure the search index works

1. Search the man page descriptions for a keyword:

   ```bash
   apropos crontab
   ```

   You see lines such as `crontab (1)` and `crontab (5)`, each with a short description.
2. If it says `crontab: nothing appropriate`, build the index and try again:

   ```bash
   sudo mandb
   apropos crontab
   ```

   `mandb` takes a few seconds to a minute. If `man` itself says the system has been minimized, run `sudo unminimize` first to restore the man pages.

## Questions 1 and 2: ls and fstab

1. **Which option makes `ls` sort by file size?** Open the page and search for "size":

   ```bash
   man ls
   ```

   Type `/size` and press Enter, then `n` until you reach the option that sorts. It is `-S`: "sort by file size, largest first". Check it on the terminal: `ls -lS /etc | head -n 5` lists the largest files first. Note **`ls -S`**.
2. **Which `/etc/fstab` field sets the order of filesystem checks at boot?** The file format is in section 5, not the `mount` command:

   ```bash
   man 5 fstab
   ```

   Search `/sixth`. The page describes the sixth field, `fs_passno`: `0` means no check, `1` is for the root filesystem, and `2` for other filesystems. Note **the sixth field, fs_passno**.

## Questions 3 and 4: sshd_config and crontab

1. **Which `sshd_config` keyword disables password logins?** If you did not know the page name, `apropos` finds it:

   ```bash
   apropos sshd
   man 5 sshd_config
   ```

   `apropos` lists `sshd_config (5)`. In the page, search `/PasswordAuth` and read the entry: it specifies whether password authentication is allowed. Note **PasswordAuthentication no**. (Don't change the server's settings in this lab.)
2. **What is the crontab syntax for "every 15 minutes"?** The time fields are part of the file format:

   ```bash
   man 5 crontab
   ```

   Search `/step` and read about step values: `*/15` in the minute field means every 15 minutes. The five time fields are minute, hour, day of month, month and day of week. Note **`*/15 * * * *`**.

## Question 5: a sample configuration in /usr/share/doc

1. List files whose names suggest examples:

   ```bash
   find /usr/share/doc -iname '*example*' | head -n 20
   ```

   You see folders and files named `examples` for some installed packages. Pick one **file** (not an empty folder) and look at it. Many files end in `.gz`, so read them with `zless`:

   ```bash
   ls /usr/share/doc/<package>/examples
   zless /usr/share/doc/<package>/examples/<file>
   ```

   Replace `<package>` and `<file>` with what you found. `zless` also reads uncompressed files.
2. If `find` prints nothing useful, try a broader search for configuration-like files:

   ```bash
   find /usr/share/doc -type f \( -name '*.conf*' -o -name '*sample*' \) | head -n 20
   ```

   Note the full path of the file you chose.

## Write the answers

1. Become root and write the first four answers. The quotes around `EOF` stop the shell from changing anything inside:

   ```bash
   sudo -i
   cat > /root/answers.txt <<'EOF'
   1. ls sorts by size with: ls -S
   2. fsck order: the sixth field of /etc/fstab (fs_passno)
   3. Disable password logins: PasswordAuthentication no
   4. Every 15 minutes: */15 * * * *
   EOF
   ```

2. Append the fifth answer, replacing the path with the file you found:

   ```bash
   echo "5. Sample config: /usr/share/doc/<package>/examples/<file>" >> /root/answers.txt
   ```

3. Read it back:

   ```bash
   cat /root/answers.txt
   ```

   It shows five numbered lines.

**Check your work**

```bash
wc -l /root/answers.txt
ls -l "$(awk '/^5\./ {print $NF}' /root/answers.txt)"
```

- `wc -l` prints `5 /root/answers.txt`, so the file holds five answers.
- The `ls` line prints the sample file you named in answer 5, which proves the path is real.
- You found each answer in a man page or under `/usr/share/doc`, without the web. If it took you longer than 10 minutes, repeat the searches tomorrow from memory of the page names only.

Type `exit` to leave the root shell.

**Clean up**

Nothing to clean up: keep `/root/answers.txt` as your own notes. You changed no settings.
