# Files and paths with pathlib

A nightly script reads yesterday's logs, writes a summary, and saves a small state file for the next run. It works on your laptop. On the build server it fails because the folder doesn't exist, on a colleague's Windows machine the paths are wrong, and once a crash in the middle left a half-written state file that broke every run after it. Reading and writing files is easy in Python; doing it safely takes a few habits.

## Paths with pathlib

The standard library module **pathlib** represents paths as objects instead of strings. Join parts with `/`, and the result works on Linux, macOS and Windows:

```python
from pathlib import Path

log_dir = Path("logs")
log_file = log_dir / "app.log"

log_file.name      # 'app.log'
log_file.stem      # 'app'
log_file.suffix    # '.log'
log_file.parent    # Path('logs')
log_file.exists()  # True or False
```

Useful starting points: `Path.cwd()` for the current folder, `Path.home()` for the user's home folder, and `Path(__file__).parent` for the folder of the running script, so files next to your code are found wherever it is started from.

Create folders with `log_dir.mkdir(parents=True, exist_ok=True)`: `parents=True` creates missing parent folders and `exist_ok=True` makes it safe to run twice.

## Reading and writing text

For small files, one call each way:

```python
text = Path("config.txt").read_text(encoding="utf-8")
Path("summary.txt").write_text("3 errors\n", encoding="utf-8")
```

For anything bigger, or when you need more control, open the file in a **`with` block**:

```python
errors = 0
with log_file.open(encoding="utf-8") as f:
    for line in f:
        if " ERROR " in line:
            errors += 1
```

The `with` statement closes the file when the block ends, even if an error happens inside it. Looping over the file object reads **one line at a time**, so a multi-gigabyte log uses almost no memory. Avoid `read()` or `readlines()` on large files: they load everything at once.

Modes: `"r"` read (the default), `"w"` write (replaces the file), `"a"` append, `"x"` create only if the file doesn't exist. Add `"b"` for **binary** files such as images or archives, which you read and write as `bytes` and never give an encoding.

## Always say the encoding

Text files are stored as bytes in some **encoding**. Python 3.15 uses UTF-8 by default on every platform, but older versions use the system's locale, which on some Windows machines is not UTF-8. Passing `encoding="utf-8"` explicitly makes the same script behave identically on every version and machine.

## Finding files

```python
for path in Path("logs").glob("*.log"):        # this folder only
    print(path)

for path in Path("logs").rglob("*.log"):       # and every subfolder
    print(path, path.stat().st_size)
```

`iterdir()` lists everything in a folder, `is_file()` and `is_dir()` tell them apart, and `stat()` gives the size and modification time.

## Safe writes

If a script crashes while writing, it can leave a half-written file behind. For files other runs depend on, such as configs or state, write to a temporary file first, then **replace** the real one in a single step:

```python
def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
```

`replace` swaps the file in one operation on the same file system, so readers see either the old version or the new one, never half of each.

## Copying, moving and deleting

`shutil.copy2(src, dst)` copies a file with its timestamps, `shutil.move` moves it, `path.unlink()` deletes a file, `path.rmdir()` deletes an empty folder and `shutil.rmtree(folder)` deletes a folder and everything in it. Treat `rmtree` with care: double-check the path, and never build it from unchecked input.

## Try it

1. In an empty folder, run Python and create `logs/app.log` with `mkdir(parents=True, exist_ok=True)` and `write_text`, containing three lines, one of them with ` ERROR `.
2. Count the error lines with a `with` block and a loop over the file.
3. List every `.log` file with `rglob` and print its size.
4. Write a small JSON-looking state file with `write_atomic` and read it back.
5. Clean up: delete the folder with `shutil.rmtree` after printing the path you are about to remove.

## Common mistakes

- Building paths with string concatenation and `"/"` or `"\\"`.
- Opening files without `with` and leaking file handles.
- Reading a huge log with `read()`.
- Leaving out `encoding="utf-8"` and getting different results on different machines.
- Using paths relative to wherever the script was started instead of `Path(__file__).parent`.

## Key terms

- **pathlib / `Path`**: the standard library's object for file system paths.
- **`with` block**: a context manager that closes the file automatically.
- **Encoding**: how text is stored as bytes; use UTF-8.
- **Glob**: a file name pattern such as `*.log`.
- **Atomic write**: write to a temporary file, then replace the original in one step.
