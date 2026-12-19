# Variables, quoting and command substitution

You write a script that copies a file called `my notes.txt`, and it fails with two errors: one about a file called `my` and one about `notes.txt`. Nothing is wrong with the file. The script forgot a pair of quotes. Variables and quoting are where most bash bugs start, and a few simple habits prevent nearly all of them.

## Variables

A **variable** is a name that holds a piece of text. You create one by writing the name, an equals sign and the value, with **no spaces** around the `=`:

```bash
name="Asha"
backup_dir="/var/backups"
```

With spaces, bash reads the line as a command. `name = Asha` tries to run a command called `name`, and fails with `name: command not found`.

To use a variable, put `$` in front of its name: `$name`. The longer form `${name}` does the same thing, and you need it when letters follow the name directly:

```text
$ echo "Files for ${name}_backup"
Files for Asha_backup
$ echo "Files for $name_backup"
Files for
```

In the second line, bash looked for a variable called `name_backup`, found nothing, and printed an empty string. It gave no error.

Variable names use letters, digits and underscores, and can't start with a digit. Use lowercase names for your own variables. Uppercase names such as `PATH`, `HOME` and `USER` are used by the system, and you don't want to overwrite one by accident.

## Double quotes and single quotes

Quotes decide what bash does with the text inside them.

| Double quotes `"..."` | Single quotes `'...'` |
|---|---|
| `$name` is replaced by its value | `$name` stays as the literal text `$name` |
| `$(...)` runs the command inside | `$(...)` stays as text |
| Spaces are kept; the text stays one word | Spaces are kept; the text stays one word |
| Use for almost everything with variables | Use for text that must not change |

```text
$ echo "Hello, $name"
Hello, Asha
$ echo 'Hello, $name'
Hello, $name
```

Single quotes are right for fixed patterns, for example a `grep` or `sed` expression full of `$` and `*` characters that bash must leave alone.

## Always quote "$var"

Without quotes, bash takes the value of a variable and then **splits it at spaces** into separate words, and also expands any `*` or `?` in it as a file pattern. With quotes, the value stays exactly one word.

```bash
file="my notes.txt"
ls -l $file      # wrong: ls gets two arguments, "my" and "notes.txt"
ls -l "$file"    # right: ls gets one argument, "my notes.txt"
```

The first `ls` prints `cannot access 'my'` and `cannot access 'notes.txt'`. The second lists the file. The habit to build is simple: write `"$var"`, with double quotes, every time you use a variable, unless you have a clear reason not to.

## Command substitution

`$(command)` runs a command and puts its output in place, with the final newline removed. You can store it in a variable or use it inside a string:

```bash
today=$(date +%F)
echo "Today is $today"
echo "There are $(ls | wc -l) entries here"
```

`date +%F` prints the date as year, month and day, for example `2026-12-19`. That format sorts correctly as text, which makes it ideal in file names. You may see an older form with backticks, `` `date` ``. It does the same job, but `$(...)` is easier to read and can be nested, so prefer it.

## Arithmetic

Bash treats values as text. To do sums, use `$(( ))`:

```text
$ echo "$(( 7 * 24 ))"
168
$ count=5
$ count=$(( count + 1 ))
$ echo "$count"
6
```

Inside `$(( ))`, you can write variable names without `$`. Bash does **whole-number** arithmetic only: `$(( 7 / 2 ))` gives `3`, not 3.5.

## Worked example: a dated backup file name

```bash
#!/usr/bin/env bash
src="my notes.txt"
today=$(date +%F)
backup="notes-$today.tar.gz"

tar -czf "$backup" "$src"
echo "Saved $src to $backup"
```

`today` holds the date from `date +%F`. `backup` joins fixed text and the variable into one name, such as `notes-2026-12-19.tar.gz`. Both variables are quoted on the `tar` line, so the space in `my notes.txt` causes no trouble. Run it on two different days and you get two archives that sort in date order.

## Try it

1. In a terminal, make a practice folder: `mkdir -p ~/quoting && cd ~/quoting`.
2. Create a file with a space in its name: `echo "hello" > "my notes.txt"`.
3. Run `file="my notes.txt"`, then `ls -l $file`, then `ls -l "$file"`. Compare the output.
4. Run `name=Asha`, then `echo "Hi $name"` and `echo 'Hi $name'`.
5. Run `echo "Backup name: notes-$(date +%F).tar.gz"`.
6. Run `echo "$(( 60 * 60 * 24 ))"` to get the number of seconds in a day.
7. Clean up: `cd ~ && rm -r ~/quoting`.

## Common mistakes

- **Spaces around `=`.** `name = value` runs a command called `name`. Write `name=value`.
- **Unquoted variables.** A value with a space or a `*` breaks into several words or matches files. Write `"$var"`.
- **Single quotes around a variable you want to expand.** `'$HOME'` prints the text `$HOME`.
- **Letters straight after a name.** `$name_backup` reads a different variable. Write `${name}_backup`.
- **Expecting decimals from `$(( ))`.** Bash arithmetic gives whole numbers.

## Key terms

- **Variable**: a name that holds text, set with `name=value` and read with `$name`.
- **Expansion**: bash replacing `$name`, `$(...)` or `$(( ))` with a value before running the command.
- **Word splitting**: breaking an unquoted value into separate words at spaces.
- **Command substitution**: `$(command)`, which inserts a command's output.
- **Arithmetic expansion**: `$(( ))`, which calculates a whole-number result.
