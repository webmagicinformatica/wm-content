# Getting help: man pages, --help and apropos

You need `ls` to sort files by size, but you cannot remember the option. You could search the web, but on a server you may have no browser, and a random web page may describe a different version of the tool. Linux ships its own documentation with the commands, and it is always there, even with no internet. Like the manual in a car's glove box, you only need to know where to look and how to read it.

## Quick help with --help

Most commands print a short summary of their options when you add `--help`:

```bash
ls --help
```

The output lists each option with a one-line description. It is quick to scan, and it describes the exact version installed on your machine. When the list is longer than the screen, scroll back up, or search it with `ls --help | grep size`. (You will learn how `|` works when we look at pipes.)

## The manual: man pages

For the full story, open the command's **man page** (manual page):

```bash
man ls
```

Most man pages follow the same layout:

| Section | What it holds |
|---|---|
| NAME | The command and a one-line description |
| SYNOPSIS | How to type the command |
| DESCRIPTION | What it does, and usually every option |
| EXAMPLES | Ready-made examples (many pages have them, not all) |
| SEE ALSO | Related commands and pages |

The page opens in a **pager**, a program that shows long text one screen at a time. The keys to know:

| Key | Action |
|---|---|
| Space | Next page |
| `b` | Back one page |
| Up and Down arrows | One line at a time |
| `/word` then Enter | Search forward for "word" |
| `n` / `N` | Next / previous match |
| `q` | Quit and return to the prompt |

## Reading a SYNOPSIS

The SYNOPSIS of `ls` looks like this:

```text
ls [OPTION]... [FILE]...
```

- **Square brackets** mean "optional": you can leave that part out.
- **Three dots** mean "can be repeated": you can give several options or several files.
- Words without brackets must be typed.

So `ls` on its own is valid, and so is `ls -l -a notes.txt todo.txt`.

## Manual sections

The manual is split into numbered **sections**. Three matter most to you now:

| Section | Contents | Example |
|---|---|---|
| 1 | User commands | `man 1 passwd`: the command that changes a password |
| 5 | File formats | `man 5 passwd`: the format of the file `/etc/passwd` |
| 8 | System administration commands | `man 8 useradd` |

When a name exists in more than one section, `man passwd` opens the first one it finds. Put the section number in front to choose: `man 5 passwd`. In other text, you will see this written as `passwd(5)`.

## Finding a command by keyword

When you do not know the command name, search the one-line descriptions in the NAME sections with `man -k` or `apropos` (they do the same thing):

```bash
$ man -k "directory contents"
dir (1)              - list directory contents
ls (1)               - list directory contents
vdir (1)             - list directory contents
```

The number in brackets is the section. If `man -k` prints `nothing appropriate` for a common word, the search index may not be built yet; `sudo mandb` builds it.

## What kind of command is it?

Not every command is a separate program. Some, like `cd`, are **built into the shell**, and they have no man page of their own.

```bash
$ type cd
cd is a shell builtin
$ type ls
ls is aliased to `ls --color=auto'
$ which ls
/usr/bin/ls
```

- `type` tells you what the shell will run: a built-in, an alias (a short name for a longer command) or a program file.
- `which` prints the path of a program file. For a built-in like `cd`, it usually prints nothing.
- `help cd` shows the help for a shell built-in. `man cd` often says `No manual entry for cd`.

## Worked example: sort by size

You want `ls` to list the biggest files first.

1. Run `man ls`.
2. Type `/size` and press Enter. The first match is highlighted.
3. Press `n` until you reach `-S     sort by file size, largest first`.
4. Press `q` to quit.
5. Check it quickly with `ls --help | grep -- -S`, then run it:

```bash
ls -lS /etc
```

The biggest files are now at the top.

Some container images remove man pages to save space. On such a system, `man ls` explains that the system has been "minimized"; `--help` still works there.

## Try it

1. Run `date --help` and find the option that prints the time in UTC.
2. Run `man date`. Find the SYNOPSIS, then search with `/EXAMPLES` and read one example. Press `q`.
3. Run `man -k "directory contents"` and read the section numbers.
4. Compare `man 1 passwd` and `man 5 passwd`; quit each with `q`.
5. Run `type cd`, `type ls` and `help cd`.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Searching the web first. The man page matches the version on your machine.
- Getting stuck in a man page. Press `q` to quit.
- Reading square brackets as something to type. They only mark optional parts.
- Opening the wrong page for a name that exists in several sections. Add the section number: `man 5 passwd`.
- Looking for `man cd`. Built-ins are documented with `help cd`.

## Key terms

- **Man page**: the manual page for a command, file format or system call, opened with `man`.
- **SYNOPSIS**: the part of a man page that shows how to type the command.
- **Pager**: a program that shows long text one screen at a time; `q` quits.
- **Manual section**: a numbered part of the manual, such as 1 for commands and 5 for file formats.
- **apropos / man -k**: a search of man page descriptions by keyword.
- **Shell built-in**: a command that is part of the shell itself, such as `cd`; see it with `help`.
