# Lab: Edit a config file with nano and vim

**Goal**

You will edit the shop's config file, `~/shop/config/app.conf`, with both terminal editors: add two settings in nano, change a value in vim, and practise leaving vim without saving when you make a mistake. Finally, you will make nano your default editor.

**Where and cost**

- **Environment:** your GitHub Codespace from the earlier labs, in the browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Complete **Lab: Build a project folder tree and find files in it**. You need `~/shop/config/app.conf`, which holds two lines: `name=shop` and `port=8080`.
- In this lab, `^` on nano's shortcut bar means the Ctrl key, and "press Esc" means the Escape key at the top left of your keyboard.
- Click inside the terminal before you type, so that the keys go to the editor and not to the browser.

## Open your Codespace and check the editors

1. Go to `https://github.com/codespaces`, open the same Codespace as before, and open a terminal if none is open (**Terminal > New Terminal**).
2. Check that both editors are installed:

   ```bash
   nano --version
   vim --version
   ```

   Each command prints a first line with the name and version, such as `GNU nano, version 7.2` or `VIM - Vi IMproved 9.1`, and more lines after it. If either prints `command not found`, install the missing one:

   ```bash
   sudo apt-get update
   sudo apt-get install -y nano vim
   ```

3. Look at the file before you change it: `cat ~/shop/config/app.conf`. You see `name=shop` and `port=8080`.

## Add two settings with nano

1. Open the file:

   ```bash
   nano ~/shop/config/app.conf
   ```

   The file fills the screen, with the shortcut bar on the bottom two lines. You can see `^O Write Out`, `^W Where Is` and `^X Exit` there.
2. Press the Down arrow twice to move the cursor to the empty line below `port=8080`.
3. Type `env=dev`, press Enter, and type `debug=false`.
4. Save: press **Ctrl+O**. The bottom line shows `File Name to Write:` followed by the file's path. Press **Enter** to keep that name. nano reports `[ Wrote 4 lines ]`.
5. Exit with **Ctrl+X**. You are back at the prompt.
6. Run `cat ~/shop/config/app.conf`. You see four lines, ending with `env=dev` and `debug=false`.

## Change a value with vim

You will rename the shop from `shop` to `myshop`.

1. Open the same file in vim:

   ```bash
   vim ~/shop/config/app.conf
   ```

   vim starts in **normal mode**. The bottom line shows the file name and its size, not `-- INSERT --`.
2. Search for the word: type `/shop` and press Enter. The cursor jumps to the `s` of `shop` on the first line.
3. Press `i`. The bottom line now shows `-- INSERT --`, so what you type goes into the file.
4. Type `my`. The first line now reads `name=myshop`.
5. Press **Esc**. `-- INSERT --` disappears: you are back in normal mode.
6. Type `:wq` and press Enter. While you type, `:wq` appears on the bottom line; then vim saves the file and closes.
7. Run `cat ~/shop/config/app.conf`. The first line is now `name=myshop`.

If letters you typed ended up in the file by accident, or something else went wrong, press Esc and type `u` a few times to undo, then save again with `:wq`.

## Make a mistake on purpose and quit without saving

1. Open the file again with `vim ~/shop/config/app.conf`.
2. In normal mode, type `dd` twice. Two lines disappear from the screen.
3. Try to quit normally: type `:q` and press Enter. vim refuses and shows `E37: No write since last change (add ! to override)`.
4. Quit and throw the changes away: type `:q!` and press Enter.
5. Run `cat ~/shop/config/app.conf`. All four lines are still there, because the deletions were never saved.

## Set nano as your default editor

Programs such as `sudoedit` open the editor named in the `EDITOR` variable. Set it in `~/.bashrc`, the file your shell reads each time it starts.

1. Add the setting to the end of the file. Use single quotes and two `>` signs, so the line is added and nothing is replaced:

   ```bash
   echo 'export EDITOR=nano' >> ~/.bashrc
   ```

2. Load the file into your current shell, and check the variable:

   ```bash
   source ~/.bashrc
   echo "$EDITOR"
   ```

   The last command prints `nano`. New terminals get the setting automatically.

**Check your work**

You are done when:

- `cat ~/shop/config/app.conf` shows exactly these four lines:

  ```text
  name=myshop
  port=8080
  env=dev
  debug=false
  ```

- `grep EDITOR ~/.bashrc` shows the line `export EDITOR=nano`. If it shows the line twice because you ran the step twice, that does no harm.

If the config file has an extra or missing line, open it with nano, fix it, save with Ctrl+O and Enter, and exit with Ctrl+X.

**Clean up**

Nothing to clean up: keep `~/shop` for the next lab. If `ls -a ~/shop/config` shows a hidden swap file, `.app.conf.swp` (left behind when a terminal closes while vim is open), delete it with `rm ~/shop/config/.app.conf.swp`.

Stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Or use the **...** menu next to your Codespace on `https://github.com/codespaces` and choose **Stop codespace**.
