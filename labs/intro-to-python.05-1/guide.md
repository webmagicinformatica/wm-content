# Lab: A health-check script with logging, config and safe commands

**Goal:** add `opsctl.health`, a health-check module that reads its thresholds from environment variables (with a local `.env` file for development), checks disk space, required commands and Git, logs what it does at a level you choose, in text or JSON, and exits with status 2 and one clear message when a check fails. You also see command injection happen with a harmless example, and fix it.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. It uses your free Codespaces allowance only; no cloud account is needed.

## Before you start

- You finished the earlier labs: `py-lab` holds the `opsctl` project with `src/opsctl/`.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.
- Check that `.gitignore` contains `.env` (the first lab added it):

  ```bash
  grep -x '.env' .gitignore
  ```

  It prints `.env`. If it prints nothing, run `echo '.env' >> .gitignore`.

## Add python-dotenv and a .env file

1. Add the package that loads `.env` files:

   ```bash
   uv add python-dotenv
   ```

2. Create a `.env` file with the settings for your machine:

   ```bash
   printf 'DISK_MAX_PERCENT=95\nREQUIRED_COMMANDS=git,curl\nLOG_LEVEL=INFO\n' > .env
   cat .env
   ```

   It shows three lines. `.env` holds settings for local development only; on a server, the same names come from real environment variables.

3. Commit an example file that shows the names without your values:

   ```bash
   cp .env .env.example
   ```

   These values are harmless, so the copy is fine here. In a real project, replace anything secret in `.env.example` with a placeholder.

## Write the health checks

4. In the editor, create `src/opsctl/health.py` with this content:

   ```python
   """Health checks for the machine the script runs on."""
   import json
   import logging
   import os
   import shutil
   import subprocess
   import sys

   from dotenv import load_dotenv

   log = logging.getLogger("opsctl.health")


   class CheckFailed(Exception):
       """A health check found a problem."""


   class JsonFormatter(logging.Formatter):
       def format(self, record: logging.LogRecord) -> str:
           entry = {
               "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
               "level": record.levelname,
               "logger": record.name,
               "message": record.getMessage(),
           }
           return json.dumps(entry)


   def setup_logging() -> None:
       handler = logging.StreamHandler()  # standard error
       if os.environ.get("LOG_FORMAT", "text") == "json":
           handler.setFormatter(JsonFormatter())
       else:
           handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
       logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), handlers=[handler])


   def env_int(name: str, default: int) -> int:
       raw = os.environ.get(name)
       if raw is None:
           return default
       try:
           return int(raw)
       except ValueError:
           raise CheckFailed(f"{name} must be a whole number, got {raw!r}")


   def check_disk(path: str, max_percent: int) -> None:
       usage = shutil.disk_usage(path)
       used = round(usage.used / usage.total * 100)
       log.debug("disk %s: %d%% used", path, used)
       if used > max_percent:
           raise CheckFailed(f"disk {path} is {used}% full (limit {max_percent}%)")
       log.info("disk %s is %d%% full, under the %d%% limit", path, used, max_percent)


   def check_commands(names: list[str]) -> None:
       missing = [name for name in names if shutil.which(name) is None]
       if missing:
           raise CheckFailed(f"missing commands: {', '.join(missing)}")
       log.info("commands found: %s", ", ".join(names))


   def check_git() -> None:
       try:
           result = subprocess.run(
               ["git", "--version"], capture_output=True, text=True, check=True, timeout=10
           )
       except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as err:
           raise CheckFailed(f"git --version failed: {err}") from err
       log.info("git works: %s", result.stdout.strip())


   def main() -> None:
       load_dotenv()
       setup_logging()
       try:
           max_percent = env_int("DISK_MAX_PERCENT", 90)
           commands = os.environ.get("REQUIRED_COMMANDS", "git,curl").split(",")
           check_disk("/", max_percent)
           check_commands([c.strip() for c in commands if c.strip()])
           check_git()
       except CheckFailed as err:
           print(f"health check failed: {err}", file=sys.stderr)
           sys.exit(2)
       log.info("all checks passed")


   if __name__ == "__main__":
       main()
   ```

   How it fits together:

   - **Config.** `load_dotenv()` loads `.env` without overwriting variables that are already set, so a real environment variable always wins. `env_int` turns text into a number and raises `CheckFailed` with a clear message for a bad value.
   - **Checks.** `shutil.disk_usage` gives the disk's size and usage. `shutil.which` returns a command's path, or `None` when it isn't installed. `subprocess.run` gets a **list**, captures text output, raises on failure with `check=True` and gives up after 10 seconds.
   - **Errors.** Every check raises the custom `CheckFailed` exception. `main` catches it in one place, writes one line to standard error and exits with status 2. `raise ... from err` keeps the original error attached for debugging.
   - **Logging.** `setup_logging` reads the level from `LOG_LEVEL` and writes to standard error. With `LOG_FORMAT=json`, the `JsonFormatter` writes one JSON object per line.

## Run the checks

5. Run the module:

   ```bash
   uv run python -m opsctl.health
   echo "exit status: $?"
   ```

   You see four INFO lines: the disk usage under the 95% limit, `commands found: git, curl`, the Git version and `all checks passed`, then `exit status: 0`.

6. Make a check fail by setting an impossible limit for one run. The real environment variable wins over `.env`:

   ```bash
   DISK_MAX_PERCENT=1 uv run python -m opsctl.health
   echo "exit status: $?"
   ```

   You see one line, such as `health check failed: disk / is 23% full (limit 1%)`, and `exit status: 2`. The percentage depends on your Codespace.

7. Try two more failures:

   ```bash
   REQUIRED_COMMANDS=git,no-such-tool uv run python -m opsctl.health
   DISK_MAX_PERCENT=lots uv run python -m opsctl.health
   ```

   The first logs the disk check, then prints `health check failed: missing commands: no-such-tool`. The second prints `health check failed: DISK_MAX_PERCENT must be a whole number, got 'lots'`. Both exit with status 2 and show no traceback.

8. Change the logging for one run each:

   ```bash
   LOG_LEVEL=DEBUG uv run python -m opsctl.health
   LOG_FORMAT=json uv run python -m opsctl.health
   ```

   With DEBUG you see an extra line, `disk /: ...% used`. With JSON, each log line is an object such as `{"time": "...", "level": "INFO", "logger": "opsctl.health", "message": "all checks passed"}`.

9. Show that logs and results use different streams. Send standard error to a file:

   ```bash
   uv run python -m opsctl.health 2> health.log
   cat health.log
   rm health.log
   ```

   Nothing appears in the terminal for the first command, because every log line went to standard error, and `cat` shows them in the file.

## See command injection, then fix it

10. Create a small demonstration script. It only uses `echo`, so it is harmless:

    ```bash
    cat > injection_demo.py <<'EOF'
    import subprocess

    name = "world; echo INJECTED: this could have been any command"

    print("--- shell=True with a string")
    subprocess.run(f"echo hello {name}", shell=True, check=True)

    print("--- a list, no shell")
    subprocess.run(["echo", "hello", name], check=True)
    EOF
    uv run injection_demo.py
    ```

    With `shell=True`, the shell treats the semicolon as the end of one command and runs a second one: you see `hello world` and then `INJECTED: this could have been any command`. With a list, the whole value reaches `echo` as one argument, so it is printed as plain text: `hello world; echo INJECTED: ...`. Imagine `name` came from a web form or a file, and the second command were something destructive.

11. Delete the demonstration:

    ```bash
    rm injection_demo.py
    ```

## Commit and push

12. Check that `.env` won't be committed, then commit:

    ```bash
    git status --short
    git add .env.example pyproject.toml uv.lock src/opsctl/health.py
    git commit -m "Add health checks with logging and env config"
    git push
    ```

    `git status` lists `.env.example` but not `.env`.

## Check your work

- `uv run python -m opsctl.health` logs INFO lines and exits with status 0.
- `DISK_MAX_PERCENT=1 uv run python -m opsctl.health` prints one clear error line and exits with status 2.
- `LOG_FORMAT=json` turns the log lines into JSON objects.
- Your repository on github.com has `src/opsctl/health.py` and `.env.example`, and no `.env`.

## Clean up

You deleted `injection_demo.py` and `health.log` during the lab. Keep `.env` in the Codespace for the next labs; it is ignored by Git. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
