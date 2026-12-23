# Find anything: find by name, size, owner, permissions and time, with -exec

A task reads: "Find all files on the system owned by user `alice` that are larger than 1 MB and save their full paths to `/root/alice-big.txt`." There is no search box and no file manager. There is `find`, and it is on every Linux system, which is why exam tasks love it.

## How a find command is built

```text
find  PATH...  TESTS  ACTION
```

`find` walks the directory tree from each **path**, checks every file against the **tests**, and runs the **action** on each match. With no action, it prints the path. Tests are joined with "and" unless you say otherwise.

## The tests you need

| Test | Matches | Example |
|---|---|---|
| `-name`, `-iname` | file name by pattern; `-iname` ignores case | `-name '*.conf'` |
| `-type` | `f` file, `d` directory, `l` symbolic link | `-type f` |
| `-size` | size; `+` more than, `-` less than; `k`, `M`, `G` | `-size +100M` |
| `-user`, `-group` | owner or group, by name or number | `-user alice` |
| `-perm` | permission bits | `-perm -4000` |
| `-mtime`, `-mmin` | modified, in days or minutes | `-mtime -7`, `-mmin -30` |

A few details decide whether your answer is right:

- **Quote patterns**: `-name '*.log'`. Without quotes the shell may expand `*.log` before `find` sees it.
- **Sizes round up** to the unit. `-size +1M` means more than 1 MiB, but `-size -1M` matches only empty files, because any file with data rounds up to 1. Use `-size -1024k` instead.
- **Time**: `-mtime -7` is less than 7 days ago, `-mtime +7` more than 7 full days ago. `-mmin -30` is the last 30 minutes.
- **Permissions**: `-perm 4000` matches files whose mode is *exactly* 4000, which is almost never what you want. `-perm -4000` means "at least these bits", so it finds every setuid file. `-perm /6000` means "any of these bits", so setuid or setgid. `-perm -o+w` finds files that others can write to.

## Combining tests

- `-a` (and) is the default between tests. `-o` means or.
- `!` or `-not` negates the next test: `-not -user root`.
- Parentheses group tests. Escape them so the shell passes them on: `\( -name '*.log' -o -name '*.gz' \)`.
- `-maxdepth 1` stops `find` going deeper than the given level. Put it right after the path, before the tests.
- `-xdev` stays on one filesystem, so a search from `/` skips `/proc`, `/sys` and other mounts.

```bash
find /var/log -maxdepth 1 -type f \( -name '*.log' -o -name '*.gz' \) -mtime -7
```

This lists regular files directly in `/var/log`, ending in `.log` or `.gz`, changed in the last week. And `find /home -type f -not -user root` finds files under `/home` that root does not own, a quick way to spot stray ownership.

## Acting on the results

| Action | What it does |
|---|---|
| `-exec cmd {} \;` | runs `cmd` once per file; `{}` is the file name |
| `-exec cmd {} +` | runs `cmd` once with many file names, much faster |
| `-delete` | deletes matches; put it last and test without it first |
| `-print0` | prints names separated by a null character, for `xargs -0` |

```bash
find /srv/data -type f -name '*.tmp' -exec ls -l {} \;
find /srv/data -type f -name '*.tmp' -exec ls -l {} +
find /srv/data -type f -name '*.tmp' -print0 | xargs -0 rm -f
```

The first runs `ls` once for every file. The second gives all the names to one `ls`. With `+`, the `{}` must come last, just before the `+`.

**Spaces in names**: a plain pipe into `xargs` splits on spaces, so `my report.txt` becomes two broken names. `-print0` with `xargs -0` separates names by a null character, which can never appear in a file name, so every name arrives whole.

Before any `-delete` or `rm`, run the same command with no action and read the list.

## Saving results the way tasks ask

Exam tasks usually want the output in a file. Redirect standard output to it, and send errors (such as "Permission denied") elsewhere so they do not hide real results:

```bash
find / -xdev -type f -user alice -size +1M 2>/dev/null > /root/alice-big.txt
wc -l /root/alice-big.txt
head /root/alice-big.txt
```

`find` prints full paths because the starting path, `/`, is absolute. Check the file is not empty and that each line is a path, one per line. If the task asks for only names or a sorted list, add `-printf '%f\n'` or pipe through `sort`.

## Worked example: copy a user's files

"Find all regular files owned by `alice` and copy them to `/root/found`, keeping their attributes."

```bash
sudo -i
mkdir -p /root/found
find / -xdev -type f -user alice -not -path '/root/found/*' -exec cp -p {} /root/found/ \;
ls -l /root/found
```

`cp -p` keeps the mode, owner and timestamps, so the copies still show `alice` as the owner. That is why the command excludes `/root/found` itself: otherwise `find` could meet the copies it just made. If two files share a name, the second overwrites the first; `cp -p --parents` keeps the directory structure instead.

## locate: a faster index

`locate` searches a database of file names instead of walking the disk, so it answers in a moment. On current distributions it comes from the `plocate` package (older systems use `mlocate`), and it may not be installed. The database is refreshed once a day, or by running `sudo updatedb`, so new files are missing until then. It only matches names. `find` is always present, always current, and can test owner, size, time and permissions, so learn `find` first.

## Try it

1. On `node1`, make a few files: `mkdir -p /tmp/findlab && cd /tmp/findlab && touch a.log b.log "my report.txt" && truncate -s 2M big.img`.
2. Find files over 1 MB: `find /tmp/findlab -type f -size +1M`. You see `big.img`.
3. Find recent `.log` files: `find /tmp/findlab -name '*.log' -mmin -10`.
4. List setuid programs: `find /usr/bin -perm -4000 -type f`. You see `passwd` and `sudo` among them.
5. Remove the text file safely: `find /tmp/findlab -name '*.txt' -print0 | xargs -0 rm -v`.
6. Clean up: `rm -r /tmp/findlab`.

## Exam tips

- Use `-perm -4000` for setuid, not `-perm 4000`.
- Add `2>/dev/null` when searching from `/`, and write results with `>` to the exact path the task names.
- Run a destructive `find` without `-delete` or `-exec rm` first, and check the list.
- Use `-exec ... {} +` or `xargs -0` for many files; `\;` is slow but simple.
- Prefer `find` over `locate`: the `locate` database can be out of date.

## Key terms

- **Test**: a condition such as `-name` or `-size` that each file is checked against.
- **Action**: what `find` does with a match, such as `-print`, `-exec` or `-delete`.
- **setuid**: a permission bit that makes a program run as its owner.
- **Null character**: a separator that cannot appear in file names, used by `-print0` and `xargs -0`.
