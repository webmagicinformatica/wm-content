# Editing files in the terminal: nano and vim basics

Your web server needs one setting changed in a config file. You are connected over SSH, so there is no mouse, no window and no Save button. What you have is a terminal. Almost every server has at least one text editor that runs inside the terminal, and knowing two of them, nano and vim, means you can fix a file on any Linux machine you meet.

## Why a terminal editor

On Linux, nearly all configuration is plain text: web server settings, user accounts, scheduled jobs, network files. Changing a server usually means editing one of these files. You could copy the file to your laptop, edit it and copy it back, but that is slow and easy to get wrong. A terminal editor lets you change the file where it lives.

- **nano** is small and friendly. Its shortcuts are always shown at the bottom of the screen.
- **vim** (an improved version of the older `vi`) is installed on almost every system, even very small ones. It is fast once you know it, but it works differently from the editors you are used to.

## nano: everything on screen

Open a file with `nano app.conf`. If the file does not exist, nano opens an empty buffer and creates the file when you save. You can start typing straight away, and the arrow keys move the cursor.

The bottom two lines are the shortcut bar. `^` means the Ctrl key, so `^O` is Ctrl+O. (`M-` means the Alt key.)

| Keys | What it does |
|---|---|
| Ctrl+O | Write Out: save. nano shows the file name; press Enter to confirm |
| Ctrl+X | Exit. If there are unsaved changes, nano asks: Y to save, N to discard |
| Ctrl+W | Where Is: search for text; Enter to jump to it |
| Ctrl+K | Cut the current line |
| Ctrl+U | Paste the line you cut |
| Ctrl+G | Help |

That is enough for most server edits: open, change, Ctrl+O, Enter, Ctrl+X.

## vim: modes

vim is a **modal** editor: the same key does different things depending on the mode you are in. Think of a camera with two dials: one setting to move around and give commands, another to type. Most confusion with vim comes from typing while in the wrong mode.

| Mode | What keys do | How you get there | What the bottom line shows |
|---|---|---|---|
| Normal | Move and run commands; letters are commands, not text | vim starts here; press Esc from any mode | Nothing special |
| Insert | Type text as usual | Press `i` in normal mode | `-- INSERT --` |
| Command line | Type a command such as save or quit | Press `:` in normal mode | `:` and what you type |

When in doubt, press **Esc**. It always brings you back to normal mode, and pressing it twice does no harm.

## vim essentials

| Keys (normal mode) | What it does |
|---|---|
| `i` | Insert mode, typing before the cursor |
| `Esc` | Back to normal mode |
| `:w` then Enter | Write (save) the file |
| `:q` then Enter | Quit; refused if there are unsaved changes |
| `:wq` then Enter | Save and quit (`:x` does the same) |
| `:q!` then Enter | Quit and throw away all unsaved changes |
| `dd` | Delete (cut) the current line |
| `u` | Undo the last change; press again to undo more |
| `/word` then Enter | Search forward for `word`; `n` jumps to the next match |
| Arrow keys, or `h` `j` `k` `l` | Move the cursor |

If you try `:q` with unsaved changes, vim refuses with the message `E37: No write since last change (add ! to override)`. That is a safety net, not an error you need to fear: choose `:wq` to keep your work or `:q!` to drop it.

## Editing system files

Files under `/etc` belong to root, so as a normal user you can open them but not save them. Two ways to do it properly:

- `sudo nano /etc/hosts` runs the whole editor as root. Simple, but the editor then has root powers for everything it does.
- `sudoedit /etc/hosts` (the same as `sudo -e`) copies the file to a temporary file, opens it in your editor as you, and copies it back as root when you quit. Only the final copy runs as root, which is safer.

If you forget `sudo`, vim warns that the file is read-only, and saving fails with `E45: 'readonly' option is set` or `E212: Can't open file for writing`. Quit with `:q!` and open it again with `sudo` or `sudoedit`.

## Choosing your default editor

Many programs, including `sudoedit`, open the editor named in the `EDITOR` environment variable. Set it in `~/.bashrc` so every new shell gets it:

```bash
echo 'export EDITOR=nano' >> ~/.bashrc
source ~/.bashrc
echo "$EDITOR"
```

The last command prints `nano`. Use `vim` instead if you prefer it.

## Worked example

Asha needs to change `port=80` to `port=8080` in `app.conf` with vim. She types these keys, watching the mode on the bottom line:

```text
vim app.conf         normal mode: the file opens
/80  Enter           normal: the cursor jumps to the "8" of "80"
i                    insert: "-- INSERT --" appears
80                   insert: the line now reads port=8080
Esc                  normal: "-- INSERT --" disappears
:wq  Enter           command line: saved, and vim closes
```

`i` inserts text before the cursor, so typing `80` in front of the old `80` gives `8080`. If she had made a mess, `u` in normal mode would undo it, or `:q!` would leave the file exactly as it was on disk.

## Try it

1. Create a test file: `printf 'name=demo\nport=80\n' > editor-test.conf`
2. Open it with `nano editor-test.conf`, add a line `debug=false`, save with Ctrl+O and Enter, and exit with Ctrl+X.
3. Open it with `vim editor-test.conf`. Type `/80` and Enter, press `i`, type `80`, press Esc, and type `:wq` and Enter.
4. Open it in vim again, press `dd` twice, then type `:q` and Enter. Read the `E37` message, then type `:q!` and Enter.
5. Run `cat editor-test.conf`. You should see three lines, with `port=8080`.
6. Clean up: `rm editor-test.conf`

## Common mistakes

- Typing text in vim's normal mode, where every letter is a command. Press `i` first, and check for `-- INSERT --`.
- Typing `:wq` while still in insert mode, so it lands in the file. Press Esc first.
- Editing a file in `/etc` without `sudo`, making changes, and then being unable to save them.
- Pressing Ctrl+S in nano expecting it to save like a desktop editor. Use Ctrl+O, the shortcut on the bar. (Recent nano versions also accept Ctrl+S, but Ctrl+O works everywhere.)
- Closing the terminal while an editor is open. The changes are lost and vim may leave a `.swp` swap file behind.

## Key terms

- **Terminal editor**: an editor that runs inside the terminal, with no window or mouse.
- **Modal editor**: an editor where keys do different things in different modes, like vim.
- **Normal mode**: vim's mode for moving and giving commands.
- **Insert mode**: vim's mode for typing text.
- **sudoedit**: edits a root-owned file safely by working on a temporary copy.
- **EDITOR**: the environment variable programs read to choose your editor.
