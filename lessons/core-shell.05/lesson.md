# Arguments, input and environment variables

A script that backs up one fixed folder is useful once. A script that you can point at any folder, tell to be quiet or chatty, and configure without editing it is useful every day, by you, by a colleague and by a scheduler. That flexibility comes from three places: **arguments** on the command line, **options** such as `-v`, and **environment variables**.

## Positional parameters

When you run a script with words after its name, bash stores them in numbered variables:

```text
./backup.sh "my notes.txt" /srv/backups
     $0           $1             $2
```

| Variable | Holds |
|---|---|
| `$0` | the script's name, as you typed it |
| `$1`, `$2`, ... | the first, second and later arguments (`${10}` from ten on) |
| `$#` | how many arguments there are |
| `"$@"` | all the arguments, each one kept as a separate word |

Quotes on the command line group words: `"my notes.txt"` arrives as one argument, `$1`, with the space inside it.

## Why "$@" needs its quotes

`"$@"` is the safe way to pass all arguments on, for example into a loop or to another command. Without the quotes, `$@` is split at spaces like any unquoted variable:

```text
$ cat args.sh
for a in "$@"; do echo "[$a]"; done
$ bash args.sh "my file.txt" backup
[my file.txt]
[backup]
```

With `for a in $@` instead, the same call prints three items: `[my]`, `[file.txt]` and `[backup]`. Always write `"$@"`, with double quotes.

## A usage message and exit 2

When the input is wrong, a script should say how to use it and stop, before it does anything. By convention, a usage message goes to stderr, and the script exits with **2** for "wrong usage", keeping 1 for "something failed while working":

```bash
usage() {
  echo "Usage: $0 [-v] [-o DIR] FILE..." >&2
}

if [[ $# -eq 0 ]]; then
  usage
  exit 2
fi
```

In a usage line, square brackets mark optional parts, and `...` means "one or more".

## Options with getopts

Options are the short flags such as `-v` or `-o DIR`. The bash built-in `getopts` reads them one at a time in a `while` loop:

```bash
verbose=0
outdir="/tmp/backups"

while getopts "vo:h" opt; do
  case "$opt" in
    v) verbose=1 ;;
    o) outdir="$OPTARG" ;;
    h) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
```

- `"vo:h"` lists the letters the script accepts. A colon after a letter, as in `o:`, means that option takes a value, which `getopts` puts in `$OPTARG`.
- `case` picks the branch that matches the letter. `*)` catches anything else.
- For an unknown option or a missing value, `getopts` prints its own error, such as `illegal option -- x`, sets `opt` to `?`, and the `*)` branch shows the usage and exits with 2.
- `getopts` accepts `-v -o out` and the combined form `-vo out`.
- `shift $((OPTIND - 1))` removes the options it has read, so `$1` and `"$@"` now hold only the remaining arguments, such as file names.

`getopts` stops at the first argument that is not an option, so options must come **before** the file names. It handles short options only; for long ones such as `--verbose`, scripts use other approaches.

## Defaults from the environment

An **environment variable** is a variable that a program passes on to the programs it starts. A script can read settings from one, with a default when it is not set:

```bash
outdir="${BACKUP_DIR:-/tmp/backups}"
```

`${VAR:-default}` gives the value of `VAR` if it is set and not empty, and `default` otherwise. To set it for a single run, put the assignment in front of the command:

```bash
BACKUP_DIR=/srv/backups ./backup.sh notes.txt
```

This is how automation tools, containers and services usually configure scripts: no editing, and no questions asked.

## Asking questions with read

For an interactive script, `read -r -p` shows a prompt and waits for an answer:

```bash
read -r -p "Delete old backups? [y/N] " answer
if [[ "$answer" == "y" ]]; then
  echo "Deleting"
fi
```

A script run by a scheduler, a pipeline or a service has **no person** to answer. `read` gets the end of its input, fails, and with `set -e` the script stops, or without it, carries on with an empty answer. So scripts meant for automation should take everything they need from arguments, options and environment variables, and never ask. If you want a confirmation for people, add an option such as `-y` that skips it.

## Worked example

```bash
#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 [-v] [-o DIR] FILE..." >&2
}

verbose=0
outdir="${BACKUP_DIR:-/tmp/backups}"

while getopts "vo:h" opt; do
  case "$opt" in
    v) verbose=1 ;;
    o) outdir="$OPTARG" ;;
    h) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done
shift $((OPTIND - 1))

if [[ $# -eq 0 ]]; then
  usage
  exit 2
fi

mkdir -p "$outdir"
for file in "$@"; do
  if [[ "$verbose" -eq 1 ]]; then
    echo "Copying $file to $outdir"
  fi
  cp -- "$file" "$outdir/"
done
echo "Copied $# file(s) to $outdir"
```

The output folder comes from `-o`, else from `BACKUP_DIR`, else `/tmp/backups`. The `--` after `cp` marks the end of options, so a file whose name starts with `-` is still treated as a file. `./backup.sh -v -o out "my notes.txt" b.txt` copies both files and prints three lines. `./backup.sh` alone prints the usage and exits with 2.

## Try it

1. Make a folder: `mkdir -p ~/args && cd ~/args`, and save the worked example as `backup.sh`. Run `chmod +x backup.sh`.
2. Create two files: `echo hi > "my notes.txt"` and `echo b > b.txt`.
3. Run `./backup.sh; echo $?`. You see the usage and `2`.
4. Run `./backup.sh -x; echo $?`, then `./backup.sh -v -o out "my notes.txt" b.txt` and `ls out`.
5. Run `BACKUP_DIR=env-out ./backup.sh b.txt` and `ls env-out`.
6. Clean up: `cd ~ && rm -r ~/args`.

## Common mistakes

- **`$@` without quotes.** Arguments with spaces split. Write `"$@"`.
- **Options after file names.** `getopts` stops at the first non-option.
- **Forgetting `shift $((OPTIND - 1))`.** The options stay in `$1` and `"$@"`.
- **Asking questions in automation.** Nobody answers. Use options and environment variables.
- **No usage message.** A wrong call should explain itself and exit with 2.

## Key terms

- **Argument**: a word given to a script after its name.
- **Positional parameters**: `$1`, `$2` and so on; `$#` counts them and `"$@"` lists them all.
- **Option**: a flag such as `-v`, read with `getopts`.
- **`OPTARG`**: the value given with an option that takes one.
- **Environment variable**: a variable passed on to the programs a shell starts.
- **Usage message**: a short line showing how to call the script.
