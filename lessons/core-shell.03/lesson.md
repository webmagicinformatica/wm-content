# Conditions, exit codes and set -euo pipefail

A script that cleans old backups has a typo in a folder name. The `cd` into that folder fails, bash prints an error, and then carries on and runs `rm` in the wrong folder. By default, bash does not stop when a command fails. This is the most dangerous default in shell scripting, and the fix is to check results and tell bash to stop on errors.

## Exit codes

Every command finishes with an **exit code** (also called exit status), a number from 0 to 255:

- **0** means success.
- **Anything else** means failure. The number often says what kind, and each command's manual page lists its codes.

The special variable `$?` holds the exit code of the last command:

```text
$ ls /etc/hostname
/etc/hostname
$ echo $?
0
$ ls /nonexistent
ls: cannot access '/nonexistent': No such file or directory
$ echo $?
2
```

Read `$?` straight away, because the next command replaces it. Some commands use 1 for an ordinary "no": `grep` exits with 0 when it finds a match and 1 when it finds none.

Your own script sets its exit code with `exit`. `exit 0` reports success and `exit 1` reports failure. If you don't call `exit`, the script's code is the code of the last command it ran.

## if and test brackets

`if` runs a command and checks its exit code. Zero takes the `then` branch; anything else takes the `else` branch:

```bash
if grep -q "error" app.log; then
  echo "The log has errors"
else
  echo "The log is clean"
fi
```

Most conditions use the bash test command `[[ ... ]]`, which exits with 0 when the test is true. Leave a space after `[[` and before `]]`.

| Test | True when |
|---|---|
| `[[ -f "$path" ]]` | `$path` is a regular file |
| `[[ -d "$path" ]]` | `$path` is a folder |
| `[[ -z "$text" ]]` | `$text` is empty |
| `[[ "$a" == "$b" ]]` | the two strings are equal (`!=` for not equal) |
| `[[ "$n" -gt 10 ]]` | the number is greater than 10 (`-eq`, `-ne`, `-lt`, `-le`, `-ge`) |

Use `-eq`, `-lt` and the other letter tests for numbers. Inside `[[ ]]`, `<` and `>` compare text in sort order, so `[[ 10 < 9 ]]` is true, because "1" sorts before "9". Put `!` in front of a test to reverse it, and use `elif` for a second condition.

## && and || for short checks

For a one-line check, join two commands:

- `a && b` runs `b` only if `a` succeeded.
- `a || b` runs `b` only if `a` failed.

```bash
mkdir -p logs && echo "Log folder ready"
[[ -d /data ]] || echo "Warning: /data is missing"
```

Keep these for short, simple checks. When there is more than one step in a branch, an `if` is easier to read.

## Strict mode: set -euo pipefail

Put this line straight after the shebang:

```bash
set -euo pipefail
```

It switches on three options:

| Part | What it does |
|---|---|
| `-e` | Stop the script when a command fails |
| `-u` | Treat an unset variable as an error instead of an empty string |
| `-o pipefail` | A pipeline fails if any command in it fails, not just the last |

With `-u`, a typo such as `$bakup_dir` stops the script with `bakup_dir: unbound variable`, instead of quietly using an empty value. Without `pipefail`, `grep "error" missing.log | sort` reports success, because `sort`, the last command, succeeded.

Strict mode is a safety net, not a guarantee. Know its limits:

- `-e` does not stop the script when the failing command is the condition of an `if`, or is followed by `||` or `&&`. That is on purpose: you are checking the result yourself.
- A function called as an `if` condition, or followed by `||`, runs with `-e` switched off inside it.
- It does not check that a command did the right thing, only that it reported success.

So keep explicit checks for the things that matter.

## Errors go to stderr

Error messages belong on **standard error** (stderr), not standard output. Then a user who saves the normal output to a file, or pipes it into another command, still sees the error on the screen. Send a message to stderr with `>&2`, and exit with a non-zero code:

```bash
echo "Error: config file not found" >&2
exit 1
```

## Worked example

```bash
#!/usr/bin/env bash
set -euo pipefail

config="/etc/hostname"

if [[ -f "$config" ]]; then
  echo "Found $config"
else
  echo "Error: $config not found" >&2
  exit 1
fi

lines=$(wc -l < "$config")
echo "$config has $lines line(s)"
```

When the file exists, the script prints two lines and exits with 0. Change `config` to `/etc/nothing` and it prints the error to stderr and exits with 1. Run `echo $?` after each run to see the code.

## Try it

1. Create `check.sh` with the worked example, then run `bash check.sh; echo $?`.
2. Change `config` to `/etc/nothing` and run it again. Then run `bash check.sh > out.txt` and notice that the error still appears on the screen.
3. Remove `set -euo pipefail`, add the line `echo "Value: $not_set"`, and run it. Put the strict-mode line back and run it again to see `unbound variable`.
4. At the prompt, run `ls /nonexistent; echo $?`, and `grep -q root /etc/passwd; echo $?`.
5. Clean up: `rm check.sh out.txt`.

## Common mistakes

- **Checking `$?` too late.** Any command in between, even `echo`, replaces it.
- **No spaces inside `[[ ]]`.** `[[-f file]]` is an error. Write `[[ -f "$file" ]]`.
- **Using `<` or `>` for numbers.** They compare text. Use `-lt` and `-gt`.
- **Trusting `set -e` alone.** It skips `if` conditions and `||` lists, so check important steps yourself.
- **Errors on stdout.** Send them to stderr with `>&2` so they are never lost in a redirect.

## Key terms

- **Exit code**: the number a command returns; 0 for success, anything else for failure.
- **`$?`**: the exit code of the last command.
- **`[[ ]]`**: the bash test command for files, strings and numbers.
- **Strict mode**: `set -euo pipefail`, which stops on errors, unset variables and failed pipelines.
- **stderr**: standard error, the stream for error messages, reached with `>&2`.
