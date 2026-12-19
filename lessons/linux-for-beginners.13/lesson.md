# Moving files between machines: scp, rsync, curl and wget

Sooner or later you need to move files: a new version of your website to the server, a log file from the server to your laptop, or a tool from the web onto the server. SSH already gives you a secure connection, and two tools use it to copy files: `scp` for quick copies and `rsync` for folders you copy again and again. For downloads from the web, you use `curl` or `wget`, and a checksum tells you the file arrived intact.

## scp: a quick, secure copy

`scp` works like `cp`, except that one side can be on another machine. A remote path has the form `user@host:path`:

```bash
scp report.txt ubuntu@203.0.113.10:/tmp/
scp ubuntu@203.0.113.10:/var/log/nginx/access.log .
scp -r site ubuntu@203.0.113.10:~/
```

- The first command copies a file **to** the server's `/tmp` folder.
- The second copies a file **from** the server into the current folder (`.`).
- `-r` (recursive) copies a whole folder.

The **colon** is what makes a path remote. Without it, `scp report.txt web01` just makes a local copy named `web01`. A path after the colon without a leading `/` starts in the user's home folder, so `web01:site` means `/home/ubuntu/site`. An empty path, as in `web01:`, means the home folder itself.

If you have a `Host web01` entry in `~/.ssh/config`, scp uses it: `scp report.txt web01:/tmp/` picks up the address, user and key from the file. To use a different port, scp takes a capital `-P` (ssh uses a small `-p`).

## rsync: copy only what changed

`rsync` compares the two sides and sends only the files, and parts of files, that differ. The first copy takes as long as scp; the second takes a moment. It must be installed on both machines (most Linux servers have it).

```bash
rsync -avz site/ web01:~/site/
```

- `-a` (archive) copies folders recursively and keeps permissions, timestamps and links.
- `-v` (verbose) lists each file it sends.
- `-z` compresses data on the way, which helps on slow links.

For a remote path, rsync connects over SSH, so your config file and keys work unchanged. To give it a key directly, pass the SSH command with `-e`:

```bash
rsync -avz -e "ssh -i ~/.ssh/web01_ed25519" site/ ubuntu@203.0.113.10:~/site/
```

### The trailing slash rule

One character on the **source** changes the result:

| Command | Result on the server |
|---|---|
| `rsync -av site/ web01:~/www/` | The **contents** of `site` go into `www`: `www/index.html` |
| `rsync -av site web01:~/www/` | The **folder** `site` goes into `www`: `www/site/index.html` |

Read `site/` as "what is inside site" and `site` as "the folder site itself". A slash on the destination makes no difference. Many people always write the slash on both sides so the result is the same every time.

### `--dry-run` and `--delete`

- `--dry-run` (or `-n`) shows exactly what rsync would do and changes nothing. The output ends with `(DRY RUN)`.
- `--delete` removes files from the destination that no longer exist in the source, so the destination becomes an exact copy. Combined with a missing trailing slash or the wrong destination, it can delete the wrong things.

Always run a `--delete` command with `--dry-run` first and read the `deleting` lines before you run it for real.

## Downloads: curl and wget

To fetch a file from the web onto a server, use `curl` or `wget`:

```bash
curl -LO https://example.com/index.html
wget https://example.com/index.html
```

- `curl` prints what it downloads to the screen unless you tell it otherwise. `-O` saves the file under its name from the URL, and `-L` follows redirects (when a site answers "this moved, go here instead"). Use `-o name` to choose your own file name.
- `wget` saves to a file by default and follows redirects on its own. If the file already exists, it saves a new copy as `index.html.1` instead of replacing it.

## Checking a download with sha256sum

Projects often publish a **checksum**, a long string calculated from the file's exact contents. If even one byte changes, the checksum changes. Calculate yours and compare:

```text
$ sha256sum tool.tar.gz
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  tool.tar.gz
```

When the project gives you a checksum file (a line with the checksum, two spaces and the file name), let the tool compare for you:

```text
$ sha256sum -c tool.tar.gz.sha256
tool.tar.gz: OK
```

A damaged or changed file prints `FAILED` and a warning that the checksum did not match. Do not use that file. (On macOS, the command is `shasum -a 256`, with `-c` to check.)

## Choosing a tool

| Job | Tool |
|---|---|
| One file, once | `scp` |
| A folder you update again and again | `rsync -avz` |
| Make the destination an exact copy | `rsync -avz --delete`, after `--dry-run` |
| A file from a web address | `curl -LO` or `wget`, then `sha256sum -c` |

## Worked example

You keep a small website in a `site` folder on your laptop and publish it to your Ubuntu web server. The first sync, tried as a dry run:

```text
$ rsync -avz --dry-run site/ web01:~/site/
sending incremental file list
created directory /home/ubuntu/site
./
index.html
style.css

sent 123 bytes  received 64 bytes  374.00 bytes/sec
total size is 55  speedup is 0.29 (DRY RUN)
```

The list shows `index.html` directly, not `site/index.html`, so the files will land in `~/site` as intended. You run the same command without `--dry-run`. Later you edit `index.html` and delete `style.css`, then run `rsync -avz --delete --dry-run site/ web01:~/site/`. The output shows `deleting style.css` and only `index.html` to send. That is what you want, so you run it again without `--dry-run`.

## Try it

You need a Linux machine with rsync installed. Everything happens in one scratch folder, so no server is needed: rsync also copies between local folders.

1. Make a source folder:

   ```bash
   mkdir -p ~/rsync-test/src && cd ~/rsync-test
   echo hello > src/a.txt
   echo world > src/b.txt
   ```

2. Compare `rsync -av --dry-run src/ dest1/` with `rsync -av --dry-run src dest2/`. The first lists `a.txt`, the second `src/a.txt`.
3. Run `rsync -av src/ dest1/`, delete `src/b.txt`, then run `rsync -av --delete --dry-run src/ dest1/` and find the `deleting b.txt` line.
4. Make and check a checksum: `sha256sum src/a.txt > a.sha256`, then `sha256sum -c a.sha256` (prints `OK`).
5. Clean up: `cd ~ && rm -rf ~/rsync-test`.

## Common mistakes

- Forgetting the colon, so `scp file web01` makes a local copy named `web01`.
- Leaving off the source's trailing slash and getting `site/site/` on the server.
- Running `--delete` without a dry run first.
- Using `curl` without `-O` or `-o` and filling the screen with the file.
- Skipping the checksum on files you download to run as programs.

## Key terms

- **Remote path**: `user@host:path`, a path on another machine.
- **Archive mode** (`-a`): rsync's option to copy recursively and keep permissions, times and links.
- **Trailing slash**: a `/` at the end of rsync's source, meaning "the contents of this folder".
- **Dry run**: a test that shows what would happen without changing anything.
- **Checksum**: a value calculated from a file's contents, used to prove it has not changed.
