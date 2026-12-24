# YAML and TOML config files in Python

A deployment script reads its settings from a YAML file. Someone adds `python: 3.10` and `country: NO`, and the script starts installing Python 3.1 and treating Norway as `False`. Nothing crashed, and the values are still wrong. Config files are where many automation bugs begin, so load them safely, know the traps, and check the values before you use them.

## YAML in Python

YAML is everywhere in operations: Kubernetes manifests, CI workflows, Docker Compose files, Ansible playbooks. Python reads it with **PyYAML**, a third-party package (`pip install pyyaml`, or add `pyyaml` to your project).

```python
import yaml
from pathlib import Path

config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
```

- `yaml.safe_load(text)` turns a YAML document into dictionaries, lists, strings, numbers, booleans and `None`.
- `yaml.safe_dump(data, sort_keys=False)` writes YAML back out.
- `yaml.safe_load_all(text)` reads a file with several documents separated by `---`, as Kubernetes files often are, and gives you one result per document.
- An empty file loads as `None`, so write `yaml.safe_load(text) or {}` when you expect a dictionary.

**Always use the safe functions.** Plain `yaml.load` with an unsafe loader can construct arbitrary Python objects from a document, which means a malicious file could run code. `safe_load` only builds plain data.

## The YAML traps

| You write | PyYAML gives you | Why |
|---|---|---|
| `python: 3.10` | `3.1` (a float) | It looks like a number |
| `country: NO` | `False` | YAML 1.1 treats yes/no/on/off as booleans |
| `enabled: on` | `True` | Same rule |
| `mode: 0755` | `493` (an integer) | YAML 1.1 reads a leading 0 as octal |
| a tab for indentation | `ScannerError` | YAML forbids tabs for indentation |

The cure is the same for all of them: **quote values that must stay text**, such as `python: "3.10"` and `country: "NO"`. Indent with spaces only, and read errors from the bottom: PyYAML reports the line and column where parsing failed.

## TOML and tomllib

**TOML** is the format of `pyproject.toml` and many tool settings. It has explicit types, so the YAML traps don't apply: strings are always quoted. The standard library reads it with **`tomllib`** (no install needed); there is no writer in the standard library.

```python
import tomllib

with open("pyproject.toml", "rb") as f:      # tomllib needs binary mode
    project = tomllib.load(f)["project"]
print(project["name"], project["requires-python"])
```

Choose TOML for settings people edit by hand in Python projects, YAML when the surrounding tools already use it, and JSON when another program writes the file.

## A layered config pattern

Most scripts need three sources of settings, with a clear order of priority:

1. **Defaults** in the code, so the script runs with no config at all.
2. **A config file** for the normal settings of an environment.
3. **Environment variables** for overrides at run time, for example in CI.

```python
import os
import yaml
from pathlib import Path

DEFAULTS = {"log_dir": "logs", "levels": ["ERROR", "WARN"], "out_dir": "out"}
REQUIRED = ("log_dir", "out_dir")

def load_config(path: Path) -> dict:
    try:
        from_file = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as err:
        raise SystemExit(f"{path}: invalid YAML: {err}")
    config = DEFAULTS | from_file
    if out := os.environ.get("OUT_DIR"):
        config["out_dir"] = out
    missing = [k for k in REQUIRED if not config.get(k)]
    if missing:
        raise SystemExit(f"{path}: missing settings: {', '.join(missing)}")
    return config
```

The `|` merge lets the file override defaults, the environment overrides both, and the checks at the end **fail early** with one clear line instead of a confusing error three functions later. `SystemExit` with a message prints it and stops the script with exit code 1.

## Try it

1. In a project with PyYAML, load the string `"python: 3.10\ncountry: NO"` with `yaml.safe_load` and print the result. Then quote both values and load it again.
2. Load a two-document string (`"a: 1\n---\nb: 2\n"`) with `safe_load_all` and print both documents.
3. Read your own `pyproject.toml` with `tomllib` and print the project name.
4. Copy `load_config` into a file, create a small `config.yaml`, and run it with and without `OUT_DIR` set.
5. Put a tab at the start of a line in `config.yaml` from the terminal (`sed -i 's/^/\t/' config.yaml`, since editors usually turn Tab into spaces in YAML files) and read the error. Then remove it.
6. Clean up: delete the files you created.

## Common mistakes

- Using `yaml.load` on files you didn't write.
- Leaving version numbers, country codes and yes/no answers unquoted in YAML.
- Opening a TOML file in text mode for `tomllib.load` (it needs `"rb"`).
- Reading settings deep inside the code instead of once, at start-up.
- Letting a missing setting surface as a `KeyError` in the middle of a run.

## Key terms

- **PyYAML**: the common YAML library for Python (`import yaml`).
- **`safe_load`**: parses YAML into plain data only.
- **TOML**: a typed config format; read with the standard library's `tomllib`.
- **Layered config**: defaults, then a file, then environment variables.
- **Fail early**: check settings at start-up and stop with a clear message.
