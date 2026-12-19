# Text power tools: grep, sed, awk, cut, sort and pipes

A website feels slow, and someone asks: which addresses are sending the most requests, and which pages are failing? The answers are in the web server's access log, a text file with one line per request. You don't need a spreadsheet or a special program. A handful of small Linux tools, joined with pipes, can answer questions like these in seconds.

## The sample log

Every example below uses this short access log, saved as `access.log`. Each line is one request: the client address, the time, the request, the status code and the size in bytes.

```text
203.0.113.10 - - [18/Dec/2026:09:00:01 +0000] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [18/Dec/2026:09:00:04 +0000] "GET /products HTTP/1.1" 200 8432
203.0.113.10 - - [18/Dec/2026:09:00:09 +0000] "POST /checkout HTTP/1.1" 500 734
192.0.2.44 - - [18/Dec/2026:09:01:15 +0000] "GET /admin HTTP/1.1" 404 512
203.0.113.10 - - [18/Dec/2026:09:02:30 +0000] "GET /products HTTP/1.1" 200 8432
198.51.100.7 - - [18/Dec/2026:09:03:45 +0000] "GET /cart HTTP/1.1" 200 1024
```

## grep: keep the lines that match

`grep PATTERN FILE` prints every line that contains the pattern. The options you will use most:

| Option | Meaning | Example |
|---|---|---|
| `-i` | ignore upper and lower case | `grep -i 'post' access.log` |
| `-v` | invert: lines that do **not** match | `grep -v ' 200 ' access.log` |
| `-n` | show line numbers | `grep -n 'admin' access.log` |
| `-c` | count matching lines instead of printing them | `grep -c ' 200 ' access.log` gives `4` |
| `-r` | search every file under a folder | `grep -r 'PermitRootLogin' /etc/ssh` |
| `-E` | extended patterns, such as `a|b` for "a or b" | `grep -E ' (404|500) ' access.log` |

Put the pattern in single quotes so the shell passes it to grep unchanged. The spaces in `' 200 '` matter: they stop a match on a size such as `12005`.

## cut: pick fields

`cut -d' ' -f1` splits each line at the delimiter (`-d`, here a space) and keeps field 1. You can keep several fields with `-f1,7` or a range with `-f1-3`. It suits files with one clear separator, such as `/etc/passwd`, where `cut -d: -f1,7 /etc/passwd` prints each user name and login shell.

## sort and uniq: order and count

- `sort` sorts lines as text, character by character. That means `10` comes before `9`, because `1` comes before `9`.
- `sort -n` sorts by number, so `9` comes before `10`. Use it whenever the lines start with numbers.
- `sort -rn` sorts by number in reverse: largest first.
- `uniq -c` collapses repeated lines that sit **next to each other** and puts a count in front. Sort first, or the same value is counted in several places.

## sed: find and replace in a stream

`sed 's/old/new/g'` replaces `old` with `new` on every line it reads. The `s` means substitute, and the `g` at the end means every match on the line, not only the first. sed prints the result and leaves the file alone.

To change the file itself, add `-i`. Give `-i` a suffix and sed keeps a backup first:

```bash
sed -i.bak 's/203\.0\.113\.10/client-a/g' copy.log
```

This edits `copy.log` and saves the original as `copy.log.bak`. The backslashes make each dot a real dot; on its own, a dot in a pattern matches any character.

## awk: work with columns

awk splits each line into fields on spaces and names them `$1`, `$2` and so on. `$0` is the whole line.

```bash
awk '{print $1, $9}' access.log               # address and status
awk '$9 >= 400 {print $9, $7}' access.log     # only failed requests
```

The part before the braces is a condition. awk runs the action only on lines where it is true. Here `$9` is the status code and `$7` is the path, so the second command prints `500 /checkout` and `404 /admin`. For files with another separator, use `-F`, for example `awk -F: '{print $1}' /etc/passwd`.

## Worked example: top client addresses

Build the pipeline one tool at a time, and run it after each step so you can see what changes.

```text
$ cut -d' ' -f1 access.log
203.0.113.10
198.51.100.7
203.0.113.10
192.0.2.44
203.0.113.10
198.51.100.7

$ cut -d' ' -f1 access.log | sort | uniq -c
      1 192.0.2.44
      2 198.51.100.7
      3 203.0.113.10

$ cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -1
      3 203.0.113.10
```

`cut` keeps the addresses, `sort` puts equal addresses together, `uniq -c` counts them, `sort -rn` puts the biggest count first, and `head` keeps the top line. On a real server, the same pipeline works on a log of a million lines.

## Try it

1. Make a folder and save the sample log above as `access.log` inside it (paste it into `nano access.log`, or use a here-document with `cat > access.log`):

   ```bash
   mkdir -p ~/text-practice && cd ~/text-practice
   ```

2. Count the successful requests: `grep -c ' 200 ' access.log`. You should see `4`.
3. List the failures with their paths: `awk '$9 >= 400 {print $9, $7}' access.log`.
4. Compare `printf '9\n10\n100\n' | sort` with the same command using `sort -n`.
5. Run the top-addresses pipeline above one step at a time.
6. Clean up: `cd ~ && rm -r ~/text-practice`.

## Common mistakes

- Using `uniq -c` without `sort` first, so the same address appears several times.
- Sorting counts with plain `sort` and getting `10` above `9`. Use `sort -n` or `sort -rn`.
- Running `sed -i` without a backup suffix on a file you can't easily get back.
- Forgetting the single quotes, so the shell changes `$1` or `|` before the tool sees it.
- Matching `200` without spaces and catching sizes or times that contain those digits.

## Key terms

- **Pattern**: the text, or rule for text, that grep or sed looks for.
- **Field**: one column of a line, split on a delimiter.
- **Delimiter**: the character that separates fields, such as a space or a colon.
- **Pipeline**: several commands joined with `|`, each reading the previous one's output.
- **In-place edit**: `sed -i`, which changes the file instead of printing the result.
