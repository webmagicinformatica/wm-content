# Lab: Build a project folder tree and find files in it

**Goal**

You will build a small project folder, `~/shop`, for a web shop: folders for config, logs, the site and backups, with a few files in each. You will copy and rename files, read them in four different ways, and use `find` to locate files by name and by age. Later labs keep using `~/shop`.

**Where and cost**

- **Environment:** the GitHub Codespace you made from the **Blank** template in the first labs, in your browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. A running Codespace uses that allowance, so stop it when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Complete the labs on opening a terminal in a Codespace and on history, tab completion and man pages. This lab continues in the same Codespace.
- You type every command at the `$` prompt and press Enter. Commands that succeed often print nothing, which is normal on Linux.

## Open your Codespace

1. In your browser, go to `https://github.com/codespaces` and click the name of the Codespace you used in the earlier labs. Wait for it to start.
2. If no terminal is open, open one from the menu (the three-line icon at the top left): **Terminal > New Terminal**.
3. Go to your home folder and check where you are:

   ```bash
   cd ~
   pwd
   ```

   `pwd` prints `/home/codespace`.

## Build the folder tree

1. Create the project folder and its four sub-folders in one command:

   ```bash
   mkdir -p ~/shop/config ~/shop/logs ~/shop/site ~/shop/backup
   ```

   It prints nothing. `-p` created `~/shop` as well, because it was missing.
2. Check the result with `ls ~/shop`. You see four names: `backup`, `config`, `logs` and `site`.

## Create, copy and rename files

1. Write a two-line config file. The first command creates the file; `>>` in the second adds a line to the end instead of replacing the file:

   ```bash
   echo "name=shop" > ~/shop/config/app.conf
   echo "port=8080" >> ~/shop/config/app.conf
   ```

2. Create a home page, an empty draft page and a log file with 30 lines:

   ```bash
   echo "<h1>Welcome to the shop</h1>" > ~/shop/site/index.html
   touch ~/shop/site/draft.html
   seq -f "request %g OK" 30 > ~/shop/logs/access.log
   ```

   `seq` counts from 1 to 30 and writes one line per number, such as `request 7 OK`.
3. Create a log file that looks two days old. `touch -d` sets the file's time instead of using the current time:

   ```bash
   touch -d "2 days ago" ~/shop/logs/old.log
   ```

4. Back up the config file, and rename the draft to a real page name:

   ```bash
   cp ~/shop/config/app.conf ~/shop/backup/app.conf.bak
   mv ~/shop/site/draft.html ~/shop/site/about.html
   ```

5. Check both folders with `ls ~/shop/site ~/shop/backup`. `site` holds `about.html` and `index.html`, and `draft.html` is gone. `backup` holds `app.conf.bak`.

## View the files

1. Print the whole config file with `cat ~/shop/config/app.conf`. You see two lines, `name=shop` and `port=8080`.
2. Look at the start and the end of the log:

   ```bash
   head -n 3 ~/shop/logs/access.log
   tail -n 3 ~/shop/logs/access.log
   ```

   `head` shows `request 1 OK` to `request 3 OK`, and `tail` shows `request 28 OK` to `request 30 OK`.
3. Open the log in the pager with `less ~/shop/logs/access.log`. Press Space to go down a screen and `b` to go back. Type `/request 20` and press Enter to jump to that line. Press `q` to quit.

## Find files

1. Find every config file. Quote the pattern so that `find` receives the `*`:

   ```bash
   find ~/shop -name "*.conf"
   ```

   You see one line, ending in `shop/config/app.conf`. The backup is not listed, because its name ends in `.bak`, not `.conf`.
2. Find the files changed in the last 10 minutes:

   ```bash
   find ~/shop -type f -mmin -10
   ```

   You see five files: everything except `old.log`, which `touch -d` made two days old. The order may differ from what you expect; that is normal for `find`. If more than 10 minutes have passed since you created the files, change `-10` to `-30`.
3. See what kind of file the log is with `file ~/shop/logs/access.log`. It reports `ASCII text`.

**Check your work**

You are done when:

1. This command lists exactly six files, in this order:

   ```bash
   find ~/shop -type f | sort
   ```

   ```text
   /home/codespace/shop/backup/app.conf.bak
   /home/codespace/shop/config/app.conf
   /home/codespace/shop/logs/access.log
   /home/codespace/shop/logs/old.log
   /home/codespace/shop/site/about.html
   /home/codespace/shop/site/index.html
   ```

   The `|` (pipe) passes the list to `sort`, which puts it in a fixed order; you will learn pipes properly soon.
2. `ls -l ~/shop/config` shows one line for `app.conf`, about 20 bytes in size.

If a file is missing, run the step that creates it again. If you see `draft.html`, run the `mv` command from the copy and rename steps.

**Clean up**

Nothing to clean up: the next lab uses `~/shop`. Do not delete the folder or the Codespace.

Stop the Codespace so it stops using your free monthly usage: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Or go to `https://github.com/codespaces`, click the **...** menu next to your Codespace and choose **Stop codespace**.
