# Your first commands: options, arguments, history and tab completion

You type `ls`, press Enter, and the shell prints a list of names. Then a guide tells you to run `ls -lah /var/log`, and suddenly there are dashes, letters and a path. Every command you will ever type follows the same simple shape. Once you can read that shape, and let the shell do some of the typing for you, the terminal becomes much faster than clicking through folders.

## The shape of a command

A command is like a sentence. The **command name** is the verb, the **options** are adverbs that change how it acts, and the **arguments** are the objects it acts on.

```text
ls   -la   /etc
│    │     └── argument: what to act on
│    └──────── options: how to do it
└───────────── command name: what to do
```

- The **command name** comes first. It names the program to run.
- **Options** (also called flags) start with dashes. A **short option** is one dash and one letter, like `-l`. A **long option** is two dashes and a word, like `--all`.
- **Arguments** are usually file names, folder names or text. Without one, many commands act on the current folder.

Spaces separate the parts, so `ls -l` works but `ls-l` does not.

## Combining short options

Short options can be joined behind one dash. These three commands do the same thing:

```bash
ls -l -a /etc
ls -la /etc
ls -al /etc
```

Long options cannot be joined. Write each one separately: `ls --all --human-readable`. Many short options have a long twin: `-a` and `--all` mean the same.

## Five first commands

| Command | What it does |
|---|---|
| `pwd` | Prints the folder you are in (print working directory) |
| `ls` | Lists the files in a folder; `-l` long format, `-a` include hidden files, `-h` human-readable sizes |
| `date` | Prints the current date and time |
| `echo Hello` | Prints its arguments back to you |
| `clear` | Clears the screen |

## Tab completion

Press **Tab** while you type, and the shell finishes the word for you if there is only one match. It works for command names and for paths:

- Type `/etc/os-r` and press Tab: the shell fills in `/etc/os-release`.
- Type `/etc/s` and press Tab: nothing happens, because several names match. Press **Tab twice** and the shell lists the choices. Type one or two more letters and press Tab again.

Tab completion saves typing and, more importantly, prevents typing mistakes: if Tab does not complete a path, the path is probably wrong.

## History

The shell remembers what you type.

- **Up arrow** and **Down arrow** step through earlier commands. Press Enter to run one again, or edit it first.
- `history` prints the list with a number in front of each command.
- `!!` runs the last command again. A common use is `sudo !!` after a command failed for lack of permission.
- **Ctrl+R** searches history. Press Ctrl+R and type part of a command, for example `os-rel`. The shell shows the newest match after `(reverse-i-search)`. Press Ctrl+R again for an older match, Enter to run it, the Right arrow to edit it first, or **Ctrl+G** to give up.

History is saved to the file `~/.bash_history` when the shell exits, so it is still there next time you log in.

## Stopping and fixing

- **Ctrl+C** stops the command that is running and gives you the prompt back. Use it when something takes too long or waits forever.
- **Ctrl+L** clears the screen, like `clear`, but keeps what you were typing.
- **Case matters.** `ls` works, `LS` does not. Linux treats upper and lower case as different letters in commands, options and file names, so `-l` and `-L` are two different options.
- **`command not found`** means the shell could not find a program with that name. Check the spelling and the case first. If the spelling is right, the program may not be installed yet.

## Worked example

You want to see the log folder of a small web server, with sizes that are easy to read.

```bash
$ ls -lh /var/log
total 1.2M
-rw-r--r-- 1 root root  48K Mar  3 09:12 dpkg.log
drwxr-xr-x 2 root root 4.0K Mar  1 08:00 apt
...
$ LS -lh /var/log
LS: command not found
$ ls -lh /var/lo       # press Tab twice: the shell lists local/ lock/ log/
```

Type `g` and press Tab once more, and the shell completes `/var/log/`.

Later, you need the same listing again. Instead of typing it, press Ctrl+R, type `lh`, and press Enter when `ls -lh /var/log` appears.

## Try it

1. Run `pwd`, `date` and `echo Hello, Linux`.
2. Run `ls -l /etc`, then `ls -la /etc`, and spot the extra lines that start with a dot.
3. Type `cat /etc/os-r`, press Tab, then Enter.
4. Run `history`, then press Ctrl+R, type `date` and press Enter.
5. Run `sleep 100`, which waits for 100 seconds, and stop it with Ctrl+C.
6. Clear the screen with Ctrl+L.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Leaving out the space between the command and its options: `ls-l` is not `ls -l`.
- Combining long options, as in `--all--human-readable`. Write each one with its own two dashes.
- Typing a capital letter by accident. `-L` is a different option from `-l`, and `LS` is not a command.
- Retyping long paths by hand. Press Tab instead; if it does not complete, check the path.
- Closing the terminal to stop a command. Press Ctrl+C instead.

## Key terms

- **Command name**: the first word; it names the program to run.
- **Option (flag)**: a setting that changes how a command works, such as `-l` or `--all`.
- **Argument**: what the command acts on, such as a file or folder.
- **Tab completion**: the shell finishing a command or path when you press Tab.
- **History**: the list of commands you ran, searched with Ctrl+R.
