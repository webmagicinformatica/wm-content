# Loops and functions

You need to compress every log file in a folder, or check twenty user names from a list. Typing one command per file works for three files. For three hundred it doesn't, and the list changes every week. **Loops** repeat the same steps for each item, and **functions** give a group of steps a name, so a longer script stays readable.

## for over a list

A `for` loop sets a variable to each item in turn and runs the body once per item:

```bash
for color in red green blue; do
  echo "Colour: $color"
done
```

This prints three lines. The body sits between `do` and `done`. Inside it, `$color` holds the current item.

## for over files with a glob

A **glob** is a file name pattern such as `*.log`. Bash replaces it with the matching names, sorted, before the loop starts, and each name stays whole, even with spaces in it:

```bash
for f in /var/log/*.log; do
  echo "Found: $f"
done
```

Quote `"$f"` inside the loop, as with any variable. If nothing matches, bash leaves the pattern as it is, so the loop runs once with `f` set to the text `/var/log/*.log`. Guard against that with a check at the top of the body:

```bash
for f in /var/log/*.log; do
  [[ -e "$f" ]] || continue
  echo "Found: $f"
done
```

`continue` skips to the next item. `break` leaves the loop completely.

## Avoid `for f in $(ls)`

It looks natural, but it breaks. `$(ls)` produces one block of text, and bash splits it at spaces. A file called `jan report.log` becomes two items, `jan` and `report.log`, and neither exists. The glob form gives the same names without splitting, and it is simpler too.

## while read: one line at a time

To work through a file line by line, use `while` with `read`:

```bash
while IFS= read -r user; do
  echo "Checking account: $user"
done < users.txt
```

- `< users.txt` after `done` feeds the file into the loop.
- `read` reads one line into the variable `user`. When the file ends, `read` fails and the loop stops.
- `-r` keeps backslashes as they are, instead of treating them as escape characters.
- `IFS=` keeps spaces at the start and end of each line.

If the file might contain blank lines, skip them with `[[ -z "$user" ]] && continue` as the first line of the body.

## Functions

A **function** is a named group of commands. You define it once and call it by name, like a command:

```bash
greet() {
  local name="$1"
  echo "Hello, $name"
}

greet "Asha"
greet "Ravi"
```

- **Arguments**: inside a function, `$1` is its first argument, `$2` the second, and so on. They are the function's own arguments, not the script's.
- **`local`**: makes a variable belong to the function. Without it, every variable is global, and a function can overwrite a variable the rest of the script uses.
- **`return`**: sets the function's exit code, from 0 to 255, just like `exit` for a script. Use `return 1` to report failure. To hand back text, `echo` it and capture it with `$(...)`.

A function must be defined before the line that calls it.

## A main function

As scripts grow, a common layout is: settings at the top, then helper functions, then a `main` function that holds the steps in order, and a single line at the very end that calls it, `main "$@"`. The worked example below uses this layout.

Bash reads the whole file before `main` runs, so every function is already defined. The top-level steps are in one place, easy to read from start to finish. `"$@"` passes the script's own arguments on to `main`.

## Worked example: a script with two functions

```bash
#!/usr/bin/env bash
set -euo pipefail

# Print a message with the time in front.
log() {
  echo "$(date +%H:%M:%S) $1"
}

# Report how many lines a file has. Return 1 if it is not a file.
count_lines() {
  local file="$1"
  if [[ -f "$file" ]]; then
    log "$file has $(wc -l < "$file") lines"
  else
    log "Skipping $file: not a file"
    return 1
  fi
}

main() {
  local f
  local skipped=0
  for f in /etc/hostname /etc/os-release /etc/nothing; do
    count_lines "$f" || skipped=$((skipped + 1))
  done
  log "Done. Skipped: $skipped"
}

main "$@"
```

`main` loops over three paths and calls `count_lines` for each. The third path doesn't exist, so `count_lines` logs a message and returns 1. Because the call is followed by `||`, strict mode doesn't stop the script; the failure only adds one to `skipped`. The last line reports `Done. Skipped: 1`.

## Try it

1. Make a practice folder and three files, one with a space: `mkdir -p ~/loops && cd ~/loops && touch a.log b.log "jan report.log"`.
2. Run `for f in *.log; do echo "Found: $f"; done`. You get three lines.
3. Run `for f in $(ls *.log); do echo "Found: $f"; done`. You get four, because the name with a space is split.
4. Run `printf 'asha\nravi\n' > users.txt`, then the `while read` loop from above.
5. Save the worked example as `count.sh` and run `bash count.sh`.
6. Clean up: `cd ~ && rm -r ~/loops`.

## Common mistakes

- **`for f in $(ls)`.** Names with spaces split. Use a glob.
- **No guard for an empty glob.** The loop runs once with the pattern itself.
- **Forgetting `local`.** A function quietly changes a variable used elsewhere.
- **Using `return` to hand back text.** `return` only sets an exit code. Echo the text and capture it with `$(...)`.
- **Calling a function before defining it.** Keep the single `main "$@"` call at the end.

## Key terms

- **Loop**: a block of commands that runs once for each item or line.
- **Glob**: a file name pattern such as `*.log`, expanded by bash into matching names.
- **Function**: a named group of commands, called like a command.
- **Positional parameters**: `$1`, `$2` and so on; a function's or script's arguments.
- **`local`**: a variable that exists only inside one function.
