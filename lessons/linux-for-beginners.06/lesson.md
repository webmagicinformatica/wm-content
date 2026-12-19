# Standard input, output and errors: redirection and pipes

You run a command that prints three hundred lines, and the one error you care about scrolls off the screen. Or you want to keep a list of files for later, but it only ever appears in the terminal. Linux gives every command three channels for text, and the shell lets you connect them wherever you want: to a file, to nowhere, or straight into another command.

## The three streams

Every program you start gets three open channels, called **streams**. Each has a number, the **file descriptor**:

| Number | Name | Default | Used for |
|---|---|---|---|
| 0 | stdin (standard input) | the keyboard | what the command reads |
| 1 | stdout (standard output) | the terminal | normal results |
| 2 | stderr (standard error) | the terminal | error and warning messages |

stdout and stderr both appear on your screen, so they look the same. They are separate on purpose: you can save the results and still see the errors, or throw away the errors and keep the results.

## Redirection: sending a stream to a file

The shell sets up redirections before the command runs. The command itself doesn't know its output is going to a file.

- `>` writes stdout to a file. If the file exists, it is **emptied first**.
- `>>` appends stdout to the end of a file, and creates it if needed.
- `<` reads stdin from a file instead of the keyboard.
- `2>` writes stderr (stream 2) to a file. `2>>` appends.

```bash
ls -l /etc > etc-list.txt        # save the listing
date >> etc-list.txt             # add a line at the end
wc -l < etc-list.txt             # wc reads the file as its input
ls /nosuch-folder 2> errors.txt  # save only the error message
```

Because `>` empties the file before the command even starts, `sort names.txt > names.txt` leaves you with an empty file. Write to a new file instead.

## Both streams, or neither

Sometimes you want everything in one file, for example the full output of a long job.

- `command > all.txt 2>&1` sends stdout to the file, then says "send stream 2 to wherever stream 1 goes now".
- `command &> all.txt` is the bash shortcut for the same thing.
- `/dev/null` is a special file that discards whatever is written to it. `command 2>/dev/null` hides error messages, such as the "Permission denied" lines you get when you search folders you can't read.

**The order of redirections matters.** The shell reads them from left to right. In `ls /etc/hostname /nosuch-folder 2>&1 > all.txt`, stream 2 is pointed at the terminal first (where stream 1 still goes at that moment), and only then is stream 1 moved to the file. The error stays on your screen. Put `2>&1` after the file redirection.

## Pipes: plumbing between commands

A **pipe**, written `|`, connects the stdout of one command to the stdin of the next. Think of plumbing: each command is a fitting, and the text flows from one to the next. Only stdout goes through the pipe; stderr still comes to your screen unless you redirect it.

Four tools make good first fittings:

- `wc -l` counts lines.
- `sort` puts lines in order.
- `uniq -c` collapses repeated lines that are next to each other and counts them, so you almost always `sort` first.
- `head` keeps the first lines (10 by default, or `head -3` for three).

```bash
ls /etc | wc -l                                  # how many entries in /etc
cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -3
```

The second pipeline takes the first field of each line of a web server log (the client address), sorts the addresses so the same ones sit together, counts each one, sorts the counts from largest to smallest and keeps the top three.

## tee: see it and save it

`tee` reads its input, writes it to a file, and also passes it on to stdout. Like a T-shaped pipe fitting, it splits the flow.

```bash
ls /etc | wc -l | tee count.txt
```

You see the number on screen, and `count.txt` holds the same number. `tee -a` appends instead of overwriting.

## Worked example

On a small Ubuntu web server, you want to know how many configuration entries are in `/etc`, keep a record, and log a failed check without filling the screen:

```text
$ ls /etc | wc -l | tee ~/etc-count.txt
168
$ ls /etc/hostname /nosuch-folder > check.txt 2>&1
$ cat check.txt
ls: cannot access '/nosuch-folder': No such file or directory
/etc/hostname
$ ls /etc/hostname /nosuch-folder 2>/dev/null
/etc/hostname
```

Your count will be different: it depends on what is installed. Notice that `check.txt` holds both the error and the normal result, and the last command shows only the result.

## Try it

1. Make a practice folder and go into it:

   ```bash
   mkdir -p ~/streams-practice && cd ~/streams-practice
   ```

2. Save a listing, then append the date, and look at the end of the file:

   ```bash
   ls -l /etc > list.txt
   date >> list.txt
   tail -2 list.txt
   ```

3. Send an error to a file and check that nothing appeared on screen:

   ```bash
   ls /nosuch-folder 2> err.txt
   cat err.txt
   ```

4. Try both orders and compare what you see:

   ```bash
   ls /etc/hostname /nosuch-folder > both.txt 2>&1
   ls /etc/hostname /nosuch-folder 2>&1 > both.txt
   ```

   The first prints nothing; the second prints the error.
5. Count and save at the same time: `ls /etc | wc -l | tee count.txt`.
6. Clean up: `cd ~ && rm -r ~/streams-practice`.

## Common mistakes

- Using `>` when you meant `>>`, and wiping a file you wanted to add to.
- Redirecting into the same file you read from (`sort file > file`), which empties it first.
- Writing `2>&1 > file` and wondering why errors still appear. The file redirection goes first.
- Expecting a pipe to carry error messages. Only stdout flows through `|`.
- Running `uniq -c` on unsorted input and getting the same value counted in several places.

## Key terms

- **Stream**: a channel a program reads from or writes to: stdin, stdout or stderr.
- **File descriptor**: the number of a stream: 0, 1 or 2.
- **Redirection**: sending a stream to or from a file with `>`, `>>`, `<` or `2>`.
- **/dev/null**: a special file that discards everything written to it.
- **Pipe**: `|`, which connects one command's stdout to the next command's stdin.
- **tee**: a command that writes its input to a file and passes it on.
