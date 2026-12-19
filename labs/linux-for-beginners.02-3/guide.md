# Lab: Link, archive and restore a folder

**Goal**

You will give the shop's site folder a second name with a symbolic link, make a hard link to the config file and compare the two with `ls -li`. Then you will back up the whole `~/shop` folder into a `.tar.gz` archive, delete a page, and restore only that page from the archive. Finally, you will make a zip file of the site for a colleague on Windows.

**Where and cost**

- **Environment:** your GitHub Codespace from the earlier labs, in the browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Complete **Lab: Build a project folder tree and find files in it** and **Lab: Edit a config file with nano and vim**. You need `~/shop` with its `config`, `logs`, `site` and `backup` folders.
- Open the same Codespace from `https://github.com/codespaces`, and open a terminal if none is open (**Terminal > New Terminal**).

## Make a symbolic link and a hard link

1. Go into the project folder:

   ```bash
   cd ~/shop
   ```

2. Make a symbolic link called `current` that points to the `site` folder. The target comes first and the new name last:

   ```bash
   ln -s site current
   ls -l current
   ```

   The line starts with `l` and ends with `current -> site`. Because the target is a relative path, the link works wherever the `shop` folder goes, even inside an archive.
3. Use the link as if it were the folder: `ls current`. You see `about.html` and `index.html`, the contents of `site`.
4. Make a hard link to the config file, in the `backup` folder:

   ```bash
   ln config/app.conf backup/app.conf.hardlink
   ```

5. Compare the three config files with `-i`, which adds each file's inode number at the start of the line:

   ```bash
   ls -li config/app.conf backup/app.conf.hardlink backup/app.conf.bak
   ```

   Read the output carefully:
   - `config/app.conf` and `backup/app.conf.hardlink` show the **same inode number**, the same size (about 40 bytes) and a link count of `2`: they are two names for the same data.
   - `backup/app.conf.bak` has a **different inode number**, a link count of `1` and a smaller size (about 20 bytes). It is the copy you made with `cp` before you edited the file, so it still holds the old two lines.

   This is why a hard link is not a backup: change the file through one name and the other name shows the change too.

## Archive the folder

1. Go to your home folder, so that the paths in the archive start with `shop/`, and create the archive:

   ```bash
   cd ~
   tar -czf ~/shop-backup.tar.gz shop
   ```

   It prints nothing. `c` creates, `z` compresses with gzip, and `f` names the archive file.
2. List what is inside, without extracting anything:

   ```bash
   tar -tzf ~/shop-backup.tar.gz
   ```

   You see about a dozen lines, every one starting with `shop/`, including `shop/site/index.html`, `shop/config/app.conf` and `shop/current`. The order may be different from the order you created things in.
3. Check the size with `ls -lh ~/shop-backup.tar.gz`. It is well under 1K, because gzip shrinks small text files a lot.

## Delete a file and restore only that file

1. Delete the home page, then look at the folder:

   ```bash
   rm ~/shop/site/index.html
   ls ~/shop/site
   ```

   Only `about.html` is left.
2. Restore just that one file. Give its path exactly as the list showed it, and use `-C ~` so that tar extracts relative to your home folder:

   ```bash
   tar -xzf ~/shop-backup.tar.gz -C ~ shop/site/index.html
   ```

   It prints nothing, and no other file is touched.
3. Check that the page is back: `cat ~/shop/site/index.html` prints `<h1>Welcome to the shop</h1>`.

## Make a zip for Windows users

1. Check whether zip and unzip are installed:

   ```bash
   zip -v | head -n 2
   unzip -v | head -n 1
   ```

   If both print a version line, go on. If either prints `command not found`, install them:

   ```bash
   sudo apt-get update
   sudo apt-get install -y zip unzip
   ```

2. Zip the `site` folder. `-r` includes everything in it:

   ```bash
   cd ~/shop
   zip -r ~/site.zip site
   ```

   zip prints one `adding:` line for the folder and for each file.
3. List the zip file's contents:

   ```bash
   unzip -l ~/site.zip
   ```

   You see a small table with `site/`, `site/about.html` and `site/index.html`, and a total of 3 files on the last line.

**Check your work**

You are done when:

- `ls -l ~/shop/current` shows a line starting with `l` and ending in `current -> site`.
- `tar -tzf ~/shop-backup.tar.gz` lists the shop's files, all starting with `shop/`.
- `cat ~/shop/site/index.html` prints `<h1>Welcome to the shop</h1>`: the deleted file is back.

If the `cat` command says `No such file or directory`, run the restore command again, and check that you typed the path exactly as `shop/site/index.html`.

**Clean up**

Remove the zip file; you only needed it to practise:

```bash
rm ~/site.zip
```

Keep `~/shop` and `~/shop-backup.tar.gz`: later labs use the folder.

Stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Or use the **...** menu next to your Codespace on `https://github.com/codespaces` and choose **Stop codespace**. Do not delete the Codespace.
