# Running commands from Python: subprocess done safely

Plenty of operations work already happens in command-line tools: `git`, `docker`, `kubectl`, `terraform`, the cloud CLIs. A Python script often needs to run one of them, read what it printed, and decide what to do next. Shell scripts do this easily but handle errors and text poorly. Python's **`subprocess`** module lets you run a command safely, capture its output, notice when it fails and stop it when it hangs.

## subprocess.run

`subprocess.run` starts a program, waits for it to finish and returns a **`CompletedProcess`** with the exit status and, if you asked for it, the output.

```python
import subprocess

result = subprocess.run(
    ["git", "rev-parse", "--short", "HEAD"],
    capture_output=True, text=True, check=True, timeout=10,
)
print("commit:", result.stdout.strip())
```

The arguments that matter:

- **A list of arguments**, not one string. The first item is the program, and each following item reaches it exactly as written, spaces and all. No shell is involved.
- **`capture_output=True`** collects standard output and standard error into `result.stdout` and `result.stderr`, instead of letting them go straight to the terminal.
- **`text=True`** gives you strings rather than bytes.
- **`check=True`** raises `CalledProcessError` if the command exits with a non-zero status. Without it, a failure is silently ignored unless you look at `result.returncode`.
- **`timeout=10`** stops waiting after ten seconds, kills the program and raises `TimeoutExpired`. A network command that hangs would otherwise block your script for ever.

## Handling failures

```python
try:
    subprocess.run(["git", "checkout", branch],
                   capture_output=True, text=True, check=True, timeout=30)
except subprocess.CalledProcessError as err:
    log.error("git failed with exit %d: %s", err.returncode, err.stderr.strip())
    raise SystemExit(2)
except subprocess.TimeoutExpired:
    log.error("git took too long")
    raise SystemExit(2)
```

`CalledProcessError` carries the `returncode`, plus `stdout` and `stderr` when they were captured, so you can log exactly what the tool said. A missing program raises `FileNotFoundError`; check first with **`shutil.which("git")`**, which returns the full path or `None`.

## Working directory, environment and input

Three more arguments come up often in automation:

- **`cwd="infra"`** runs the command in another folder, without changing your own script's working directory.
- **`env={**os.environ, "AWS_REGION": "eu-west-1"}`** passes a modified copy of the environment. Start from `os.environ`, or the command loses `PATH` and everything else it expects.
- **`input="yes\n"`** sends text to the command's standard input, for tools that read from it.

## Exit statuses

Every program ends with an **exit status**: 0 means success and anything else means some kind of failure. Some tools give the numbers meaning. `grep` returns 1 when it simply found nothing and 2 for a real error, and `terraform plan -detailed-exitcode` returns 2 when there are changes to apply. When a non-zero status is a normal answer rather than a failure, leave out `check=True` and test `result.returncode` yourself.

## Why not shell=True

`subprocess.run("git checkout " + branch, shell=True)` passes one string to a shell. That works until a value contains a space, a quote or a semicolon. If any part of the string comes from a user, a file or an API, the shell will happily run extra commands hidden in it: this is **command injection**. Use a list of arguments and leave `shell=False`, the default. If you genuinely need shell features such as pipes or wildcards, do that part in Python instead: `pathlib` for wildcards, and reading `result.stdout` instead of piping to `grep`.

## Output for machines

Many tools can print **JSON** for scripts to read, which is far more reliable than slicing up text meant for people:

```python
out = subprocess.run(
    ["docker", "image", "ls", "--format", "json"],
    capture_output=True, text=True, check=True,
).stdout
images = [json.loads(line) for line in out.splitlines()]
```

Look for flags like `--output json`, `--format json` or `-o json` in `aws`, `az`, `gcloud`, `kubectl` and `docker`.

## When not to shell out

Running a CLI is fine for a quick job, but every call starts a new process and you depend on the tool's output format. For anything substantial, a **library or SDK** is better: `boto3` instead of the `aws` CLI, or a Python Git library instead of parsing `git` output. You get real objects, proper exceptions and no parsing.

## Try it

1. In any Git repository, save the first example as `sp.py` and run it.
2. Change the command to check out a branch that doesn't exist, add the `try` block, and read the error message.
3. Run `subprocess.run(["sleep", "5"], timeout=1)` and watch `TimeoutExpired`.
4. Print `shutil.which("git")` and `shutil.which("no-such-tool")`.
5. Clean up: delete `sp.py`.

## Common mistakes

- Leaving out `check=True` and carrying on after a command failed.
- Using `shell=True` with values from users or files.
- Forgetting `text=True` and comparing bytes with strings.
- No `timeout`, so one hung command blocks the whole job.
- Parsing human-readable output when the tool offers JSON.

## Key terms

- **subprocess.run**: starts a program, waits and returns a `CompletedProcess`.
- **Exit status**: the number a program returns; 0 means success.
- **CalledProcessError**: raised by `check=True` when the exit status isn't 0.
- **TimeoutExpired**: raised when a command runs past its `timeout`.
- **Command injection**: running unintended commands hidden in text passed to a shell.
