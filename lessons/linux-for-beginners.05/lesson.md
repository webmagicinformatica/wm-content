# Links, archives and compression: ln, tar and gzip

Before you change your web server, you want a copy of its site folder that you can put back in one command. You would also like the folder name `current` to always point at the live version of the site, so scripts never need to know which version that is. Both jobs use everyday Linux tools: `ln` for links, and `tar` with gzip for archives.

## Inodes in one sentence

Every file's data and details (owner, permissions, size, where the data sits on disk) are stored in a record called an **inode**, and a file name is just an entry in a folder that points to an inode number. `ls -i` shows that number. This one idea explains both kinds of link.

## Hard links and symbolic links

A **hard link** is a second name for the same inode. Think of a second door into the same room: both doors lead to exactly the same data, and neither is the "real" one. The room stays until the last door is removed.

A **symbolic link** (symlink, or soft link) is a small file that holds a path to another file or folder. Think of a shortcut sign pointing to a room. If someone removes the room, the sign still hangs there, pointing at nothing.

| | Hard link | Symbolic link |
|---|---|---|
| Command | `ln target newname` | `ln -s target newname` |
| What it is | Another name for the same inode | A small file holding a path |
| `ls -l` shows | A normal file; the link count goes up | `l` in the first column and `newname -> target` |
| Works for folders | No | Yes |
| Across disks | No, only on the same filesystem | Yes |
| If the original name is deleted | The data is still there under the other name | The link is **broken** and points at nothing |

Notice the order in `ln`: the **target comes first**, then the new link name, the same order as `cp`. A broken symlink still appears in `ls -l`, often in red, and using it gives `No such file or directory`. `ls -l` shows exactly where it points, so you can fix or remove it.

Symlinks are everywhere on a Linux server: web server configs that are switched on by linking them into a folder, and "current version" folders that a deploy changes by moving one link.

## tar: one file from many

`tar` (tape archive) packs a folder into a single file. Add compression and you get the familiar `.tar.gz`. You will use three actions, each with `z` for gzip and `f` for the archive file name:

| Command | What it does |
|---|---|
| `tar -czf backup.tar.gz site` | **c**reate an archive of the `site` folder |
| `tar -tzf backup.tar.gz` | lis**t** what is inside, without extracting |
| `tar -xzf backup.tar.gz` | e**x**tract into the current folder |
| `tar -xzf backup.tar.gz -C /tmp/restore` | extract into another folder (it must already exist) |
| `tar -xzf backup.tar.gz site/index.html` | extract only one file, using its path as `-t` lists it |

Add `v` (verbose) to see each file as it is processed: `tar -tvzf` lists files with sizes and dates. The `f` must be followed directly by the archive name, which is why it usually comes last in the group of letters.

Paths inside the archive are stored as you gave them. Run `tar -czf backup.tar.gz site` from the folder that contains `site`, and the archive holds `site/...`, which extracts back into a `site` folder.

## gzip, bzip2 and xz

tar itself does not compress; it calls a compressor. They trade speed against size:

| Compressor | tar option | Extension | Trade-off |
|---|---|---|---|
| gzip | `-z` | `.tar.gz` or `.tgz` | Fast, good enough, the most common |
| bzip2 | `-j` | `.tar.bz2` | Slower, usually smaller |
| xz | `-J` | `.tar.xz` | Slowest, usually the smallest |

GNU tar, the one on Linux, can detect the compression when it reads an archive, so `tar -xf file.tar.xz` works too. You can also compress a single file on its own: `gzip big.log` replaces it with `big.log.gz`, and `gunzip big.log.gz` turns it back.

## zip for Windows users

When you send files to someone on Windows, `zip` is the friendliest choice, because Windows opens zip files without extra tools.

```bash
zip -r site.zip site          # -r includes the folder's contents
unzip -l site.zip             # list the contents
unzip site.zip -d /tmp/check  # extract into a folder
```

`zip` and `unzip` are separate packages and are not installed everywhere. On Ubuntu, add them with `sudo apt install zip unzip`.

## Check before you extract

Extracting writes files, and it overwrites files with the same names without asking. Before you extract an archive, especially one from someone else, list it with `tar -tzf`. Check two things: where the files will land (do they all sit inside one top folder?) and whether the names are what you expect. Then extract into an empty folder with `-C`, look, and only then move things into place.

## Worked example

Back up the site, pretend to lose a page, and restore only that page:

```text
$ tar -czf site-backup.tar.gz site
$ tar -tzf site-backup.tar.gz
site/
site/about.html
site/index.html
$ rm site/about.html
$ tar -xzf site-backup.tar.gz site/about.html
$ ls site
about.html  index.html
```

The list showed the paths stored in the archive, so the restore used the same path, `site/about.html`. Only that one file was extracted.

## Try it

1. Make a small folder and two links:

   ```bash
   mkdir -p linkdemo/v1 && cd linkdemo
   echo "hello" > v1/page.txt
   ln -s v1 current
   ln v1/page.txt page-copy.txt
   ls -li v1/page.txt page-copy.txt current
   ```

   `page.txt` and `page-copy.txt` show the same inode number and a link count of 2. `current` shows `current -> v1`.
2. Archive the folder and list it: `tar -czf ../linkdemo.tar.gz . && tar -tzf ../linkdemo.tar.gz`
3. Remove `v1/page.txt` and run `cat page-copy.txt`. The text is still there.
4. Clean up: `cd .. && rm -r linkdemo linkdemo.tar.gz`

## Common mistakes

- Swapping the arguments to `ln`. The target comes first, the new name last.
- Making a relative symlink from the wrong folder. A relative target is read from the link's own folder, not from where you ran `ln`.
- Writing `tar -czf site backup.tar.gz`. tar tries to write the archive to `site` and fails with `Cannot open: Is a directory`. The archive name always follows `f`.
- Extracting an unknown archive straight into a busy folder. List it first and extract into an empty folder with `-C`.
- Expecting `-C` to create the target folder. Make it with `mkdir -p` first.

## Key terms

- **Inode**: the record that holds a file's data location and details; names point to it.
- **Hard link**: another name for the same inode.
- **Symbolic link**: a small file holding a path to another file or folder.
- **Broken link**: a symlink whose target no longer exists.
- **Archive**: many files packed into one, such as a `.tar` file.
- **Compression**: making data smaller, such as with gzip, bzip2 or xz.
