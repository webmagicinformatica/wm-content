# Python today: versions, the interpreter and running code

A colleague hands you a script called `cleanup.py` and says "just run it". You type `python cleanup.py`, and one of three things happens: it works, it prints a long red error, or your machine says it has never heard of `python`. Knowing what the interpreter is, which version you have and how to read its errors turns all three outcomes into something you can handle.

## What the interpreter does

Python is an **interpreted** language. You don't compile a program into an executable before you run it. Instead, a program called the **interpreter** reads your source file and runs it.

The standard interpreter is **CPython**, the one you download from python.org and the one most operating systems ship. When you run a file, CPython:

1. Reads the source text (`.py`).
2. Compiles it into **bytecode**, a compact set of instructions for Python's virtual machine. You sometimes see this cached in `__pycache__` folders.
3. Runs the bytecode, line by line, in the same process.

There is no separate build step for you to manage, which is why Python is so quick to try ideas in.

## Versions and support

Python releases a new **minor version** (3.13, 3.14, 3.15) every October. Each version receives bug fixes and then security fixes for about five years, and then reaches **end of life**: no more fixes of any kind.

| Version | Released | Status in December 2026 |
|---|---|---|
| 3.15 | October 2026 | Current, recommended for new projects |
| 3.14 | October 2025 | Supported, widely used |
| 3.13 | October 2024 | Supported |
| 3.10 | October 2021 | End of life since October 2026 |
| 2.7 | 2010 | End of life since 2020: never use it for new work |

A few recent changes worth knowing by name:

- **Python 3.14** added **template strings** (t-strings), which look like f-strings but let a library process the values safely, and made the **free-threaded build** (Python without the global interpreter lock) officially supported.
- **Python 3.15** made **UTF-8 the default text encoding** on every platform, added the **`lazy import`** keyword so modules load only when first used, and added a built-in immutable dictionary, **`frozendict`**.

Check the version you are running with `python --version`, or inside Python with `import sys` and `sys.version`. On some Linux and macOS systems the command is `python3` rather than `python`.

## Three ways to run code

| Way | Command | Good for |
|---|---|---|
| The REPL | `python` | Trying a line or two, exploring an object, quick sums |
| A script | `python report.py` | Real work you will run again |
| A module | `python -m http.server` | Running a tool that ships as a module |

The **REPL** (read, evaluate, print, loop) is the interactive prompt, shown as `>>>`. Type an expression and it prints the result. Recent versions colour the prompt and tracebacks, keep your history and let you edit multi-line blocks. Type `exit` or press Ctrl+D (Ctrl+Z then Enter on Windows) to leave.

A **script** is a text file of Python code. Python runs it from top to bottom.

The `-m` option runs a module by its import name, such as `python -m http.server 8000` for a quick web server in the current folder, or `python -m pip --version`.

## Leave the system Python alone

Many Linux distributions and macOS include a Python that the operating system's own tools depend on. Installing packages into it can break those tools, and modern distributions block it with an "externally managed environment" error. Give each project its own environment instead, and install the Python versions you need with a tool made for it.

## Reading a traceback

When something goes wrong, Python prints a **traceback**: the chain of calls that led to the error.

```text
Traceback (most recent call last):
  File "report.py", line 9, in <module>
    main()
  File "report.py", line 6, in main
    total = count_lines("missing.log")
  File "report.py", line 2, in count_lines
    with open(path, encoding="utf-8") as f:
FileNotFoundError: [Errno 2] No such file or directory: 'missing.log'
```

Read it from the **bottom up**:

- The **last line** names the exception type (`FileNotFoundError`) and the message.
- The line above it shows where it happened (`report.py`, line 2, in `count_lines`).
- Lines further up show who called that code, ending with the start of the program at the top.

## Where Python finds imports

When you write `import something`, Python searches the folders listed in `sys.path`: first the folder of the script you ran, then the standard library, then the installed packages of the current environment. This is why the environment you run in decides which packages are available.

## Try it

1. Open a terminal and run `python3 --version` (or `python --version`). Note the version.
2. Start the REPL with `python3`. Type `2 ** 10`, then `"devops".upper()`, then `import sys` and `sys.version`.
3. Still in the REPL, type `int("abc")` and read the last line of the traceback. Leave with `exit`.
4. Create a file `hello.py` containing `print("Hello from a script")` and run `python3 hello.py`.
5. Run `python3 -m http.server 8000`, open the address it prints, then stop it with Ctrl+C.
6. Clean up: delete `hello.py`.

## Common mistakes

- Installing packages into the operating system's Python with `sudo pip install`. Use a project environment.
- Reading a traceback from the top and getting lost. Start at the last line.
- Assuming `python` and `python3` are the same program on every machine. Check with `--version`.
- Starting a new project on a version that has reached end of life, such as 3.10.

## Key terms

- **Interpreter**: the program that runs Python code; CPython is the standard one.
- **Bytecode**: the compiled instructions the interpreter runs, cached in `__pycache__`.
- **REPL**: the interactive prompt (`>>>`) for trying code line by line.
- **End of life**: the date after which a version gets no fixes at all.
- **Traceback**: the report of the calls that led to an error, read from the bottom up.
- **`sys.path`**: the list of folders Python searches for imports.
