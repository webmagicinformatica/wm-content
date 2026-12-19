# Lab: Work faster with history, tab completion and man pages

**Goal**

You will compare `ls` options and combine them, let Tab completion type a long path for you, rerun an earlier command with Ctrl+R, find an option in a man page and confirm it with `--help`, and search for a command by keyword. You will add your answers to `~/notes.txt`.

**Where and cost**

- **Environment:** the GitHub Codespace you created in **Lab: Open a Linux terminal in a Codespace**. All the work is in its terminal.
- **Time:** about 12 minutes.
- **Cost:** free within the Codespaces free monthly usage. Stop the Codespace at the end so it stops using your allowance.

**Before you start**

- Finish **Lab: Open a Linux terminal in a Codespace** first. You need its Codespace and the file `~/notes.txt`.
- Inside a man page, press `q` at any time to get back to the prompt.

## Open your Codespace

1. Go to `https://github.com/codespaces` and click your Codespace's name to open it.
2. If no terminal is open, choose **Terminal > New Terminal** from the menu (the three-line icon at the top left).
3. Run `cd ~` to work in your home folder.

## Compare ls options

1. Run each command and compare the output:

   ```bash
   ls
   ls -l
   ls -a
   ls -h
   ls -lah
   ```

   - `ls` prints only names. You see `notes.txt`, and perhaps a few other names.
   - `ls -l` prints one line per file: permissions, owner, size in bytes, date and name.
   - `ls -a` adds hidden files, whose names start with a dot, such as `.bashrc`. A Codespace has quite a few of them.
   - `ls -h` on its own looks the same as `ls`, because `-h` only changes how sizes are shown, and plain `ls` shows no sizes.
   - `ls -lah` combines all three: a long listing, including hidden files, with sizes such as `4.0K`.

## Let Tab and Ctrl+R do the typing

1. Type the following, but do not press Enter yet: `head /usr/share/comm`. Now press **Tab**. The shell completes the path to `/usr/share/common-licenses/`.
2. Type `G` and press **Tab** twice. The shell lists the names that start with G, such as `GPL-2` and `GPL-3`.
3. Type `PL-3` so the line reads `head /usr/share/common-licenses/GPL-3`, and press Enter. You see the first 10 lines of a licence.
4. Run `cat /etc/os-release` so that it is in your history.
5. Run `clear`. Then press **Ctrl+R** and type `os-rel`. The prompt changes to `(reverse-i-search)` and shows `cat /etc/os-release`. Press Enter to run it again.

   If Ctrl+R does nothing, click inside the terminal first so it has the keyboard focus. You can also press the Up arrow until the command appears.

## Find an option in the manual

1. Open the manual page for `ls`:

   ```bash
   man ls
   ```

   You see the NAME, SYNOPSIS and DESCRIPTION headings. If you see `No manual entry for ls` or a message that the system has been "minimized", skip to step 4 and use `--help` instead.
2. Type `/sort by` and press Enter. The first match is highlighted. Press `n` to move to the next match until you find the line `-t     sort by time, newest first; see --time`.
3. Press `q` to quit.
4. Confirm the option with the short help:

   ```bash
   ls --help | grep "sort by"
   ```

   You see a few lines, including `-t    sort by time, newest first; see --time`.
5. Try it:

   ```bash
   ls -lt
   ```

   The newest file is at the top. Run `ls -alt` too, and notice which hidden files changed most recently.
6. Save the answer:

   ```bash
   echo "Sort by time, newest first: ls -t" >> ~/notes.txt
   ```

## Search by keyword and check built-ins

1. Search the manual for commands that list directory contents:

   ```bash
   man -k "directory contents"
   ```

   You see lines such as `ls (1) - list directory contents`, and the same for `dir` and `vdir`. The `(1)` means section 1, user commands. If it prints `nothing appropriate`, build the search index with `sudo mandb`, which takes a few seconds, and run the search again.
2. Ask the shell what kind of commands `cd` and `ls` are:

   ```bash
   type cd
   type ls
   help cd
   ```

   `type cd` prints `cd is a shell builtin`. `type ls` prints ``ls is aliased to `ls --color=auto'`` or `ls is /usr/bin/ls`. `help cd` prints the usage of `cd`, starting with `cd: cd [-L|[-P [-e]] [-@]] [dir]`.
3. Save the answers:

   ```bash
   echo "cd is a shell builtin: use help cd" >> ~/notes.txt
   echo "Find a command by keyword: man -k" >> ~/notes.txt
   ```

**Check your work**

Run:

```bash
history | tail -n 20
cat ~/notes.txt
```

You are done when:

- the history list includes `ls -lt` and your `man -k "directory contents"` search, each with a number in front;
- `~/notes.txt` shows the four lines from the first lab plus your three new lines.

**Clean up**

Stop the Codespace, but keep it: the next labs continue in it. Open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Or go to `https://github.com/codespaces`, click the **...** menu next to your Codespace and choose **Stop codespace**.
