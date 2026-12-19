# Files and directories: navigate the filesystem

You log in to a Linux server for the first time and someone says, "The config is in `/etc/nginx`, and the logs are under `/var/log`." There is no C: drive and no desktop with folders to click. To find anything, you need a picture of how Linux arranges files, and three commands to move around: `pwd`, `cd` and `ls`.

## One tree, starting at `/`

Linux keeps every file in one tree. The top of the tree is the **root directory**, written as a single slash: `/`. Every other folder sits somewhere below it. ("Folder" and "directory" mean the same thing.)

There are no drive letters. A second disk, a USB stick or a network share is joined into the tree at a folder of your choice. This is called **mounting**, and the folder is the **mount point**. A data disk might appear at `/mnt/data`, and from then on its files are simply part of the tree.

Think of the filesystem as one big building. `/` is the entrance on the ground floor, and every folder is a room off a corridor. A path is the list of rooms you walk through to reach a file.

## Where you are and how to move

- `pwd` (print working directory) shows the folder you are in now, your **working directory**.
- `cd <folder>` (change directory) moves you to another folder.
- `ls` lists what is in a folder: the working directory, or the one you name.

A path can be written in two ways:

| Kind | Starts with | Example | Means |
|---|---|---|---|
| Absolute | `/` | `/var/log` | The same place, wherever you are now |
| Relative | anything else | `log` or `../log` | A place counted from your working directory |

A few short names save a lot of typing:

| Name | Means |
|---|---|
| `.` | This folder |
| `..` | The folder one level up (the parent) |
| `~` | Your home folder, such as `/home/asha` |
| `cd` on its own | Go to your home folder |
| `cd -` | Go back to the folder you were in before |

If you are in `/var` and type `cd log`, you land in `/var/log`. Type `cd /log` instead and you get an error, because the leading slash makes it an absolute path, and there is no `/log` folder.

## The main folders

You will visit the same handful of folders again and again:

| Folder | What lives there |
|---|---|
| `/etc` | System-wide configuration files, mostly plain text |
| `/var` | Data that changes while the system runs: logs in `/var/log`, caches, queues, website files |
| `/home` | One folder per user for their own files |
| `/root` | The home folder of the root (administrator) user |
| `/tmp` | Scratch space for temporary files; it is often emptied at reboot |
| `/usr` | Installed programs and their libraries; commands live in `/usr/bin` |
| `/opt` | Optional software installed as one self-contained folder |
| `/dev` | Devices, such as disks and terminals |
| `/proc` | Live information about running processes and the kernel |

A good rule: settings are in `/etc`, things that grow and change are in `/var`, and your own work is in your home folder.

## Hidden files and the long listing

A file or folder whose name starts with a dot is **hidden**. Plain `ls` does not show it. Your shell settings, for example, live in `~/.bashrc`. Use `ls -a` (all) to see hidden entries, including `.` and `..` themselves.

`ls -l` gives the **long listing**, one line per entry:

```text
-rw-r--r-- 1 asha asha  220 Mar  4 09:12 notes.txt
drwxr-xr-x 2 asha asha 4096 Mar  4 09:15 projects
```

Reading the columns from left to right:

1. **Type and permissions**: the first character is `-` for a file, `d` for a directory and `l` for a link. The next nine characters are the permissions.
2. **Link count**: how many names point to this entry.
3. **Owner** and 4. **group**.
5. **Size** in bytes. Add `-h` (`ls -lh`) for sizes like `4.0K` or `1.2M`.
6. **Date and time** of the last change.
7. **Name**.

You can combine options: `ls -la` shows everything, hidden entries included, in the long format.

## Everything is a file

Linux shows many things that are not documents as files. A disk appears as a device file such as `/dev/sda`. Your terminal is a file. `/proc` is filled in by the kernel as you read it: `/proc/cpuinfo` describes the processor, and each running process has a folder named after its number. This design means the same tools, like `ls` and `cat`, work on all of them.

## Worked example

Here is a short session. Each command is followed by its output.

```text
$ cd
$ pwd
/home/asha
$ cd /var/log
$ pwd
/var/log
$ cd ..
$ pwd
/var
$ cd -
/var/log
$ cd ~
$ ls -a
.  ..  .bashrc  .profile  notes.txt  projects
```

`cd ..` climbed one level from `/var/log` to `/var`. `cd -` jumped back and printed the folder it returned to. `cd ~` went home, and `ls -a` showed the hidden files next to the normal ones. Your own list will be different.

## Try it

1. Open a terminal and run `pwd`. Note your home folder.
2. Move to the configuration folder and list it:

   ```bash
   cd /etc
   ls
   ```

3. Look at one live file the kernel creates:

   ```bash
   head -5 /proc/cpuinfo
   ```

4. Go back with `cd -`, then run `ls -la` and find a hidden file and a directory in the list.
5. Practise relative paths: `cd /usr/bin`, then `cd ../lib`, then `pwd`. You should be in `/usr/lib`.
6. Return home with `cd`. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Typing `cd /folder` when you meant a folder inside the current one. The leading slash starts from the root.
- Forgetting that names are case-sensitive: `Notes.txt` and `notes.txt` are two different files.
- Looking for a file with plain `ls` when its name starts with a dot. Use `ls -a`.
- Saving important files in `/tmp`. It can be emptied at any reboot.
- Expecting a new disk to appear as a drive letter. Find its mount point instead, for example with `df -h`.

## Key terms

- **Root directory (`/`)**: the top of the single filesystem tree.
- **Mount point**: the folder where another disk or share joins the tree.
- **Working directory**: the folder you are in now, shown by `pwd`.
- **Absolute path**: a path that starts at `/`.
- **Relative path**: a path counted from the working directory.
- **Home folder (`~`)**: your own folder, usually `/home/<your name>`.
- **Hidden file**: a file whose name starts with a dot.
