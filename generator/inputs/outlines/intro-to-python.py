"""The planned outline of Python for Cloud, DevOps and AI (wm-lms CB42-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml
and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/intro-to-python.py

The python.* lessons are a shared family (registry: generator/inputs/python-shared.md), written course-neutral so
later courses (AI, DevOps, cloud developer courses) can reuse them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "intro-to-python"

WHERE = ("a GitHub Codespace on the learner's own private repository `py-lab`, with uv and Python 3.15 installed by "
         "the setup step; a terminal and the editor, nothing to install on the laptop")


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, analogy=""):
    """A new shared python.* library lesson, written course-neutral so other courses can reuse it."""
    return L(title, minutes, after, covers, show, kind="new", ref=ref, analogy=analogy)


def R(ref, title):
    """A shared library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video (whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="0%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = "Commit your work and stop the Codespace when you take a break (it keeps your files); the next lab continues in the same repository."

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: Python for automation",
    "lessons": [
        L("Start here: what Python does in cloud, DevOps and AI work", 5,
          "Explain why Python is the glue language of cloud, DevOps and AI work, and describe the path and the lab setup.",
          ["where Python shows up at work: automation scripts, command-line tools, cloud SDK scripts, serverless functions, CI steps, data wrangling and calling AI model APIs",
           "why Python: readable, a huge standard library, official SDKs for AWS, Azure and Google Cloud, and the first language AI providers ship SDKs for",
           "what you will build: one small toolkit, `opsctl`, that grows from a first script to a tested, packaged command-line tool that reads config, calls web APIs and cloud storage and asks an AI model for help",
           "the path: setup with uv, the language core, files and data formats, robust scripts, command-line tools, HTTP APIs, cloud SDKs, testing and shipping, Python for AI",
           "the labs: your own private GitHub repository opened in a GitHub Codespace; uv installs Python 3.15; no cloud account or card is needed, and the AI lab has an offline mode",
           "how to study: watch, read the notes, type the code yourself, do the lab, take the quiz"],
          "a map of where Python sits between a laptop, a CI pipeline, three clouds and an AI model API; then the course path as ten stops and the opsctl toolkit growing at each stop.",
          analogy="Python is the duct tape and the multitool of operations: rarely the whole machine, almost always what holds the pieces together."),
        N("python.01", "Python today: versions, the interpreter and running code", 6,
          "Explain what the Python interpreter does, pick a supported Python version, and run code in the REPL and as a script.",
          ["Python is an interpreted language: the CPython interpreter compiles source to bytecode and runs it; no separate build step",
           "versions: a new minor version every October; each gets about five years of fixes; Python 3.15 (October 2026) is current, 3.14 and 3.13 are common, 3.10 reached end of life in October 2026; Python 2 is long gone",
           "what changed recently, in one line each: 3.14 template strings (t-strings) and an officially supported free-threaded build; 3.15 UTF-8 as the default text encoding, the `lazy import` keyword and a built-in `frozendict`",
           "three ways to run code: the interactive REPL (`python` with colour, history and multi-line editing), a script (`python hello.py`), a module (`python -m http.server`)",
           "the system Python on Linux and macOS belongs to the operating system: don't install packages into it; use a project environment",
           "reading an error: a traceback lists the calls from oldest to newest; the last line names the exception and the message",
           "`python --version`, `import sys; sys.version`, and where Python looks for imports (`sys.path`)"],
          "a timeline of Python releases with support bars ending at end of life; the source -> bytecode -> interpreter flow; a terminal showing the REPL, a script and a traceback read bottom-up.",
          analogy="The interpreter is a live translator reading your script line by line, rather than a printed translation made in advance."),
        N("python.02", "Projects and dependencies with uv: Python versions, virtual environments and lockfiles", 7,
          "Create a Python project with uv, add and lock dependencies, and run code in the project's virtual environment.",
          ["the problem: different projects need different library versions; installing everything globally breaks things",
           "a virtual environment is a folder (`.venv`) with its own interpreter link and installed packages; `python -m venv` and pip still work and you will meet them everywhere",
           "uv is a fast project and package manager written in Rust: it installs Python versions (`uv python install 3.15`), creates the environment, resolves and installs packages",
           "the workflow: `uv init opsctl` (a src layout with a `main` function and an `opsctl` command), `uv add httpx`, `uv add --dev pytest`, `uv run opsctl`, `uv sync`; `pyproject.toml` lists what you asked for, `uv.lock` pins exactly what was installed, `.python-version` pins the interpreter",
           "commit `pyproject.toml`, `uv.lock` and `.python-version`; never commit `.venv`",
           "one-off tools without polluting the project: `uvx ruff check` and `uv tool install`",
           "pip equivalents: `pip install -r requirements.txt`, `uv pip install`, and `uv export` when another tool needs a requirements file",
           "version specifiers: `>=`, `~=` and exact pins, and why the lockfile, not loose pins, makes builds repeatable"],
          "a laptop with two projects each holding its own .venv box; then a terminal running uv init, uv add, uv run, with pyproject.toml and uv.lock appearing in the file tree.",
          analogy="A virtual environment is a separate toolbox per job: the plumber's spanners never get mixed with the electrician's."),
    ],
    "labs": [
        LAB("Lab: Set up your Python lab in a Codespace and run your first project", 3, 25,
            ["Create a private GitHub repository `py-lab` with a README, and open it in a GitHub Codespace (2-core is enough).",
             "Install uv with the official installer, then install Python 3.15 with uv and check `uv --version` and `uv run python --version`.",
             "Explore the REPL: arithmetic, a string, a list, `help(len)`, and read a deliberate traceback.",
             "Create the project with `uv init --name opsctl --python 3.15`, look at `pyproject.toml`, `.python-version` and `src/opsctl/__init__.py` (current uv creates a src layout with a `main` function and an `opsctl` command), and run it with `uv run opsctl`.",
             "Add a dependency (`uv add rich`) and a dev dependency (`uv add --dev pytest`), inspect `uv.lock`, and make `main` print a coloured line with rich.",
             "Add a `.gitignore` for `.venv` and `__pycache__`, commit and push."],
            "`uv run python --version` prints Python 3.15.x, `uv run opsctl` prints a coloured greeting, and the pushed repository has `pyproject.toml`, `uv.lock` and `.python-version` but no `.venv`.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Where Python is used in cloud, DevOps and AI work",
        "What the interpreter does with a .py file",
        "Which Python versions are current and which reached end of life",
        "The difference between the REPL, a script and python -m",
        "How to read a traceback",
        "Why the system Python should not receive project packages",
        "What a virtual environment is",
        "What pyproject.toml, uv.lock and .python-version each record",
        "uv add versus uv run versus uv sync",
        "Which project files to commit and which to ignore",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "The language core: values, text and control flow",
    "lessons": [
        N("python.03", "Values, variables and types: numbers, strings, booleans and None", 6,
          "Use Python's basic types and variables correctly, convert between them and read simple type hints.",
          ["a variable is a name bound to an object; assignment never copies; names are case-sensitive and snake_case by convention",
           "int (unlimited size), float (binary floating point: 0.1 + 0.2 is not exactly 0.3), arithmetic operators including //, % and **",
           "str for text, bool (True, False), None for 'no value'",
           "dynamic typing: the object has a type, the name does not; `type()` and `isinstance()`",
           "conversions: int('42'), float('2.5'), str(8080), bool rules (empty and zero are falsy); a bad conversion raises ValueError",
           "type hints such as `port: int = 8080` document intent; Python does not enforce them at run time, tools such as mypy check them",
           "constants by convention in UPPER_CASE; `input()` returns text"],
          "boxes labelled with names pointing at value objects; a table of types with example literals; a REPL showing 0.1 + 0.2 and int('abc') failing.",
          analogy="A variable is a luggage tag tied to a suitcase, not the suitcase itself: two tags can hang on the same case."),
        N("python.04", "Working with text: string methods, slicing and f-strings", 6,
          "Clean, split, search and format text such as log lines and command output.",
          ["strings are immutable sequences of characters; indexing and slicing (`s[0]`, `s[-1]`, `s[2:5]`, `s[::-1]`)",
           "everyday methods: strip, lower, upper, startswith, endswith, replace, find, split, splitlines, join, `in` for substring tests",
           "f-strings for formatting: expressions, `{value!r}`, width and alignment, number formats (`{pct:.1%}`, `{n:,}`), and the `=` specifier for quick debugging",
           "multi-line strings with triple quotes; raw strings (r'...') for regular expressions and Windows paths",
           "bytes vs str: data from networks and files is bytes until decoded; UTF-8 is the default encoding (Python 3.15 made it the default everywhere)",
           "t-strings (Python 3.14): like f-strings but produce a Template object so a library can escape values safely, for example for SQL or HTML; know they exist",
           "parsing a log line such as `2026-12-20T10:15:02Z ERROR api-7 timeout after 30s` with split and slicing"],
          "one log line broken into labelled slices and split parts; an f-string with its formatted output; a small table of string methods with before and after.",
          analogy="Slicing is a ruler laid along the text: you name the start mark and the stop mark."),
        N("python.05", "Making decisions and repeating work: if, for, while and match", 7,
          "Write conditions and loops that walk through data, and choose between if/elif and match.",
          ["indentation is the syntax: a block is the lines indented under a colon; four spaces",
           "comparisons and boolean logic: ==, !=, <, in, is None, and, or, not; truthiness",
           "if, elif, else; a conditional expression (`x if cond else y`)",
           "for loops over any iterable: lists, strings, dict items, file lines; range(), enumerate() for an index, zip() for pairs",
           "while loops for 'until something happens' such as polling with a limit; break, continue and the loop else clause",
           "match statements (structural pattern matching) for commands and shaped data: literal cases, `case _`, capture names and dict patterns",
           "avoid infinite loops: always change the condition or cap the attempts"],
          "a flowchart of if/elif/else; a loop over server records with enumerate and zip; a match statement routing commands like 'start', 'stop', 'status'.",
          analogy="A for loop is a conveyor belt bringing each item to you in turn; a while loop is waiting by the door until the parcel arrives."),
    ],
    "labs": [
        LAB("Lab: Parse a server inventory with strings and loops", 3, 25,
            ["Create `data/inventory.txt` from the guide: lines like `web-01 eu-west running 4 16`, a comment line and a blank line.",
             "Write `inventory.py` that reads the lines from a string constant, skips comments and blanks, and splits each line into fields.",
             "Convert CPU and memory to numbers, count servers by state, and print a formatted table with f-strings (aligned columns).",
             "Use `match` on a command typed by the user (`list`, `stopped`, `total`, anything else) to choose what to print.",
             "Handle a bad line on purpose (a non-number) and see the ValueError; skip it with a clear message using a condition.",
             "Commit and push."],
            "`uv run inventory.py` prints an aligned table of servers, counts by state and total CPU and memory, and each `match` command prints the right view.",
            KEEP),
    ],
    "quiz": {"focus": [
        "What assignment does to names and objects",
        "Why 0.1 + 0.2 is not exactly 0.3",
        "Falsy values and truthiness",
        "Converting text to numbers and the error a bad value raises",
        "Slicing and negative indexes",
        "split, strip and join on log lines",
        "f-string formatting specifiers",
        "for with enumerate and zip versus while",
        "What match with case _ does",
        "What type hints do and do not do at run time",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Collections, functions and modules",
    "lessons": [
        N("python.06", "Lists, tuples and sets", 6,
          "Store and process groups of values with lists, tuples and sets, and pick the right one.",
          ["lists are ordered and mutable: append, extend, insert, pop, remove, sort vs sorted, len, slicing, `in`",
           "sorting records with `key=` and `reverse=True`; min, max and sum",
           "tuples are ordered and immutable: fixed records such as (host, port); unpacking `host, port = pair`",
           "sets hold unique values with fast membership: union, intersection, difference, for example 'servers in inventory but not in monitoring'",
           "mutability traps: two names for one list; copying with list() or slicing; never use a mutable default argument",
           "list comprehensions: `[s.upper() for s in names if s]`",
           "choosing: list for an ordered collection you change, tuple for a fixed record, set for uniqueness and fast lookups"],
          "three containers drawn side by side with their properties; a Venn diagram of two server sets; a comprehension expanding into the loop it replaces.",
          analogy="A list is a queue at a counter, a tuple is a sealed envelope, a set is a guest list where every name appears once."),
        N("python.07", "Dictionaries: key-value data, nesting and frozendict", 6,
          "Read, update and build dictionaries, including nested data like parsed JSON, and summarise records with them.",
          ["a dict maps keys to values; keys are unique and hashable; insertion order is kept",
           "access: `d['key']` raises KeyError, `d.get('key', default)` does not; `in` tests keys",
           "update, setdefault, pop, items(), keys(), values(); merging with `|`",
           "dict comprehensions; counting and grouping with collections.Counter and defaultdict",
           "nested data: lists of dicts and dicts of lists, the shape of JSON and YAML; walking them safely with get",
           "frozendict (Python 3.15): an immutable, hashable dict for constants and cache keys; it is not a dict subclass",
           "sorting a dict's items by value for a top-N report"],
          "a dict drawn as labelled drawers; a nested cloud-resource record expanded as a tree; Counter tallying log levels.",
          analogy="A dict is a phone book: you look up the name and get the number straight away, without reading every page."),
        N("python.08", "Functions: parameters, return values, scope and type hints", 7,
          "Write small, reusable functions with clear parameters, defaults, return values and type hints.",
          ["def, parameters, return; a function without return gives None",
           "positional and keyword arguments, defaults, keyword-only parameters after `*`; `*args` and `**kwargs`",
           "the mutable default trap and the `None` default fix",
           "scope: local names, global names, why functions should take inputs and return outputs rather than change globals",
           "docstrings and type hints (`def parse(line: str) -> dict[str, str]:`), `X | None` for optional",
           "small pure functions are easy to test; lambda for tiny key functions",
           "designing a function: one job, a verb name, no surprise side effects"],
          "a function as a box with inputs on the left and a return value on the right; refactoring a 30-line script into three named functions.",
          analogy="A function is a recipe card: the same steps every time, with the ingredients you hand it."),
        N("python.09", "Modules, packages and the standard library", 6,
          "Split code into modules and packages, import them correctly, and find tools in the standard library.",
          ["a module is a .py file; a package is a folder of modules; `import x`, `from x import y`, `import x as z`",
           "`if __name__ == \"__main__\":` lets a file be both a script and an importable module",
           "how imports are found: the script's folder, the environment's site-packages, `sys.path`; why a file named `json.py` breaks `import json`",
           "the src layout (`src/opsctl/`) used by packaged projects",
           "a tour of the standard library for operations: pathlib, json, csv, re, datetime, logging, subprocess, argparse, collections, itertools, tomllib, urllib, concurrent.futures",
           "lazy imports (Python 3.15): `lazy import json` defers loading until first use and speeds up CLI start-up",
           "third-party packages from PyPI come in with uv add; check the project's health and licence first"],
          "a project tree with src/opsctl/ and modules; an import arrow resolving through sys.path; a shelf of standard library modules labelled by job.",
          analogy="The standard library is the toolbox that comes with the house; PyPI is the hardware shop down the road."),
    ],
    "labs": [
        LAB("Lab: Refactor the inventory into functions and a module", 4, 30,
            ["Move the parsing into `src/opsctl/inventory.py`, next to the `__init__.py` uv created, with typed functions `parse_line`, `load_inventory` and `summarise`.",
             "Return records as dicts, and build a summary dict of counts by region and state with Counter and defaultdict.",
             "Use a set to find servers in the inventory but missing from a monitoring list, and a sorted list for the top three by memory.",
             "Call the functions from `main()` in `src/opsctl/__init__.py`, importing them with `from opsctl.inventory import ...`, and try `python -m` with an `if __name__ == \"__main__\":` block in `inventory.py`.",
             "Show the import trap: create a file named `json.py`, watch `import json` break, and delete it.",
             "Commit and push."],
            "`uv run opsctl` prints counts by region and state, the unmonitored servers and the top three by memory, using functions imported from `opsctl.inventory`.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Choosing between list, tuple and set",
        "sort versus sorted and the key argument",
        "Two names for the same list",
        "d['k'] versus d.get('k')",
        "Counter and defaultdict for grouping",
        "What frozendict is and is not",
        "Keyword-only parameters, *args and **kwargs",
        "The mutable default argument trap",
        "What if __name__ == '__main__' does",
        "Why a local file can shadow a standard library module",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Files and data formats: JSON, YAML, CSV and logs",
    "lessons": [
        N("python.10", "Files and paths with pathlib", 6,
          "Read and write text files safely and work with paths that run on Linux, macOS and Windows.",
          ["pathlib.Path: building paths with `/`, `.name`, `.suffix`, `.parent`, `.exists()`, `.mkdir(parents=True, exist_ok=True)`",
           "reading and writing: `read_text`, `write_text`, and `open()` in a `with` block so the file is always closed",
           "encodings: pass `encoding=\"utf-8\"` explicitly; UTF-8 is the default from Python 3.15 but older versions follow the locale",
           "processing large files line by line instead of reading everything into memory",
           "finding files: `glob('*.log')`, `rglob`, `iterdir`",
           "safe writes: write to a temporary file then rename, so a crash never leaves a half-written config",
           "binary files: 'rb' and 'wb' and bytes"],
          "a path object being joined and split into name, stem, suffix and parent; a with-block opening and auto-closing a file; a big log streamed line by line.",
          analogy="A with block is a library loan desk: you borrow the file and it is checked back in automatically, even if you trip on the way."),
        N("python.11", "JSON in Python: load, dump and handle bad data", 6,
          "Turn JSON from files and APIs into Python data and back, and deal with invalid or unexpected JSON.",
          ["JSON maps to Python: object -> dict, array -> list, string, number, true/false -> True/False, null -> None",
           "`json.loads` and `json.dumps` for strings, `json.load` and `json.dump` for files; `indent=2` and `sort_keys=True` for readable output",
           "invalid JSON raises json.JSONDecodeError with a line and column",
           "what JSON can't hold: datetimes, sets and custom objects; `default=str` or convert first",
           "reading API-shaped data: nested dicts and lists, optional keys with get",
           "JSON Lines (one JSON object per line) for logs and large exports",
           "a quick check from the shell: `python -m json.tool file.json`"],
          "a JSON document and the Python dict it becomes, arrows linking each type; a decode error pointing at line and column; JSON Lines streaming.",
          analogy="JSON is the common shipping label every system can read; Python unpacks it into its own shelves."),
        N("python.12", "YAML and TOML config files in Python", 6,
          "Load YAML and TOML configuration safely, apply defaults and validate the values a script needs.",
          ["YAML in operations: Kubernetes manifests, CI workflows, Ansible, Compose; PyYAML's `yaml.safe_load` and `yaml.safe_dump`",
           "never use `yaml.load` without a safe loader on untrusted input: it can build arbitrary objects",
           "YAML traps: tabs, indentation, the unquoted `no` and `on` booleans in YAML 1.1, numbers that look like versions (3.10 becomes 3.1)",
           "multiple documents in one file: `safe_load_all`",
           "TOML: the format of pyproject.toml; the standard library `tomllib` reads it (no writer)",
           "a config pattern: defaults dict, merged with the file, overridden by environment variables, then checked for required keys",
           "fail early with a clear message when config is wrong"],
          "the same settings shown as YAML, TOML and JSON side by side; the 3.10 -> 3.1 trap; a layered config diagram: defaults, file, environment.",
          analogy="Layered config is like clothes: a base layer of defaults, a jumper from the file, a raincoat from the environment on top."),
        N("python.13", "CSV and regular expressions for logs and reports", 6,
          "Read and write CSV reports and pull fields out of log lines with regular expressions.",
          ["the csv module: `csv.DictReader` and `csv.DictWriter` with `newline=''`; quoting and commas inside fields",
           "regular expressions with re: `re.search`, `re.findall`, `re.finditer`, `re.compile`; raw strings",
           "groups and named groups `(?P<level>ERROR|WARN)`; `match.group('level')` and `groupdict()`",
           "Python 3.15 adds `re.prefixmatch` as a clearer name for `re.match` (which only matches at the start)",
           "keep patterns simple and anchored; test them on real lines; prefer split when the format is fixed",
           "a worked example: count errors per service from a log and write a CSV summary",
           "dates in logs: `datetime.fromisoformat` and timezone-aware UTC times"],
          "a log line with a regex overlaid and named groups highlighted; the dict it produces; a CSV report opening as a table.",
          analogy="A regular expression is a stencil laid over text: only the shapes that fit show through."),
    ],
    "labs": [
        LAB("Lab: A config-driven log analyser that writes JSON and CSV", 4, 35,
            ["Add PyYAML with `uv add pyyaml`, and create `config.yaml` (log folder, levels to report, output folder) and sample logs from the guide.",
             "Load the config with `yaml.safe_load`, merge it over defaults, override the output folder from an environment variable and fail clearly on a missing key.",
             "Find the log files with pathlib, read them line by line with an explicit UTF-8 encoding and parse each line with a compiled regex with named groups.",
             "Count entries by level and by service with Counter, skipping lines that don't match and counting them as unparsed.",
             "Write `report.json` with indent and `report.csv` with DictWriter into the output folder, creating it if needed.",
             "Break the YAML on purpose (a tab), read the error, fix it; commit and push."],
            "`uv run analyse.py` writes `out/report.json` and `out/report.csv` with counts by level and service and an unparsed count, and a broken config gives one clear error line.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Building and inspecting paths with pathlib",
        "Why to use a with block and an explicit encoding",
        "Reading big files line by line",
        "How JSON types map to Python types",
        "json.load versus json.loads and the decode error",
        "Why yaml.safe_load and not yaml.load",
        "YAML traps such as tabs, 'no' and 3.10",
        "Reading pyproject.toml with tomllib",
        "csv.DictWriter and newline=''",
        "Named groups in a regular expression",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Robust scripts: errors, logging, config and commands",
    "lessons": [
        N("python.14", "Exceptions: handling errors and failing clearly", 6,
          "Catch the errors you can handle, let the rest fail loudly, and return the right exit code from a script.",
          ["exceptions are objects; a traceback shows where one was raised",
           "try, except SpecificError, else, finally; catch narrowly, never a bare `except:`",
           "raise your own: `raise ValueError(...)`, custom exception classes for your tool, `raise ... from err` to keep the cause",
           "exception groups and `except*` (Python 3.11) for many failures at once, in brief",
           "cleanup with finally and with-blocks",
           "exit codes: `sys.exit(0)` for success, non-zero for failure; uncaught exceptions exit with 1; a short error message to stderr for expected failures, the full traceback for bugs",
           "where to handle: low-level code raises, the top level of the script decides what the user sees"],
          "a try/except/else/finally flow diagram; an exception bubbling up three calls to a top-level handler that prints one line and exits 2.",
          analogy="Exceptions are fire alarms: you handle the ones in rooms you know how to deal with and let the rest reach the fire brigade."),
        N("python.15", "Logging instead of print: levels, handlers and structured logs", 6,
          "Add logging to a script with sensible levels and formats, and produce JSON logs a platform can search.",
          ["why logging: levels, timestamps, where output goes, turning detail up without editing code",
           "levels DEBUG, INFO, WARNING, ERROR, CRITICAL; `logging.basicConfig(level=..., format=...)` once at start-up",
           "per-module loggers with `logging.getLogger(__name__)`; `logger.exception()` inside except blocks adds the traceback",
           "log to stderr, keep stdout for the program's real output so it can be piped",
           "structured (JSON) logs: one JSON object per line with fields such as level, message and request id, which cloud log services index",
           "lazy formatting `logger.info(\"saved %s\", path)` and never log secrets",
           "setting the level from a `--verbose` flag or an environment variable"],
          "the same events printed with print and with logging at different levels; a JSON log line flowing into a cloud log search.",
          analogy="print is shouting across the office; logging is the ship's log: timestamped, graded by importance and kept."),
        N("python.16", "Configuration and secrets: environment variables and .env files", 5,
          "Read settings and secrets from the environment safely and keep them out of code and Git.",
          ["the twelve-factor idea: config that changes between environments lives in the environment",
           "`os.environ['X']` (KeyError if missing) vs `os.environ.get('X', default)`; converting strings to int and bool",
           "`.env` files for local development with python-dotenv, listed in .gitignore",
           "secrets never in code, never in Git, never printed or logged; in production they come from a secret manager or the platform (AWS Secrets Manager, Azure Key Vault, Google Secret Manager, CI secrets)",
           "prefer keyless cloud access where possible: roles, managed identities, workload identity federation instead of long-lived keys",
           "validate settings at start-up and fail with a clear message",
           "GitHub secret scanning and push protection as a safety net"],
          "settings flowing from a .env file locally and from a secret manager in the cloud into the same os.environ reads; a red cross over a key in source code.",
          analogy="Code is the recipe you publish; secrets are the key to the restaurant, kept on the manager's keyring, never printed in the recipe."),
        N("python.17", "Running commands from Python: subprocess done safely", 6,
          "Run other programs from Python, capture their output and exit codes, and avoid the shell-injection trap.",
          ["`subprocess.run([...], capture_output=True, text=True, check=True, timeout=30)`",
           "pass the command as a list; avoid `shell=True` with any outside input (shell injection); shlex.split and shlex.quote",
           "return codes, CalledProcessError and TimeoutExpired",
           "parse output, preferring machine formats (`--output json`, `-o json`) over scraping text",
           "when not to shell out: shutil for copy, move and disk usage; pathlib for files; an SDK instead of a CLI when you need many calls",
           "environment and working directory for a child process (`env=`, `cwd=`)",
           "Python vs bash: bash for short glue, Python when logic, data or error handling grows"],
          "Python calling `git` and `df` as child processes with stdout, stderr and exit code arrows coming back; a shell-injection example crossed out next to the list form.",
          analogy="subprocess is hiring a contractor: give a precise work order, set a deadline and read the report they hand back."),
    ],
    "labs": [
        LAB("Lab: A health-check script with logging, config and safe commands", 4, 35,
            ["Create `src/opsctl/health.py` that reads thresholds (disk percent, required commands) from environment variables with defaults, loaded from a `.env` file with python-dotenv.",
             "Check disk usage with shutil, check that commands such as git and curl exist with shutil.which, and run `git --version` with subprocess.run as a list with a timeout.",
             "Raise a custom `CheckFailed` exception for failed checks and handle it at the top level: one line to stderr and exit code 2.",
             "Add logging with a level from `LOG_LEVEL`, then switch to JSON log lines with a small formatter.",
             "Prove the shell-injection risk with a harmless echo example, then fix it with the list form.",
             "Keep `.env` out of Git with `.gitignore`; commit and push."],
            "`uv run python -m opsctl.health` exits 0 with INFO logs when checks pass, exits 2 with one clear error line when a threshold is set impossibly low, and `.env` is not in the repository.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Catching specific exceptions versus a bare except",
        "What else and finally do in a try statement",
        "raise from and custom exceptions",
        "Exit codes and sys.exit",
        "Logging levels and logger.exception",
        "Why logs go to stderr and output to stdout",
        "os.environ[...] versus os.environ.get",
        "Where secrets belong and where they must never go",
        "Why subprocess.run takes a list and avoids shell=True",
        "check=True, capture_output and timeout",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Command-line tools",
    "lessons": [
        N("python.18", "Command-line tools with argparse: arguments, options and subcommands", 6,
          "Turn a script into a command-line tool with arguments, options, help text and subcommands using the standard library.",
          ["sys.argv vs a parser; argparse.ArgumentParser, positional arguments, options with defaults, type=int, choices, store_true flags",
           "automatic --help and usage errors with exit code 2; Python 3.15 suggests the right option name on a typo",
           "subcommands with add_subparsers, like `git commit` and `kubectl get`",
           "reading from stdin and writing to stdout so the tool works in pipes; `-` for stdin",
           "conventions: quiet by default, --verbose, --output json for machines, non-zero exit on failure",
           "a main() function that returns an exit code: `raise SystemExit(main())`"],
          "a terminal showing `opsctl --help`, a subcommand, a typo with a suggestion and a pipe into jq; the parser tree with subcommands.",
          analogy="argparse is the receptionist: it checks every visitor has the right paperwork before they reach your office."),
        N("python.19", "Typer, entry points and installing your tool", 6,
          "Build a CLI with Typer from type hints, expose it as a command through pyproject.toml, and install it with uv.",
          ["Typer builds the parser from function signatures and type hints; options with `typer.Option`, help from docstrings",
           "Rich output: tables and colours, and when to switch them off (NO_COLOR, piped output)",
           "`[project.scripts] opsctl = \"opsctl.cli:app\"` makes an `opsctl` command",
           "uv run opsctl inside the project; `uv tool install .` or `uv tool install git+https://...` puts it on PATH for the user",
           "argparse or Typer: no dependency vs less code; Click underneath Typer",
           "testing a CLI with Typer's CliRunner (more in testing)",
           "version flag and exit codes"],
          "a function signature turning into --help output; the pyproject scripts entry wiring the command name to a function; uv tool install placing opsctl on PATH.",
          analogy="An entry point is a doorbell wired to a specific room: press `opsctl` and the right function answers."),
    ],
    "labs": [
        LAB("Lab: Build the opsctl command-line tool", 2, 35,
            ["Add Typer with `uv add typer`, create `src/opsctl/cli.py` with an app and subcommands `inventory`, `logs` and `health` that call the code from earlier labs.",
             "Give each option a type, default and help text; add `--output table|json` and a `--version` flag.",
             "Wire the entry point in `pyproject.toml` under `[project.scripts]`, sync, and run `uv run opsctl --help`.",
             "Pipe `opsctl inventory --output json` into `python -m json.tool`, and check exit codes with `echo $?` after a failing health check.",
             "Install the tool for your user with `uv tool install --editable .` and run `opsctl` from any folder.",
             "Write the same `inventory` command once with argparse in a scratch file to compare; commit and push."],
            "`opsctl --help` lists three subcommands, `opsctl inventory --output json` prints valid JSON, a failing check exits non-zero, and `opsctl` runs from outside the project folder.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Positional arguments versus options",
        "store_true flags and choices",
        "Subcommands",
        "Exit code 2 for usage errors",
        "Writing output that works in a pipe",
        "How Typer uses type hints",
        "What [project.scripts] does",
        "uv run versus uv tool install",
        "When to switch colour off",
        "argparse versus Typer trade-offs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Web APIs and data in Python",
    "lessons": [
        N("python.20", "Calling HTTP APIs with httpx and requests", 7,
          "Call a REST API from Python with headers, query parameters, JSON bodies, timeouts and proper error handling.",
          ["HTTP in one minute: method, URL, headers, body; status codes 2xx, 4xx, 5xx; JSON bodies",
           "requests (the long-time standard) and httpx (similar API, HTTP/2, async support); both widely used",
           "`httpx.get(url, params=..., headers=..., timeout=10)`; `r.status_code`, `r.json()`, `r.raise_for_status()`",
           "POST with `json=`; authentication with a bearer token header read from the environment",
           "always set a timeout; reuse a Client for many calls (connection pooling, base_url, default headers)",
           "errors to handle: timeouts, connection errors, HTTPStatusError; don't retry a 4xx",
           "a worked example with the GitHub REST API"],
          "a request and response drawn as envelopes with method, URL, headers and body; a status code map; code calling the GitHub API with a Client.",
          analogy="An API call is ordering at a counter: you ask in a fixed format and get a ticket number back saying whether it worked."),
        N("python.21", "Pagination, rate limits and retries with backoff", 6,
          "Collect every page of results from an API, respect rate limits, and retry temporary failures safely.",
          ["pagination styles: page numbers, cursors and Link headers; loop until there is no next page; a generator that yields items",
           "rate limits: 429 Too Many Requests, Retry-After and rate-limit headers; slow down rather than hammer",
           "retry only what is temporary: timeouts, 429, 502, 503, 504; never a 400 or 401",
           "exponential backoff with jitter and a cap on attempts; the tenacity library or a small loop",
           "idempotency: retrying a GET is safe, retrying a POST can create duplicates; idempotency keys",
           "the same ideas inside cloud SDKs, which already retry for you (configurable)"],
          "a client walking pages with a next cursor; a timeline of retries with growing, jittered gaps; a 429 with Retry-After.",
          analogy="Backoff is knocking on a busy door: wait a little, then a little longer, instead of hammering on it."),
        N("python.22", "Modelling data with dataclasses and Pydantic", 6,
          "Turn loose dicts into typed records, and validate API responses and config with Pydantic.",
          ["why: dicts with typos in keys fail late; a model fails early with a clear message",
           "dataclasses from the standard library: `@dataclass`, fields with defaults, frozen=True, asdict",
           "Pydantic v2: `BaseModel`, type conversion and validation, `model_validate` for dicts and `model_validate_json`, ValidationError listing every problem",
           "optional fields, defaults, `Field` constraints, nested models, aliases for API field names",
           "`model_dump()` and `model_dump_json()` for output; JSON Schema with `model_json_schema()` (used again for AI structured output)",
           "pydantic-settings for settings from the environment, in brief",
           "choosing: dataclass for internal records, Pydantic at the edges where data comes in"],
          "a messy JSON payload passing through a Pydantic model and coming out as a typed object, with a ValidationError listing two bad fields.",
          analogy="A model is a customs check at the border: data is inspected once on the way in, so nothing suspicious wanders the country."),
        N("python.23", "Doing many things at once: threads, asyncio and when it helps", 7,
          "Speed up I/O-bound work such as many API calls with a thread pool or asyncio, and know when concurrency won't help.",
          ["I/O-bound (waiting on networks and disks) vs CPU-bound (computing) work",
           "concurrent.futures.ThreadPoolExecutor with map for a quick win on many HTTP calls",
           "asyncio: async def, await, `asyncio.run`, `asyncio.gather`, httpx.AsyncClient; one event loop, no threads",
           "limiting concurrency with a Semaphore so you don't trip rate limits",
           "the GIL and the free-threaded build (officially supported since 3.14) in brief; multiprocessing or ProcessPoolExecutor for CPU-bound work",
           "measuring with time.perf_counter before and after",
           "don't add concurrency to code that runs once a day in two seconds"],
          "a timeline of 20 sequential API calls next to 20 overlapping calls; an event loop switching between waiting tasks; a semaphore as a turnstile.",
          analogy="A good waiter doesn't stand at one table while the kitchen cooks: they take other orders and come back when the food is ready."),
    ],
    "labs": [
        LAB("Lab: A GitHub API client with pagination, retries and models", 3, 35,
            ["Add httpx and Pydantic; create `src/opsctl/github.py` with an httpx Client using a base URL, a timeout and the Codespace's `GITHUB_TOKEN` as a bearer token.",
             "Fetch the public repositories of an organisation from the guide, following the Link header page by page in a generator.",
             "Validate each repository with a Pydantic model (name, stars, language, archived, pushed_at) and print a table of the ten most starred.",
             "Add retries with exponential backoff and jitter for timeouts and 429/5xx responses, and stop immediately on 4xx.",
             "Read the rate-limit headers and print the remaining requests.",
             "Add an `opsctl repos ORG` subcommand; commit and push."],
            "`opsctl repos ORG` prints the top repositories from every page, invalid records are reported by Pydantic rather than crashing later, and the remaining rate limit is shown.",
            KEEP),
        LAB("Lab: Fetch many URLs at once with threads and asyncio", 4, 25,
            ["Write `bench.py` that checks the status of 20 URLs from the guide one by one with httpx and times it with perf_counter.",
             "Repeat with a ThreadPoolExecutor of 10 workers and compare the time.",
             "Repeat with asyncio, httpx.AsyncClient and asyncio.gather, limited by a Semaphore of 5.",
             "Make one URL time out on purpose and handle the error so the other results still print.",
             "Add an `opsctl check-urls FILE` subcommand using the async version; commit and push."],
            "The script prints three timings with the concurrent versions clearly faster than sequential, and one failing URL is reported without stopping the others.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Status code classes and raise_for_status",
        "Why every request needs a timeout",
        "Reusing a Client",
        "Following pagination until the last page",
        "Which failures to retry and which not to",
        "Exponential backoff with jitter",
        "Idempotency and retrying POST requests",
        "dataclass versus Pydantic model",
        "What a ValidationError tells you",
        "I/O-bound versus CPU-bound work and the right tool for each",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Cloud SDKs: AWS, Azure and Google Cloud from Python",
    "lessons": [
        N("python.24", "AWS from Python with boto3: sessions, clients, paginators and errors", 7,
          "Call AWS services from Python with boto3, using the credential chain, paginators, waiters and proper error handling.",
          ["boto3 is the AWS SDK for Python, built on botocore; clients map one-to-one to service API operations",
           "credentials come from the default credential provider chain: environment, shared config and SSO profiles, then the role of the compute it runs on; never put keys in code",
           "Session, region and profile: `boto3.Session(profile_name=..., region_name=...)`",
           "paginators for list calls (`get_paginator('list_objects_v2')`) and waiters (`bucket_exists`)",
           "errors: botocore.exceptions.ClientError and `e.response['Error']['Code']` such as NoSuchKey or AccessDenied",
           "retries and timeouts via botocore Config (standard and adaptive retry modes)",
           "testing without an account: moto, which fakes AWS APIs in memory or as a local server",
           "S3 example: create a bucket, upload a report, list it, generate a presigned URL"],
          "a Python script calling S3 through boto3 with the credential chain drawn as a ladder (environment, profile, role); a paginator stitching pages together; a ClientError being caught.",
          analogy="The credential chain is a set of keys tried in order at the door: the first one that fits is used."),
        R("az-dev.01", "Azure SDKs for Python: client libraries, DefaultAzureCredential and retries"),
        N("python.25", "Google Cloud client libraries for Python: Application Default Credentials and Cloud Storage", 6,
          "Use the Google Cloud client libraries from Python with Application Default Credentials, and work with Cloud Storage.",
          ["idiomatic client libraries per service, for example google-cloud-storage, installed from PyPI",
           "Application Default Credentials (ADC): `gcloud auth application-default login` locally, the attached service account on Google Cloud, workload identity federation elsewhere; avoid service account key files",
           "the project comes from the environment or is passed explicitly",
           "Cloud Storage: `storage.Client()`, buckets, blobs, `upload_from_filename`, `download_as_text`, `list_blobs` with automatic pagination",
           "errors from google.api_core.exceptions such as NotFound and Forbidden; built-in retries",
           "signed URLs for temporary access",
           "the same pattern across Google Cloud libraries: client, resource, method, iterator"],
          "ADC drawn as a lookup order (environment variable, gcloud login, attached service account); a client uploading a blob and listing a bucket.",
          analogy="ADC is a valet who already knows which car is yours, whether you are at home, at the office or in the cloud."),
        N("python.26", "One task on three clouds: portable cloud scripts and keyless access", 6,
          "Design a script that does the same job on AWS, Azure and Google Cloud, with keyless credentials and safe testing.",
          ["the same job, three SDKs: put an object, list objects, read it back with boto3, azure-storage-blob and google-cloud-storage",
           "naming differences: bucket vs container vs bucket; key vs blob name; region vs location",
           "an interface (a Protocol or small abstract class) with one implementation per cloud, chosen by config",
           "keyless access everywhere: IAM roles, managed identities and service accounts on the platform; OIDC workload identity federation from CI such as GitHub Actions",
           "safety: dry-run flags, tags and naming, cost awareness, cleaning up what a script creates",
           "testing: fakes and emulators (moto for AWS, Azurite for Azure Storage) and mocks for the rest; a real-account smoke test only when needed",
           "when a CLI or infrastructure-as-code tool is the better choice than a Python script"],
          "three cloud logos with the same three operations mapped across; a Storage interface with three implementations plugged in; a GitHub Actions job exchanging an OIDC token for cloud access with no stored key.",
          analogy="A universal travel adaptor: one plug in your hand, a different socket in each country."),
    ],
    "labs": [
        LAB("Lab: Amazon S3 with boto3 against a local fake AWS", 1, 35,
            ["Add boto3 and `moto[server]` as dev tooling, start the moto server on port 5000 in a second terminal, and point boto3 at it with `endpoint_url` and dummy credentials from environment variables.",
             "Create a bucket, upload the log report from the earlier lab with a content type and metadata, and read it back.",
             "Upload 1,200 small objects in a loop, then list them all with a paginator and count them.",
             "Handle a missing key with ClientError and the NoSuchKey code; set a botocore Config with standard retries and timeouts.",
             "Generate a presigned URL and download the object with httpx.",
             "Add `opsctl upload FILE --bucket NAME` that uses the same code; note how it would run unchanged against real AWS with a profile or role. Commit and push."],
            "The paginator counts all 1,200 objects, a missing key prints a clear NoSuchKey message, the presigned URL download matches the original file, and no real AWS account was used.",
            "Stop the moto server with Ctrl+C: everything it stored disappears. " + KEEP),
        LAB("Lab: One storage interface for three clouds, tested without accounts", 4, 35,
            ["Define a `Storage` Protocol with `put`, `get` and `list` methods in `src/opsctl/storage.py`.",
             "Implement `S3Storage` with boto3, `AzureBlobStorage` with azure-storage-blob and `GcsStorage` with google-cloud-storage, each taking its client in the constructor.",
             "Choose the implementation from config (`provider: aws|azure|gcp`) with a small factory function.",
             "Test `S3Storage` against moto's in-memory mock with pytest, and the Azure and Google Cloud classes with `unittest.mock` stand-in clients that record calls.",
             "Add `opsctl upload --provider` and read the provider from config; commit and push."],
            "`uv run pytest` passes tests for all three implementations, and the upload command works against moto with `--provider aws`, with no cloud account used.",
            KEEP),
    ],
    "quiz": {"focus": [
        "boto3 clients and the credential provider chain",
        "Paginators and waiters",
        "Reading the error code from a ClientError",
        "DefaultAzureCredential and why it avoids keys",
        "Application Default Credentials lookup order",
        "Iterating Cloud Storage blobs and NotFound errors",
        "Bucket, container and blob naming across clouds",
        "Workload identity federation from CI",
        "Testing cloud code with moto, emulators and mocks",
        "When a CLI or IaC tool beats a Python script",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Testing, quality and shipping",
    "lessons": [
        R("core-python.08", "Testing with pytest"),
        N("python.27", "Testing code that talks to APIs and clouds: fixtures, mocks and fakes", 6,
          "Test code that calls HTTP APIs, cloud SDKs and commands without touching the network.",
          ["why: tests must be fast, repeatable and free; real APIs are slow, flaky and cost money",
           "fixtures and conftest.py for shared setup; `tmp_path` and `monkeypatch` for files and environment variables",
           "unittest.mock: `patch`, `Mock`, `return_value`, `side_effect` for errors, asserting calls",
           "HTTP: httpx.MockTransport (or respx) to return canned responses, including 429 and 500 to test retries",
           "cloud: moto's `mock_aws` for boto3; Azure and Google clients injected as parameters so tests pass a fake",
           "design for testing: pass clients in (dependency injection) instead of creating them deep inside functions",
           "a few real integration tests, marked and run separately, for what mocks can't prove"],
          "a test pyramid with many unit tests using fakes and a few integration tests; a function receiving a real client in production and a fake in tests.",
          analogy="A flight simulator: pilots practise engine failures safely on the ground before they ever meet one in the air."),
        N("python.28", "Code quality: Ruff, type checking and pre-commit", 6,
          "Keep Python code clean and consistent with Ruff and a type checker, enforced automatically before every commit.",
          ["Ruff: a very fast linter and formatter (replaces flake8, isort and Black for most projects); `ruff check --fix` and `ruff format`",
           "configure in pyproject.toml under [tool.ruff]: line length, rule sets such as E, F, I, B, UP",
           "type checking with mypy or a newer checker such as pyright: catches None errors and wrong types before run time; start lenient, tighten over time",
           "pre-commit hooks run the checks on every commit; the same commands run in CI",
           "readability rules that matter more than style: names, small functions, no dead code",
           "security linting: Ruff's bandit-derived S rules; dependency audit with pip-audit",
           "keep tool versions pinned so checks don't change under you"],
          "a messy file going through ruff format and ruff check --fix; mypy flagging a possible None; a commit blocked by a pre-commit hook.",
          analogy="A linter is a spell checker for code; a type checker is a proofreader who also checks the facts add up."),
        N("python.29", "Packaging and sharing Python code: pyproject.toml, wheels and versions", 6,
          "Package a Python project as a wheel, version it and share it with colleagues or through a package index.",
          ["pyproject.toml is the one file: [project] metadata, dependencies, scripts, and [build-system]",
           "source distributions and wheels; `uv build` writes both to dist/",
           "versioning with semantic versions (MAJOR.MINOR.PATCH) and a changelog",
           "sharing options: install from Git, a private index (AWS CodeArtifact, Azure Artifacts, Google Artifact Registry, GitHub Packages for containers) or PyPI with trusted publishing (no API tokens)",
           "`uv publish` and twine",
           "pin applications with a lockfile; give libraries looser ranges",
           "supply-chain hygiene: check what you install, typosquatting, hashes in the lockfile"],
          "pyproject.toml annotated section by section; uv build producing a .whl and a .tar.gz; arrows from dist/ to a private index and to a colleague's uv tool install.",
          analogy="A wheel is a flat-pack kit with instructions: anyone can assemble it the same way without the factory."),
        N("python.30", "Python in containers and CI: Dockerfiles with uv and GitHub Actions", 7,
          "Run a Python tool in a small container image and test it on every push with GitHub Actions.",
          ["a Dockerfile for a Python app with uv: a slim Python base, copy pyproject.toml and uv.lock first, `uv sync --locked --no-dev`, then the code, for good layer caching",
           "multi-stage builds, a non-root user, `PYTHONUNBUFFERED=1`, and `.dockerignore` for `.venv`",
           "GitHub Actions for Python: actions/checkout, astral-sh/setup-uv, `uv sync --locked`, ruff, mypy and pytest steps",
           "a matrix to test several Python versions (for example 3.13, 3.14 and 3.15)",
           "caching the uv cache between runs",
           "cloud access from CI with OIDC instead of stored keys",
           "serverless as another target: AWS Lambda, Azure Functions and Cloud Run functions all run Python"],
          "a Dockerfile annotated layer by layer with a cache hit; a GitHub Actions run with a three-version matrix turning green.",
          analogy="CI is a quality inspector at the factory gate who checks every box the same way, every time."),
    ],
    "labs": [
        LAB("Lab: Test opsctl with fixtures and mocks, then add Ruff and mypy", 3, 40,
            ["Write pytest tests for the inventory parser with parametrize and for the log analyser with `tmp_path` and `monkeypatch` for its environment variables.",
             "Test the GitHub client with httpx.MockTransport: a two-page response, a 429 then 200 to prove the retry, and a 404 that must not retry.",
             "Test the CLI with Typer's CliRunner, checking output and exit codes.",
             "Add Ruff with rules E, F, I, B and UP in pyproject.toml, run `ruff format` and `ruff check --fix`, and fix what remains.",
             "Add mypy, fix the type errors it reports in the src package, and add both to a pre-commit config.",
             "Commit and push."],
            "`uv run pytest` passes with no network access, `uv run ruff check` and `uv run mypy src` report no problems, and a commit with a lint error is blocked by pre-commit.",
            KEEP),
        LAB("Lab: Ship opsctl: wheel, container image and a CI pipeline", 5, 35,
            ["Set the version, description and scripts in pyproject.toml and build a wheel with `uv build`; install the wheel into a fresh environment with `uv tool install dist/*.whl` and run it.",
             "Write a multi-stage Dockerfile with uv and a non-root user, plus a `.dockerignore`, build the image and run `opsctl --help` in it.",
             "Add `.github/workflows/ci.yml` with setup-uv, `uv sync --locked`, Ruff, mypy and pytest on Python 3.13, 3.14 and 3.15.",
             "Push and watch the workflow run; break a test on purpose, see the red run, fix it.",
             "Tag `v0.1.0` and record it in a CHANGELOG."],
            "The wheel installs and runs, the container prints the help text as a non-root user, and the CI workflow is green on all three Python versions.",
            KEEP),
    ],
    "quiz": {"focus": [
        "pytest discovery and parametrize",
        "monkeypatch and tmp_path fixtures",
        "Mock return_value versus side_effect",
        "Faking HTTP with MockTransport",
        "Dependency injection for testable cloud code",
        "What Ruff replaces and its two commands",
        "What a type checker catches",
        "What uv build produces",
        "Dockerfile layer order with uv.lock",
        "A GitHub Actions matrix across Python versions",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Python for AI: calling models safely",
    "lessons": [
        R("core-ai.03", "Tokens and context windows"),
        N("python.31", "Calling AI model APIs from Python: Anthropic and OpenAI SDKs", 7,
          "Send a prompt to a hosted AI model from Python with an official SDK, read the reply and the token usage, and handle errors and costs.",
          ["hosted model APIs: Anthropic (Claude), OpenAI, and the same models through cloud platforms (Amazon Bedrock, Microsoft Foundry, Google Vertex AI)",
           "the official Python SDKs: `anthropic` and `openai`; the key from an environment variable (ANTHROPIC_API_KEY, OPENAI_API_KEY), never in code",
           "the request: model ID, a system prompt, a list of messages, max tokens; the response: content, stop reason, token usage",
           "model IDs change: read them from config and check the provider's current model list",
           "streaming responses for long answers",
           "errors and limits: rate limits (429), overloaded errors, timeouts; the SDKs retry some errors automatically and let you set max_retries and timeout",
           "cost: you pay per input and output token; set max tokens, log usage, start with a smaller model",
           "never send secrets or personal data you are not allowed to share"],
          "a Python script sending messages to a model API and getting back text plus a usage block; a cost meter driven by input and output tokens.",
          analogy="An AI API is a very fast expert on the phone, billed by the word, so you plan your questions and keep the call short."),
        N("python.32", "Structured output and tool calling from Python", 7,
          "Get reliable JSON from a model with a schema, validate it with Pydantic, and let a model call your Python functions as tools.",
          ["why free text breaks automation: you need fields, not prose",
           "structured output: give the model a JSON Schema (for example from a Pydantic model) so the reply matches it; both major SDKs support schemas and Pydantic models directly",
           "always validate the reply with Pydantic and handle failures",
           "tool calling: describe a function (name, description, input schema); the model replies with a tool call; your code runs the function and sends the result back; repeat until a final answer",
           "keep tools narrow and safe: read-only first, confirm before actions that change things, never pass model output to a shell",
           "the loop in code: a while loop with a maximum number of turns",
           "the Model Context Protocol (MCP) packages tools for many AI apps; the Python MCP SDK builds a server in a few lines"],
          "a Pydantic model turning into a JSON Schema and back into a validated object; the tool-calling loop drawn as a circle between model, your code and a function.",
          analogy="Structured output is a form with boxes instead of a blank page; tool calling is the model asking you to fetch a file from the cabinet it can't reach."),
        R("core-ai-risk.02", "Prompt injection explained"),
        N("python.33", "AI in automation: costs, caching, testing and human review", 6,
          "Build AI steps into scripts and pipelines that stay cheap, predictable and safe.",
          ["good fits: summarising logs and incidents, drafting messages, classifying tickets, extracting fields; poor fits: anything that must be exactly right without checking",
           "keep prompts and model IDs in config, version them, and log inputs, outputs, tokens and latency (without secrets)",
           "cost control: smaller models first, max tokens, caching repeated answers, provider prompt caching and batch APIs for bulk work",
           "testing: mock the client in unit tests; a small evaluation set of real examples with expected results, run when prompts or models change",
           "temperature and determinism: the same input can give different outputs",
           "humans in the loop: AI suggests, a person approves anything that changes production",
           "a fallback path when the API is down or the reply fails validation"],
          "a pipeline with an AI step in the middle: input -> redaction -> model -> validation -> human approval -> action, with a cache and a cost meter at the side.",
          analogy="Treat the model like a talented new intern: fast and helpful, but their work is checked before it goes out."),
        L("Wrap-up: your Python toolkit and where to go next", 5,
          "Review what the toolkit can do, plan a portfolio project, and choose the next course for your goal.",
          ["recap of opsctl: inventory, logs, health, repos, check-urls, upload to three clouds, AI triage, tested, packaged, containerised, CI",
           "a checklist for any new automation script: config and secrets, logging, errors and exit codes, timeouts and retries, tests, lint, packaging",
           "turn it into a portfolio project: README, screenshots, CI badge",
           "next steps by goal: cloud (AWS, Azure, Google Cloud associate courses), DevOps (CI/CD, Docker, Kubernetes, Terraform), AI (LLMOps, AI coding assistants, generative AI on the clouds)",
           "keep current: Python's yearly October release, the What's New pages and your tools' changelogs"],
          "the opsctl command tree with every subcommand lit up; a checklist; three paths branching to cloud, DevOps and AI.",
          analogy="You have built a good toolbox; the next jobs decide which tools you sharpen."),
    ],
    "labs": [
        LAB("Lab: AI-assisted log triage with structured output and an offline mode", 3, 40,
            ["Add the anthropic or openai SDK; read the provider, model ID and API key from environment variables, with a `--fake` mode that needs no key.",
             "Define a Pydantic model `Triage` (severity, likely cause, affected services, next steps) and send the log report from the earlier lab with a system prompt asking for that structure.",
             "Validate the reply with Pydantic, print it as a table, and log input and output token counts.",
             "Redact anything that looks like a secret or an email before sending, and cap max tokens.",
             "Add an `opsctl triage REPORT` subcommand; write a unit test that injects a fake client returning a fixed reply, and one that returns invalid JSON to check the error path.",
             "Optional: run once with your own API key (a few cents at most), then commit and push."],
            "`opsctl triage out/report.json --fake` prints a validated triage table, the tests pass without network access, and no API key is stored in the repository.",
            "If you created an API key for this lab, delete it in the provider's console or set a low spending limit. " + KEEP),
    ],
    "quiz": {"focus": [
        "What tokens and context windows mean for cost and limits",
        "Where the SDK reads the API key from",
        "The parts of a messages request and response",
        "Why model IDs belong in config",
        "Handling 429 and overloaded errors",
        "Structured output with a schema and Pydantic validation",
        "The tool-calling loop",
        "Prompt injection risks in automation",
        "Caching, batching and smaller models to control cost",
        "Keeping a human in the loop",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Python for Cloud, DevOps and AI",
    "subtitle": "Practical Python 3.15 for automation: scripts, data formats, HTTP APIs, cloud SDKs, testing, packaging and AI model APIs, with hands-on labs",
    "level": "beginner",
    "project": ("opsctl, a small operations toolkit in the learner's own GitHub repository and Codespace, grown lab by "
                "lab: an inventory parser, a config-driven log analyser, a health check with logging and safe commands, "
                "a Typer command-line tool, a GitHub API client with pagination, retries and Pydantic models, concurrent "
                "URL checks, Amazon S3 with boto3 against a local fake AWS, one storage interface for three clouds, tests "
                "with mocks, Ruff and mypy, a wheel, a container image and a CI pipeline, and AI log triage with "
                "structured output."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Python is the glue of cloud, DevOps and AI work: automation scripts, command-line tools, cloud SDK "
            "scripts, CI steps and calls to AI models. <strong>Python for Cloud, DevOps and AI</strong> teaches practical, "
            "current Python (3.15, December 2026) from your first line to a tested, packaged tool: projects with uv, the "
            "language core, files, JSON, YAML, CSV and regular expressions, errors and logging, environment variables and "
            "secrets, subprocess, command-line tools with argparse and Typer, HTTP APIs with httpx, pagination and "
            "retries, Pydantic, asyncio, the AWS, Azure and Google Cloud SDKs, pytest and mocks, Ruff, packaging, "
            "Docker and GitHub Actions, and the Anthropic and OpenAI SDKs with structured output and tool calling.</p>"
            "<p>Each section has short video lessons, a 10-question quiz with explained answers and guided labs. In the "
            "labs you build one toolkit, opsctl, in a GitHub Codespace: no cloud account and no card needed (the cloud "
            "labs use a local fake AWS and mocks, and the AI lab has an offline mode).</p>"
        ),
        "highlights": [
            "Current Python 3.15 with uv: projects, lockfiles and Python versions done the modern way",
            "13 hands-on labs that grow one real tool, opsctl, in a GitHub Codespace",
            "JSON, YAML, CSV, regular expressions, logging, config and secrets for real automation",
            "HTTP APIs with httpx: pagination, retries with backoff, Pydantic models and asyncio",
            "boto3, the Azure SDK and Google Cloud client libraries with keyless credentials",
            "pytest with mocks, Ruff, mypy, a wheel, a container image and a GitHub Actions pipeline",
            "Calling AI models from Python: structured output, tool calling, cost and safety",
        ],
        "who_this_is_for": [
            "Cloud, DevOps and platform engineers who want to automate with Python instead of long shell scripts",
            "System administrators and support engineers moving into cloud and DevOps roles",
            "Developers and students who want practical Python for cloud SDKs and AI model APIs",
        ],
        "prerequisites": [
            "Basic computer skills and a little command-line use (cd, ls, running a command); no programming experience needed",
            "A free GitHub account; the labs run in a GitHub Codespace within the free monthly allowance",
            "Optional: an AI provider API key for one optional step; every lab works without it",
        ],
        "learning_outcomes": [
            "Set up Python projects with uv, virtual environments and lockfiles",
            "Write clear Python with the core types, control flow, collections, functions and modules",
            "Read and write files, JSON, YAML, TOML and CSV, and parse logs with regular expressions",
            "Build robust scripts with exceptions, logging, environment-based config and safe subprocess calls",
            "Create command-line tools with argparse and Typer and install them with uv",
            "Call HTTP APIs with timeouts, pagination, retries, Pydantic models and concurrency",
            "Automate AWS, Azure and Google Cloud with their Python SDKs and keyless credentials",
            "Test with pytest and mocks, lint and type-check, package, containerise and run CI, and call AI models safely",
        ],
        "seo_title": "Python for Cloud, DevOps and AI: Practical Python 3.15 Course",
        "seo_description": "Learn practical Python for automation: uv, JSON and YAML, CLIs, HTTP APIs, boto3, Azure and Google Cloud SDKs, pytest, CI and AI model APIs, with 13 labs.",
        "tools": ["Python", "uv", "pytest", "Ruff", "Pydantic", "httpx", "Typer", "boto3", "Azure SDK", "Google Cloud", "Docker", "GitHub Actions", "GitHub Codespaces", "Anthropic", "OpenAI"],
    },
    "sections": S,
    "notes": [
        "Beginner course, vendor-neutral, for cloud, DevOps and AI work. Explain each term the first time it appears. Name products and libraries as examples, never as endorsements. Don't invent version numbers, dates, prices or limits beyond the facts below.",
        "Facts checked on 24 Dec 2026 (python.org, PyPI): Python 3.15 released 9 Oct 2026 (3.15.3 current in December 2026); 3.14 (Oct 2025) and 3.13 maintained; 3.10 reached end of life in October 2026; a new minor version every October with about five years of support (PEP 602/2026 schedule). 3.15: UTF-8 is the default encoding (PEP 686; PYTHONUTF8=0 restores the old behaviour), `lazy import` keyword (PEP 810, module scope only), built-in frozendict (PEP 814, not a dict subclass), built-in sentinel (PEP 661), the profiling package (PEP 799; profile module deprecated), argparse suggest_on_error on by default, re.prefixmatch as a clearer name for re.match, unpacking in comprehensions (PEP 798). 3.14: template strings (t-strings, PEP 750), deferred evaluation of annotations (PEP 649/749), free-threaded build officially supported (PEP 779), compression.zstd, coloured REPL. Tools on PyPI in December 2026: uv 0.14, pip 26.3, pytest 9.2, Ruff 0.17, mypy 2.5, boto3 1.45, moto 5.2, azure-identity 1.27, azure-storage-blob 12.31, google-cloud-storage 3.18, httpx 0.29, requests 2.34, Pydantic 2.14, Typer 0.29, PyYAML 6.0, anthropic 2.25, openai 3.76 (most need Python 3.10 or later). Don't quote these versions in narration except Python's own; say 'current' instead.",
        "Labs: the learner's own private repository `py-lab` opened in a GitHub Codespace (2-core; personal accounts get a monthly free Codespaces allowance; check the current billing docs). Lab 01-1 installs uv with the official installer and Python 3.15 with `uv python install 3.15`, and creates the `opsctl` project (`uv init --name opsctl --python 3.15`, which uv creates as a src layout `src/opsctl/__init__.py` with an `opsctl` command). Each lab continues the same project. No cloud account or card is needed: AWS labs use moto (in-memory `mock_aws` for tests, `moto_server` on port 5000 with `endpoint_url` and dummy credentials for the S3 lab), Azure and Google Cloud classes are tested with injected fake clients, the GitHub API lab uses the Codespace's built-in GITHUB_TOKEN, and the AI lab has a `--fake` mode with an optional real call using the learner's own key.",
        "Shared python.* lessons are library lessons (registry generator/inputs/python-shared.md) for several courses: write them course-neutral (no course name, no 'in this course', no 'in the lab', no opsctl; 'next' only by topic). Reused lessons (az-dev.01, core-python.08, core-ai.03, core-ai-risk.02) keep their videos. Two lessons are course-only: the start-here lesson and the wrap-up.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
