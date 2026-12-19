# Make the shell yours: environment variables, PATH, aliases and .bashrc

You write a small script, save it in a folder of your own, type its name, and bash answers `command not found`. Or you set up a handy shortcut, open a new terminal the next day, and it has gone. Both problems have the same cause: the shell only knows what its settings and startup files tell it. Once you understand variables, PATH, aliases and `.bashrc`, you can fix both for good.

## Shell variables and environment variables

A **variable** is a name that holds a value. You create one with `name=value`, with no spaces around the `=`, and read it with a `$` in front:

```bash
greeting="hello"
echo "$greeting"
```

A plain variable like this is a **shell variable**: it exists only in the current shell. Programs you start from the shell can't see it. `export` turns it into an **environment variable**, which is copied to every program the shell starts:

```text
$ shop=web01
$ bash -c 'echo "[$shop]"'
[]
$ export shop
$ bash -c 'echo "[$shop]"'
[web01]
```

The child shell saw nothing until the variable was exported. Some environment variables are set for you: `HOME` (your home folder), `USER` (your user name), `SHELL` (your login shell), `EDITOR` (the editor programs open for you) and `PATH`. To see them all, run `env` or `printenv`. To see one, run `printenv HOME` or `echo "$HOME"`. By convention, environment variables have upper-case names.

## PATH: how the shell finds a command

When you type `ls`, bash first checks whether `ls` is an alias, a function or a command built into the shell. If it isn't, bash searches the folders listed in **PATH**, separated by colons, **from left to right**, and runs the first match. Think of PATH as the list of shelves the shell checks, in order, when you ask for a tool.

```text
$ echo "$PATH"
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
$ which ls
/usr/bin/ls
$ type ls
ls is aliased to `ls --color=auto'
```

- `which name` shows the file PATH finds for a command.
- `type name` shows what bash will actually run: an alias, a builtin or a file. `type -a name` lists every match.
- The current folder is **not** in PATH. That is why you run a script in it as `./script.sh`.

To run your own scripts by name, put them in a personal folder such as `~/bin` (or `~/.local/bin`) and add that folder to PATH:

```bash
export PATH="$HOME/bin:$PATH"
```

Keep `:$PATH` at the end, or you replace the whole list instead of adding to it. Putting your folder first means your script wins if it has the same name as a system command, so pick names that don't clash. On Ubuntu, the default `~/.profile` already adds `~/bin` and `~/.local/bin` when they exist at login, so you may see a folder listed twice. That is harmless.

## Aliases

An **alias** is a short name for a longer command:

```bash
alias ll='ls -lah'
alias          # list all aliases
unalias ll     # remove one
```

Aliases are for typing less at the prompt. They don't work inside scripts, and they can't take an argument in the middle of the command. When a shortcut needs logic, arguments or to be used by other programs, write a small script in `~/bin` instead. `which` doesn't show aliases; use `type ll`.

## Startup files: making it permanent

Everything you type at the prompt lasts only until that shell exits. To keep a setting, put it in a startup file that bash reads when it starts:

| File | Read by | Put here |
|---|---|---|
| `~/.bashrc` | every new interactive bash, such as a new terminal tab | aliases, `export` lines, prompt settings |
| `~/.profile` | login shells, such as an SSH login | settings for the whole session |

On Ubuntu, `~/.profile` also reads `~/.bashrc`, so `~/.bashrc` is the usual place for your changes. After editing it, reload it into the current shell with `source ~/.bashrc`. Terminals that are already open keep their old settings until you do.

## Safe habits, and fixing a broken PATH

Back up `.bashrc` before you edit it:

```bash
cp ~/.bashrc ~/.bashrc.bak
```

A typo in PATH, such as `export PATH="$HOME/bin"` without `:$PATH`, makes almost every command fail with `command not found`. Don't panic. Commands still work by their full path, and you can put a normal PATH back for the current shell:

```bash
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

Then fix the line in `~/.bashrc` (or restore `~/.bashrc.bak` with `/usr/bin/cp`), and `source` it again.

## Worked example

On a small Ubuntu web server, you want a quick listing alias, a variable for your project folder and a personal `bin` folder. The end of `~/.bashrc` looks like this:

```bash
# My settings
alias ll='ls -lah'
export SHOP_HOME="$HOME/shop"
export PATH="$HOME/bin:$PATH"
```

After `source ~/.bashrc`, `type ll` reports that `ll` is aliased to `ls -lah`, `echo "$SHOP_HOME"` prints the folder, and any executable script you save in `~/bin` runs by name.

## Try it

1. Back up your startup file: `cp ~/.bashrc ~/.bashrc.bak`.
2. See the difference export makes:

   ```bash
   colour=blue
   bash -c 'echo "[$colour]"'
   export colour
   bash -c 'echo "[$colour]"'
   ```

   The first prints `[]`, the second `[blue]`.
3. Print each PATH folder on its own line: `echo "$PATH" | tr ':' '\n'`.
4. Compare `which ls` with `type ls`.
5. Make an alias for this shell only: `alias today='date +%F'`, run `today`, then `unalias today`.
6. Clean up: `unset colour` and `rm ~/.bashrc.bak` (you didn't change `.bashrc`).

## Common mistakes

- Spaces around `=` (`name = value`), which bash reads as a command called `name`.
- Setting `PATH` without `:$PATH` and losing every system folder.
- Editing `~/.bashrc` and expecting open terminals to change without `source`.
- Using an alias inside a script, where aliases are not expanded.
- Using `which` to check an alias; it only looks in PATH.

## Key terms

- **Shell variable**: a name and value that exist only in the current shell.
- **Environment variable**: an exported variable that child programs inherit.
- **PATH**: the colon-separated list of folders the shell searches for commands, left to right.
- **Alias**: a short name for a longer command, for interactive use.
- **`~/.bashrc`**: the startup file read by every new interactive bash.
- **source**: run a file's commands in the current shell, for example to reload `.bashrc`.
