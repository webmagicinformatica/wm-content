# Your first bash script: shebang, permissions and running it

Every morning you type the same four commands to check a server: the date, who is logged in, how full the disk is, and whether a service is running. One day you forget one of them. A **script** fixes this. You write the commands into a file once, and from then on you run the file. The commands run the same way, in the same order, every time.

## What a script is, and when to write one

A bash script is a plain text file that holds commands for the **bash** shell. When you run it, bash reads the file from top to bottom and runs each line as if you had typed it at the prompt.

Write a script when:

- you have typed the same group of commands more than twice;
- the steps must happen in an exact order, for example before and after a backup;
- someone else, or a scheduler, needs to run the steps without you.

A good first rule: if you can do it by hand in the terminal, you can put it in a script. Anything you have learned at the prompt (paths, pipes, redirection) works the same way inside the file.

## The shebang line

The first line of a script tells Linux which program should read the rest of the file. It starts with the two characters `#!`, often called the **shebang** (from "hash" and "bang"), followed by the path to that program.

```bash
#!/usr/bin/env bash
```

There are two common forms:

| Shebang | What it does | When to use it |
|---|---|---|
| `#!/bin/bash` | Runs bash from that exact path | Fine on most Linux systems, where bash lives in `/bin` |
| `#!/usr/bin/env bash` | Asks `env` to find `bash` on your PATH | Works even where bash is installed somewhere else |

Both are correct on a normal Linux server. `#!/usr/bin/env bash` is the more portable choice, so it is used in all the examples here. One limit: on Linux you can't reliably add options after `bash` on the `env` line. Put settings such as `set -e` inside the script instead.

The shebang must be the very first line, with nothing before it, not even a blank line or a space.

## Comments, echo and names

- A line that starts with `#` is a **comment**. Bash ignores it. Use comments to say what the script does and why, for the next person who reads it, which is often you.
- `echo` prints text. It is the simplest way for a script to tell you what it is doing.
- Name scripts in lowercase with hyphens, and end them in `.sh`, for example `check-disk.sh`. The ending is only a hint for people and editors; Linux reads the shebang, not the name.

## Making it executable

A new file is not allowed to run as a program. You give it the **execute** permission with `chmod`:

```bash
chmod +x hello.sh
```

`ls -l hello.sh` then shows an `x` in the permissions, such as `-rwxr-xr-x`.

## Two ways to run a script

| Command | Needs `chmod +x`? | Uses the shebang? |
|---|---|---|
| `./hello.sh` | Yes | Yes |
| `bash hello.sh` | No | No: you chose bash yourself |

`bash hello.sh` is handy for a quick test. `./hello.sh` is how a finished script normally runs, and it is the only way the shebang is used.

## Why `./` is needed

When you type a command name without a slash, the shell looks for it only in the folders listed in your **PATH** variable. Your current folder is not on that list, on purpose: otherwise a file called `ls` in a downloaded folder could run instead of the real `ls`.

So `hello.sh` on its own gives `command not found`, even when you are in the same folder. `./hello.sh` means "the file `hello.sh` in this folder", which is a path, so the shell runs it directly.

To run a script by name from anywhere, put it in a folder that is on your PATH. Many distributions add `~/bin` or `~/.local/bin` to the PATH at login, if the folder exists. Check with `echo "$PATH"`.

## Worked example

Build a three-line script, one line at a time:

```bash
mkdir -p ~/scripts
cd ~/scripts
nano hello.sh
```

Type these three lines into the editor, save and exit:

```bash
#!/usr/bin/env bash
# hello.sh: a first script that greets you
echo "Hello, $USER. You are in $PWD"
```

Line 1 is the shebang. Line 2 is a comment. Line 3 prints a greeting, using two variables that bash already knows: `$USER` (your user name) and `$PWD` (the current folder).

Now run it two ways:

```text
$ bash hello.sh
Hello, asha. You are in /home/asha/scripts
$ ./hello.sh
bash: ./hello.sh: Permission denied
$ chmod +x hello.sh
$ ./hello.sh
Hello, asha. You are in /home/asha/scripts
$ hello.sh
hello.sh: command not found
```

The first run works without the execute permission, because you asked bash to read the file. The second fails until `chmod +x`. The last fails because the current folder is not on the PATH.

## Try it

1. Open a terminal on any Linux machine and make a practice folder: `mkdir -p ~/scripts && cd ~/scripts`.
2. Create `hello.sh` with the three lines from the worked example.
3. Run it with `bash hello.sh`, then with `./hello.sh`. Read the error.
4. Run `chmod +x hello.sh`, check with `ls -l hello.sh`, and run `./hello.sh` again.
5. Add a fourth line, `date`, save, and run the script once more.
6. Clean up: `cd ~ && rm -r ~/scripts`.

## Common mistakes

- **A blank line or space before `#!`.** The shebang only works on the very first line, starting at the first character.
- **Running a bash script with `sh script.sh`.** On many systems `sh` is a smaller shell, so bash-only features fail with odd errors. Use `./script.sh` or `bash script.sh`.
- **Forgetting `chmod +x`.** The result is `Permission denied`.
- **Typing `script.sh` without `./`.** The result is `command not found`.
- **Windows line endings.** A script saved on Windows can fail with an error that mentions `bash\r`. Save the file with Unix (LF) line endings.

## Key terms

- **Script**: a text file of commands that a shell runs from top to bottom.
- **Shebang**: the `#!` first line that names the program that runs the script.
- **Comment**: a line starting with `#` that bash ignores.
- **Execute permission**: the `x` permission, added with `chmod +x`, that lets a file run as a program.
- **PATH**: the list of folders the shell searches for a command name.
