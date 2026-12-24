# Modules, packages and the standard library

Your script has grown to five hundred lines in one file. Finding anything takes a search, two people can't edit it without conflicts, and you would like to reuse the parsing code in a second tool. The answer is to split the code into **modules** and **packages**, and to lean on the large library of tools that ships with Python, so you write less code in the first place.

## Modules and packages

- A **module** is a single `.py` file. The file `inventory.py` is the module `inventory`.
- A **package** is a folder of modules, usually with an `__init__.py` file. The folder `opsutils/` containing `inventory.py` gives the module `opsutils.inventory`.

Three ways to import:

```python
import json                                  # use as json.loads(...)
from pathlib import Path                     # use as Path(...)
from collections import Counter as C         # rename on import
```

Prefer `import module` or importing a few named items. Avoid `from module import *`: it hides where names come from and can silently overwrite your own names.

## A file that is both a script and a module

When Python runs a file directly, it sets the special variable `__name__` to `"__main__"`. When the same file is imported, `__name__` is the module's name. That allows one file to work both ways:

```python
def summarise(records):
    ...

def main() -> None:
    print(summarise(load_records()))

if __name__ == "__main__":
    main()
```

Run it and `main()` runs; import it from another file or a test and nothing runs until you call a function. Every module you write should follow this shape, so importing it never has side effects.

## How Python finds imports

On `import x`, Python searches the folders in `sys.path`, in order: the folder of the script being run (or the current folder in the REPL), then the standard library, then the `site-packages` folder of the active environment where installed packages live. The first match wins.

That order explains a classic puzzle: if you create a file called `json.py` or `logging.py` next to your script, `import json` finds **your** file instead of the standard library, and you get confusing errors about missing attributes. Never name your files after standard library modules or packages you use.

## The src layout

Larger projects put their package inside a `src/` folder:

```text
my-tool/
  pyproject.toml
  src/
    my_tool/
      __init__.py
      inventory.py
      logs.py
  tests/
```

The project is installed into its environment (project managers such as uv do this for you), so code and tests import it as `from my_tool.inventory import summarise`, exactly as users will. The `src` folder stops tests from accidentally importing files from the project root instead of the installed package.

## The standard library for operations work

Python's **standard library** is a large set of modules that ship with every installation: no install step, no extra dependency.

| Job | Module |
|---|---|
| Paths and files | `pathlib`, `shutil` |
| Data formats | `json`, `csv`, `tomllib` |
| Text patterns | `re` |
| Dates and times | `datetime`, `zoneinfo` |
| Logging | `logging` |
| Other programs | `subprocess` |
| Command-line options | `argparse` |
| Counting and grouping | `collections`, `itertools` |
| Simple HTTP | `urllib.request` |
| Doing things in parallel | `concurrent.futures`, `asyncio` |

Before you install a package, check whether the standard library already does the job.

## Lazy imports

Importing many large modules at the top of a command-line tool slows down every start, even `--help`. Python 3.15 added the **`lazy import`** statement: `lazy import json` records the import but only loads the module the first time the name is used. It is allowed only at the top level of a module, and an import that fails is reported at first use rather than at start-up. Use it for heavy modules that only some commands need. The `from` form works too: `lazy from pathlib import Path`.

## Third-party packages

Everything else comes from **PyPI**, the Python Package Index, added with your project tool (for example `uv add httpx`). Before adding one, check that it is actively maintained, widely used, and has a licence your organisation accepts; every dependency is code you trust with your systems.

## Try it

1. Create a folder `modtest` with `helpers.py` containing a function `shout(text)` that returns `text.upper()`, plus the `if __name__ == "__main__":` block that prints `shout("hello")`.
2. Run `python3 helpers.py`, then create `app.py` with `from helpers import shout` and run it. Notice the block in `helpers.py` doesn't run on import.
3. Create an empty `json.py` in the same folder and run `python3 -c "import json; json.dumps({})"`. Read the error, then delete `json.py`.
4. Run `python3 -c "import sys; print(*sys.path, sep='\n')"` to see the search path.
5. Clean up: delete the `modtest` folder.

## Common mistakes

- Naming a file after a standard library module (`json.py`, `email.py`, `logging.py`).
- Code at module level that runs on import, such as API calls or prints.
- `from module import *`.
- Installing a package for something the standard library already does.

## Key terms

- **Module**: one `.py` file you can import.
- **Package**: a folder of modules.
- **`__name__ == "__main__"`**: true only when the file is run directly.
- **`sys.path`**: the folders Python searches for imports, in order.
- **Standard library**: the modules that ship with Python.
- **PyPI**: the public index of third-party Python packages.
