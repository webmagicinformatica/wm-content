# Lab: A config-driven log analyser that writes JSON and CSV

**Goal:** build `analyse.py`, a script that reads its settings from `config.yaml`, finds log files with pathlib, parses each line with a regular expression, counts entries by level and by service, and writes a JSON report and a CSV report. A broken config, or a missing setting, stops it with one clear line instead of a traceback.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. It uses your free Codespaces allowance only; no cloud account is needed.

## Before you start

- You finished the earlier labs: `py-lab` holds the `opsctl` uv project.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Add PyYAML and the sample data

1. Add the YAML library to the project:

   ```bash
   uv add pyyaml
   ```

   uv adds `pyyaml` to `pyproject.toml` and `uv.lock`, and installs it.

2. Create two sample log files. Copy the whole block into the terminal:

   ```bash
   mkdir -p logs
   cat > logs/api.log <<'EOF'
   2026-12-20T02:00:01 INFO api request served in 120 ms
   2026-12-20T02:00:03 WARNING api slow response 2300 ms
   2026-12-20T02:00:05 ERROR api upstream returned 502
   2026-12-20T02:00:09 INFO api request served in 98 ms
   EOF
   cat > logs/worker.log <<'EOF'
   2026-12-20T02:00:02 INFO worker job 17 started
   2026-12-20T02:00:04 ERROR worker job 17 failed: timeout
   this line is not in the expected format
   2026-12-20T02:00:07 DEBUG worker heartbeat
   2026-12-20T02:00:08 INFO worker job 18 started
   EOF
   ```

   Each good line holds a timestamp, a level, a service name and a message. One line in `worker.log` doesn't follow the format, on purpose.

3. Create the config file:

   ```bash
   cat > config.yaml <<'EOF'
   log_dir: logs
   levels: [WARNING, ERROR]
   output_dir: out
   EOF
   ```

   `log_dir` says where the logs are, `levels` which levels to report on, and `output_dir` where the reports go.

## Write the analyser

4. In the editor, create `analyse.py` in the repository root with this content:

   ```python
   """Count log entries by level and service, driven by config.yaml."""
   import csv
   import json
   import os
   import re
   import sys
   from collections import Counter
   from pathlib import Path

   import yaml

   DEFAULTS = {"levels": ["ERROR"], "output_dir": "out"}
   LINE = re.compile(r"^(?P<time>\S+) (?P<level>[A-Z]+) (?P<service>[\w-]+) (?P<message>.*)$")


   def load_config(path: Path) -> dict:
       try:
           with path.open(encoding="utf-8") as f:
               loaded = yaml.safe_load(f) or {}
       except FileNotFoundError:
           sys.exit(f"config file not found: {path}")
       except yaml.YAMLError as err:
           mark = getattr(err, "problem_mark", None)
           where = f" line {mark.line + 1}" if mark else ""
           problem = getattr(err, "problem", None) or "not valid YAML"
           sys.exit(f"{path}{where}: {problem}")
       config = DEFAULTS | loaded
       config["output_dir"] = os.environ.get("OUTPUT_DIR", config["output_dir"])
       for key in ("log_dir", "levels", "output_dir"):
           if not config.get(key):
               sys.exit(f"config file {path} is missing '{key}'")
       return config


   def analyse(log_dir: Path) -> tuple[Counter, Counter, int]:
       levels: Counter = Counter()
       services: Counter = Counter()
       unparsed = 0
       for log_file in sorted(log_dir.glob("*.log")):
           with log_file.open(encoding="utf-8") as f:
               for line in f:
                   m = LINE.match(line.rstrip("\n"))
                   if m is None:
                       unparsed += 1
                       continue
                   levels[m["level"]] += 1
                   services[m["service"]] += 1
       return levels, services, unparsed


   def main() -> None:
       config = load_config(Path("config.yaml"))
       levels, services, unparsed = analyse(Path(config["log_dir"]))

       out = Path(config["output_dir"])
       out.mkdir(parents=True, exist_ok=True)

       report = {
           "levels": dict(levels),
           "services": dict(services),
           "reported": {lvl: levels.get(lvl, 0) for lvl in config["levels"]},
           "unparsed": unparsed,
       }
       (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

       with (out / "report.csv").open("w", newline="", encoding="utf-8") as f:
           writer = csv.DictWriter(f, fieldnames=["kind", "name", "count"])
           writer.writeheader()
           for name, count in sorted(levels.items()):
               writer.writerow({"kind": "level", "name": name, "count": count})
           for name, count in sorted(services.items()):
               writer.writerow({"kind": "service", "name": name, "count": count})

       for lvl, count in report["reported"].items():
           print(f"{lvl:<8} {count:>3}")
       print(f"unparsed {unparsed:>3}")
       print(f"wrote {out / 'report.json'} and {out / 'report.csv'}")


   if __name__ == "__main__":
       main()
   ```

   How it works:

   - **Config.** `yaml.safe_load` reads the file into plain Python data. `DEFAULTS | loaded` merges the file over the defaults, so a value in the file wins. The `OUTPUT_DIR` environment variable, if set, overrides the output folder. `log_dir` has no default, so the script stops with one line if it's missing.
   - **One-line errors.** A YAML syntax error carries a `problem` and a `problem_mark` with the line number, so the script can say exactly what is wrong and where, then exit with status 1 through `sys.exit`.
   - **Finding files.** `log_dir.glob("*.log")` finds the log files, and `sorted` gives a stable order.
   - **Reading.** Each file is opened in a `with` block with an explicit UTF-8 encoding and read one line at a time, so even a huge log uses little memory.
   - **Parsing.** `LINE` is compiled once. Its named groups, such as `(?P<level>[A-Z]+)`, let the code read `m["level"]` and `m["service"]`. A line that doesn't match is counted as unparsed.
   - **Writing.** `out.mkdir(parents=True, exist_ok=True)` creates the folder if needed. `json.dumps(..., indent=2)` makes the JSON readable, and `csv.DictWriter` writes rows from dictionaries. The CSV file is opened with `newline=""`, as the csv module requires.

## Run it

5. Run the analyser:

   ```bash
   uv run analyse.py
   ```

   You see:

   ```text
   WARNING    1
   ERROR      2
   unparsed   1
   wrote out/report.json and out/report.csv
   ```

6. Read the reports:

   ```bash
   cat out/report.json
   cat out/report.csv
   ```

   `report.json` holds `levels` (INFO 4, WARNING 1, ERROR 2, DEBUG 1), `services` (api 4, worker 4), the `reported` levels from the config, and `"unparsed": 1`. `report.csv` starts with the header `kind,name,count`, then one row per level and per service, such as `level,ERROR,2`.

7. Override the output folder for one run with an environment variable:

   ```bash
   OUTPUT_DIR=reports uv run analyse.py
   rm -rf reports
   ```

   The last line now says `wrote reports/report.json and reports/report.csv`.

## Break the config on purpose

8. Put a **tab** at the start of the `output_dir` line. Do it from the terminal: the editor turns the Tab key into spaces in YAML files.

   ```bash
   sed -i 's/^output_dir/\t&/' config.yaml
   uv run analyse.py
   ```

   You see one line: `config.yaml line 3: found character '\t' that cannot start any token`. YAML allows spaces for indentation, never tabs. Remove the tab with `sed -i 's/^\t//' config.yaml`.

9. Now delete the `log_dir: logs` line, save and run the script again. You see `config file config.yaml is missing 'log_dir'`. Put the line back, save, and run `uv run analyse.py` once more to check it works.

## Commit and push

10. The reports are generated, so keep them out of Git, then commit:

    ```bash
    echo 'out/' >> .gitignore
    git add .gitignore analyse.py config.yaml logs pyproject.toml uv.lock
    git commit -m "Add the config-driven log analyser"
    git push
    ```

## Check your work

- `uv run analyse.py` writes `out/report.json` and `out/report.csv`, with counts by level and by service and `"unparsed": 1`.
- A tab in `config.yaml`, or a missing `log_dir`, stops the script with one clear error line and no traceback.
- Your repository on github.com has `analyse.py`, `config.yaml` and the `logs` folder, but no `out` folder.

## Clean up

The `out` folder is ignored by Git, so it can stay or you can delete it with `rm -rf out`. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**); the next lab continues in the same repository.
