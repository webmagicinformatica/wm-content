# Lab: Add an alias and a personal bin folder to your PATH

**Goal**

You will make your shell settings permanent: back up `~/.bashrc`, add an alias `ll` and a variable `SHOP_HOME`, create a personal `~/bin` folder with a small script called `shopinfo`, add that folder to PATH, and prove that it all works in a brand-new terminal.

**Where and cost**

- **Environment:** your GitHub Codespace (Blank template), in the browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Continue in your Codespace from the previous lab. You need `~/shop/logs/access.log` from it.
- In an earlier lab you added `export EDITOR=nano` to `~/.bashrc`. You will add more lines below it.
- A mistake in `~/.bashrc` affects every new terminal. That is why the first step is a backup.

## Back up .bashrc and add your settings

1. Make a backup and check that both files are the same size:

   ```bash
   cp ~/.bashrc ~/.bashrc.bak
   ls -l ~/.bashrc ~/.bashrc.bak
   ```

   You see two lines with the same size in bytes.
2. Add three lines to the end of `~/.bashrc`. Paste this whole block and press Enter:

   ```bash
   cat >> ~/.bashrc <<'EOF'

   # Added in the shop labs
   alias ll='ls -lah'
   export SHOP_HOME="$HOME/shop"
   export PATH="$HOME/bin:$PATH"
   EOF
   ```

   The command prints nothing. The `>>` matters here: a single `>` would replace your whole `.bashrc`. The quotes around `'EOF'` keep `$HOME` and `$PATH` as text, so they are expanded each time a shell starts.
3. Check the end of the file with `tail -4 ~/.bashrc`. You see the comment, the alias and the two `export` lines.

## Create a script in ~/bin

1. Create the folder and the script:

   ```bash
   mkdir -p ~/bin
   cat > ~/bin/shopinfo <<'EOF'
   #!/bin/bash
   echo "Shop folder: $SHOP_HOME"
   ls "$SHOP_HOME"
   echo "Log lines: $(wc -l < "$SHOP_HOME/logs/access.log")"
   EOF
   ```

2. Look at its permissions with `ls -l ~/bin/shopinfo`. The string starts with `-rw-`: there is no `x`, so it can't run yet.
3. Make it executable for you, and check again:

   ```bash
   chmod u+x ~/bin/shopinfo
   ls -l ~/bin/shopinfo
   ```

   The string now starts with `-rwx`.
4. Try running it by name: `shopinfo`. You most likely get `shopinfo: command not found`. The file is ready, but this terminal hasn't read the new PATH line yet.

## Reload and test in this terminal

1. Load the changed file into the current shell:

   ```bash
   source ~/.bashrc
   ```

   It prints nothing.
2. Check each setting:

   ```bash
   type ll
   echo "$SHOP_HOME"
   which shopinfo
   shopinfo
   ```

   - `type ll` prints ``ll is aliased to `ls -lah'``. If your `.bashrc` already had an `ll` alias, yours replaces it, because it comes later in the file.
   - `echo` prints `/home/codespace/shop`.
   - `which` prints `/home/codespace/bin/shopinfo`.
   - `shopinfo` prints `Shop folder: /home/codespace/shop`, the five names in the shop folder (`backup`, `config`, `current`, `logs`, `site`; `current` is the link you made to `site`) and `Log lines: 20`.
3. See PATH one folder per line:

   ```bash
   echo "$PATH" | tr ':' '\n' | head -3
   ```

   `/home/codespace/bin` is at or near the top. If it appears twice, that is harmless: Ubuntu's `~/.profile` also adds `~/bin` when it exists.

## Prove it works in a new terminal

Settings only count when a fresh shell picks them up.

1. Open a second terminal: **Terminal > New Terminal**, or the **+** button on the terminal panel.
2. In the new terminal, run:

   ```bash
   type ll
   which shopinfo
   shopinfo
   ```

   You get the same results as before, without running `source`. Every new interactive bash reads `~/.bashrc`.
3. Try `ll ~/shop`. You see a detailed listing with sizes like `4.0K`, which the `-h` option adds.
4. Close the extra terminal by typing `exit`.

## If something goes wrong

If a new terminal shows errors, or common commands say `command not found`, the PATH line probably lost its `:$PATH`. Fix it in that terminal:

```bash
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
cp ~/.bashrc.bak ~/.bashrc
```

Then repeat the steps from the start of this lab, carefully.

**Check your work**

In a new terminal:

- `type ll` shows the alias `ls -lah`.
- `which shopinfo` shows `/home/codespace/bin/shopinfo`.
- `shopinfo` runs and ends with `Log lines: 20`.

**Clean up**

Keep the changes: later labs use them. You can keep `~/.bashrc.bak` as a safe copy or delete it with `rm ~/.bashrc.bak`. Stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Don't delete it: the next labs continue in it.
