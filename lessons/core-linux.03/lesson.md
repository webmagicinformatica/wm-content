# Working with files: create, copy, move, find and view

A colleague asks you to set up a folder for a small project: a few config files, a place for logs, a copy of last week's settings, and the old test files removed. On a server there is no file manager to drag things around. A short set of commands does all of it, and they are the commands you will type most often on any Linux system.

## Creating files and folders

- `touch notes.txt` creates an empty file. If the file already exists, `touch` only updates its time stamp and leaves the content alone.
- `echo "port=8080" > app.conf` creates a file with one line in it. The `>` replaces whatever was in the file before.
- `mkdir logs` creates one folder.
- `mkdir -p app/config/old` creates a whole chain of folders in one go. The `-p` (parents) option also means "no error if it already exists", which makes it safe to run twice.

## Copying, moving and renaming

`cp` copies and `mv` moves. Both take the source first and the destination last.

| Command | What it does |
|---|---|
| `cp app.conf app.conf.bak` | Copies a file to a new name |
| `cp app.conf backup/` | Copies a file into a folder, keeping its name |
| `cp -r config config-old` | Copies a folder and everything in it (`-r` means recursive) |
| `mv draft.txt final.txt` | Renames a file |
| `mv final.txt docs/` | Moves a file into another folder |

Linux has no separate rename command: renaming is moving a file to a new name in the same folder. Without `-r`, `cp` refuses to copy a folder and prints `cp: -r not specified; omitting directory`.

Both commands overwrite an existing file at the destination without asking. Add `-i` (interactive) to be asked first: `cp -i` and `mv -i` print a question and wait for `y` or `n`.

## Deleting, carefully

- `rm old.txt` deletes a file.
- `rmdir empty-folder` deletes a folder only if it is empty, which makes it a safe choice.
- `rm -r old-folder` deletes a folder and everything inside it.

There is no recycle bin on the command line. A file removed with `rm` is gone, and you cannot undo it. The command does not ask for confirmation either, unless you add `-i`. Be especially careful with `rm -r` combined with wildcards or `sudo`: one extra space, as in `rm -r / tmp/old` instead of `rm -r /tmp/old`, changes the meaning completely. Before a big delete, run `ls` with the same path or pattern and read what it matches.

## Viewing files

| Command | Use it for |
|---|---|
| `cat file` | Printing a short file in full |
| `less file` | Reading a long file one screen at a time: arrows to scroll, `/word` to search, `q` to quit |
| `head file` | The first 10 lines; `head -n 3 file` for the first 3 |
| `tail file` | The last 10 lines; `tail -n 20 file` for the last 20 |
| `tail -f file` | Following a file as it grows, such as a log; press Ctrl+C to stop |

`tail -f` is the one you will use when something is going wrong on a server: it keeps the file open and prints each new line as it is written.

## Wildcards

The shell expands **wildcards** into matching names before the command runs:

- `*` matches any number of characters: `*.conf` matches every name ending in `.conf`.
- `?` matches exactly one character: `log?.txt` matches `log1.txt` but not `log10.txt`.
- `[abc]` matches one character from the list: `report[12].txt` matches `report1.txt` and `report2.txt`.

Because the shell does the expansion, `echo *.conf` is a safe way to preview what a pattern matches.

## Finding files

`find` searches a folder and everything below it. You give it a starting folder, then tests:

```bash
find . -name "*.conf"          # by name (quote the pattern)
find /var/log -type f          # only files (-type d for folders)
find . -size +10M              # bigger than 10 MB
find . -mmin -10               # changed in the last 10 minutes
find . -mtime -7               # changed in the last 7 days
```

Tests can be combined, and all of them must match: `find . -type f -name "*.log" -mtime -1` finds log files changed in the last day. Quote the name pattern so that `find`, not the shell, sees the `*`.

When you meet a file with no extension, `file` tells you what it really is, for example `ASCII text`, `gzip compressed data` or `directory`.

## Worked example

Build a small project tree, make a backup copy, rename a file and then find the config files:

```text
$ mkdir -p demo/config demo/logs
$ echo "port=8080" > demo/config/app.conf
$ cp demo/config/app.conf demo/config/app.conf.bak
$ touch demo/logs/today.log
$ mv demo/logs/today.log demo/logs/app.log
$ find demo -name "*.conf"
demo/config/app.conf
$ find demo -type f
demo/config/app.conf.bak
demo/config/app.conf
demo/logs/app.log
$ file demo/config/app.conf
demo/config/app.conf: ASCII text
```

The first `find` matched only `app.conf`, because `app.conf.bak` does not end in `.conf`. The order of `find` results can differ on your system; pipe it through `sort` when you want a stable list.

## Try it

1. Create the tree from the worked example:

   ```bash
   mkdir -p demo/config demo/logs
   echo "port=8080" > demo/config/app.conf
   touch demo/logs/app.log
   ```

2. Copy the whole `config` folder with `cp -r demo/config demo/config-old`, and check it with `ls demo`.
3. Add a few lines to a log and watch them: run `tail -f demo/logs/app.log` in one terminal, and in a second terminal run `echo "started" >> demo/logs/app.log`. Press Ctrl+C to stop `tail`.
4. Find every file under `demo` changed in the last 10 minutes with `find demo -type f -mmin -10`.
5. Clean up: `rm -r demo`.

## Common mistakes

- Forgetting `-r` when copying a folder with `cp`.
- Expecting a recycle bin. `rm` is permanent, so check the path first.
- Overwriting a file with `cp` or `mv` without noticing. Use `-i` when it matters.
- Leaving a `find -name` pattern unquoted, so the shell expands it first and `find` gets the wrong names.
- Opening a huge log with `cat`. Use `less` or `tail` instead.

## Key terms

- **Recursive**: applied to a folder and everything inside it (`-r`).
- **Wildcard**: a pattern character (`*`, `?`, `[ ]`) that the shell expands into matching names.
- **Follow mode**: `tail -f`, which keeps printing new lines as a file grows.
- **Test**: a condition in a `find` command, such as `-name`, `-type`, `-size` or `-mtime`.
