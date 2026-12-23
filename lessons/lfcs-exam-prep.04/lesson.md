# No internet in the exam: man pages, apropos and /usr/share/doc

A task asks you to mount a filesystem at boot so the host still starts if the disk is missing. You remember there is an `/etc/fstab` option for that, but not its name. There is no browser tab to search. The answer is already on the machine, in a man page, and the skill is finding it in under a minute.

The man pages are the open-book part of the exam: you still need to know which page to open.

## What the exam lets you use

During LFCS you may use only what the exam's terminal can reach: man pages, documents installed by the distribution under `/usr/share` (including `/usr/share/doc`), and packages from the distribution's repositories. No web search and no notes. So practise with the same tools now.

## Man page sections

Man pages are grouped into numbered sections. Three matter most for a sysadmin:

| Section | Holds | Example |
|---|---|---|
| `1` | user commands | `man 1 ls` |
| `5` | file formats and configuration files | `man 5 fstab`, `man 5 crontab` |
| `8` | system administration commands | `man 8 mount`, `man 8 useradd` |

The same name can exist in more than one section. `man mount` opens the command, but the **options you put in `/etc/fstab`** are described in `man 5 fstab` and in the FILESYSTEM-INDEPENDENT MOUNT OPTIONS part of `man 8 mount`. `man crontab` shows the command; `man 5 crontab` shows the file format, including the time fields. To see every section that has a page for a name:

```bash
man -f crontab
```

It prints one line per page, such as `crontab (1)` and `crontab (5)`, each with a one-line description. (`whatis crontab` does the same.)

## Moving around inside a page

`man` shows pages in a pager, usually `less`. A few keys do most of the work:

| Key | Does |
|---|---|
| `/word` then Enter | search forward for `word` |
| `n` / `N` | next / previous match |
| `g` / `G` | top / bottom of the page |
| `q` | quit |

Many pages end with an **EXAMPLES** part, which is often the fastest route to a correct command. Jump to it with `/EXAMPLE`. In `man 5 fstab`, search `/nofail` to find the option from the opening task: `nofail` means "do not report errors for this device if it does not exist".

## Finding a page you don't know the name of

`apropos` searches the short descriptions of all man pages. `man -k` is the same command.

```bash
apropos "logical volume"
man -k crontab
apropos -s 8 user
```

The first lists every LVM command; the last limits results to section `8`. If `apropos` replies "nothing appropriate", the search index may be empty, for example on a freshly built server. Build it, then try again:

```bash
sudo mandb
```

`mandb` reads every installed page and creates the index. It takes a few seconds to a minute.

## /usr/share/doc: sample configurations

Each package can install extra documents in `/usr/share/doc/<package>`: a README, a changelog, and sometimes complete example configuration files.

```bash
ls /usr/share/doc/nftables
find /usr/share/doc -iname '*example*' | head
zless /usr/share/doc/<package>/README.gz
```

What you find depends on the package and the distribution: Ubuntu compresses many of these files with gzip, so read them with `zless` or `zcat`. Look here for services such as chrony, nftables and SSSD, where a working sample file is quicker to adapt than writing one from scratch. Some packages keep samples elsewhere under `/usr/share`, so `find /usr/share -iname '*example*'` is worth a try too.

On a minimized Ubuntu image, man pages and documentation may be stripped out. If `man` tells you the system has been minimized, `sudo unminimize` restores them.

## A command's own help

Most commands print a short summary with `--help`, and the `ip` family has its own: `ip address help`, `ip route help`. This is often faster than a full man page when you only need the name of an option.

Use the habit of short "copy the example, then adapt" pages: find an example that is close to what you need, copy it, and change only the values. It is faster and safer than writing from memory.

## Man pages worth knowing, by domain

| Domain | Pages |
|---|---|
| Storage | `fstab(5)`, `mount(8)`, `lvm(8)`, `lvcreate(8)`, `exports(5)`, `auto.master(5)` |
| Networking | `sshd_config(5)`, `ssh_config(5)`, `nft(8)`, `nmcli-examples(7)`, `ip-route(8)` |
| Operations | `systemd.unit(5)`, `systemd.service(5)`, `systemd.timer(5)`, `crontab(5)`, `sysctl.conf(5)` |
| Users and Groups | `limits.conf(5)`, `useradd(8)`, `chage(1)`, `sssd.conf(5)` |

Open each once before the exam so you know where its useful parts are.

## Worked example

Task: "Run `/usr/local/bin/report.sh` as root every 15 minutes."

```bash
man 5 crontab        # then type /step and press Enter
crontab -e
crontab -l
```

The search lands on the text about step values: `*/15` in the minute field means every 15 minutes. The line you add with `crontab -e` is `*/15 * * * * /usr/local/bin/report.sh`, and `crontab -l` shows it is saved. You found it without leaving the terminal.

## Try it

1. Run `man -f passwd` and note the sections: `1` for the command and `5` for the file (OpenSSL may add `1ssl`).
2. Open `man 5 fstab`, search `/nofail`, and read the definition. Press `q`.
3. Run `apropos "logical volume"`. If it says "nothing appropriate", run `sudo mandb` and try again.
4. Run `ls /usr/share/doc | wc -l` to see how many packages left documents.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- File formats are in section `5`: type `man 5 fstab`, not just `man fstab`, when a command has the same name.
- Jump to EXAMPLES first; copy and adapt.
- Run `sudo mandb` the moment `apropos` finds nothing.
- `nmcli-examples(7)` and the EXAMPLES in `nft(8)` save a lot of typing on networking tasks.
- Check `/usr/share/doc/<package>` for sample configuration files before writing one yourself.

## Key terms

- **Man page section**: a numbered group of pages, such as `1` commands, `5` file formats, `8` admin commands.
- **apropos**: searches man page descriptions by keyword; the same as `man -k`.
- **mandb**: builds the index that `apropos` searches.
- **/usr/share/doc**: where packages install README files, changelogs and examples.
