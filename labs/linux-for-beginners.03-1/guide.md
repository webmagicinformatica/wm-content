# Lab: Capture output and errors with redirection

**Goal**

You will save a command's output to a file, append to it, catch error messages in their own file, send both streams to one place, throw errors away, and count lines with a pipe while saving a copy with `tee`. Everything goes into `~/shop/logs`.

**Where and cost**

- **Environment:** your GitHub Codespace from the earlier labs (Blank template), in the browser. All the work is in the terminal.
- **Time:** about 10 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. A running Codespace uses that allowance, so stop it when you finish. For the current free usage and how billing works, check the GitHub Codespaces billing documentation.

**Before you start**

- Complete **Lab: Link, archive and restore a folder** first. You need the `~/shop` folder with its `config`, `logs`, `site` and `backup` folders.
- Continue in your Codespace from the previous lab. To open it again, go to `https://github.com/codespaces` and click its name. If no terminal is open, use **Terminal > New Terminal**.

## Save output to a file and append to it

1. Go to the logs folder and check it:

   ```bash
   cd ~/shop/logs
   pwd
   ```

   `pwd` prints `/home/codespace/shop/logs`.
2. Save a long listing of `/etc` to a file:

   ```bash
   ls -l /etc > etc-list.txt
   ```

   Nothing appears on screen: the output went into the file instead.
3. Look at the start of the file with `head -3 etc-list.txt`. The first line is `total` and a number, followed by the first entries of `/etc`.
4. Add the date to the end of the file, then look at the last two lines:

   ```bash
   date >> etc-list.txt
   tail -2 etc-list.txt
   ```

   You see the last entry of `/etc` and then today's date and time. Because you used `>>`, the listing is still there. A single `>` would have emptied the file first.
5. Let a command read the file as its input with `<`:

   ```bash
   wc -l < etc-list.txt
   ```

   `wc` prints only a number, the line count, with no file name, because it read the text from stdin.

## Catch errors in their own file

1. Run a command that fails:

   ```bash
   ls /nosuch-folder
   ```

   You see `ls: cannot access '/nosuch-folder': No such file or directory`. That message went to stderr, stream 2.
2. Run it again with stderr redirected:

   ```bash
   ls /nosuch-folder 2> errors.txt
   cat errors.txt
   ```

   The first command prints nothing. `cat` shows the same error message, now saved in `errors.txt`.

## Both streams, or neither

1. List one file that exists and one that doesn't, with both streams going to one file:

   ```bash
   ls /etc/hostname /nosuch-folder > both.txt 2>&1
   cat both.txt
   ```

   The first command prints nothing. `both.txt` holds two lines: the error for `/nosuch-folder` and `/etc/hostname`.
2. Now swap the order of the redirections:

   ```bash
   ls /etc/hostname /nosuch-folder 2>&1 > both.txt
   ```

   The error appears on your screen. The shell reads redirections from left to right, so `2>&1` copied stream 1 while it still pointed at the terminal. `cat both.txt` now shows only `/etc/hostname`.
3. Throw the errors away:

   ```bash
   ls /etc/hostname /nosuch-folder 2>/dev/null
   ```

   Only `/etc/hostname` appears. The error went to `/dev/null`, which discards everything.
4. Remove the practice file: `rm both.txt`.

## Count with a pipe and save with tee

1. Count the entries in `/etc`:

   ```bash
   ls /etc | wc -l
   ```

   You see one number. It depends on what is installed in your Codespace, so it won't match anyone else's exactly.
2. Count again, and save a copy with `tee` while still seeing it:

   ```bash
   ls /etc | wc -l | tee count.txt
   ```

   The same number appears on screen, and `cat count.txt` shows that number in the file too.
3. List the folder with `ls`. You should see `count.txt`, `errors.txt` and `etc-list.txt`, next to `access.log` and `old.log` from the earlier lab.

**Check your work**

You are done when, in `~/shop/logs`:

- `head -1 etc-list.txt` starts with `total`, and `tail -1 etc-list.txt` shows a date.
- `cat errors.txt` shows `ls: cannot access '/nosuch-folder': No such file or directory`.
- `cat count.txt` shows one number, the same one `ls /etc | wc -l` prints.

**Clean up**

Nothing to clean up: the next lab uses `~/shop/logs`. If you are taking a break, stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Don't delete it.
