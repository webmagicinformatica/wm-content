# Logging instead of print: levels, handlers and structured logs

A backup script runs every night from a scheduler. It prints a few lines as it goes. One morning a backup is missing, and the only evidence is a mix of messages with no times, no indication of which were warnings, and debugging output someone forgot to remove. A few lines of logging setup would have given you a timestamped, searchable record of every run, with the detail turned up or down without editing code.

## Why logging beats print

The standard library's **`logging`** module gives every message:

- a **level** saying how important it is;
- a **timestamp** and the name of the part of the program that wrote it;
- a **destination** you choose once: the terminal, a file, or a format a log platform can index;
- a **filter**: show only warnings in production, everything while debugging, with no code changes.

`print` is still right for a program's real **output**, such as a report or JSON that another tool reads. Logging is for the story of what the program did.

## Levels

| Level | Use it for |
|---|---|
| `DEBUG` | Detail for diagnosing problems: values, decisions, raw responses |
| `INFO` | Normal progress: started, copied 42 files, finished |
| `WARNING` | Something unexpected that the program handled: a retry, a missing optional setting |
| `ERROR` | An operation failed |
| `CRITICAL` | The program can't continue |

Setting the level to `INFO` shows INFO and everything above it, and hides DEBUG.

## Setting it up

Configure logging **once**, at the start of the program, and get a named logger in each module:

```python
import logging
import os

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

log.info("copied %d files to %s", 42, "backup-bucket")
```

- `basicConfig` sets the level, the format and, by default, sends messages to **standard error**.
- `logging.getLogger(__name__)` names the logger after the module, so every line shows where it came from.
- Pass values as arguments (`"copied %d files", 42`) rather than building an f-string: the text is only formatted if the message is actually shown, and log tools can group messages by their template.
- Reading the level from an environment variable, or from a `--verbose` flag, lets you turn on DEBUG for one run without touching the code.

## Logging errors

Inside an `except` block, `log.exception("upload failed")` logs at ERROR level **and** adds the full traceback. That is usually what you want for unexpected failures you catch at the top level of a script.

## stdout and stderr

A program has two output streams. **Standard output** carries its results; **standard error** carries diagnostics. Logging writes to standard error by default, so `python report.py > report.json` captures the report while the log lines still appear in the terminal, and a pipe into another tool receives clean data.

## Structured (JSON) logs

Cloud log services, such as Amazon CloudWatch Logs, Azure Monitor and Google Cloud Logging, and most log platforms can index fields inside **JSON log lines**: one JSON object per line. Searching for `level = "ERROR" and logger = "backup"` then takes seconds. A small formatter turns every record into JSON:

```python
import json
import logging

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level="INFO", handlers=[handler])
```

Each line now looks like `{"time": "2026-12-20T02:00:01", "level": "INFO", "logger": "backup", "message": "copied 42 files to backup-bucket"}`.

## Never log secrets

Logs are copied, shipped and kept for a long time, and many people can read them. Never log passwords, tokens, API keys, full connection strings or personal data. Be careful with `DEBUG` lines that dump whole requests or configuration objects: they often contain an authorisation header.

## Try it

1. Save the `basicConfig` example as `lg.py` and run it. Then run `LOG_LEVEL=DEBUG python3 lg.py` after adding a `log.debug(...)` line.
2. Run `python3 lg.py > out.txt` and notice the log line still appears in the terminal while `out.txt` stays empty.
3. Add a `try` block that divides by zero and call `log.exception("calculation failed")` in the `except`.
4. Switch to the `JsonFormatter` and run `python3 lg.py 2>&1 | python3 -m json.tool --json-lines` (the `2>&1` sends standard error into the pipe).
5. Clean up: delete `lg.py` and `out.txt`.

## Common mistakes

- Calling `basicConfig` in several modules, or after the first log line, and wondering why the settings are ignored.
- Writing logs to standard output and breaking a pipe that expects clean data.
- Logging everything at INFO, so the important lines are lost.
- Logging secrets in DEBUG dumps.
- Catching an exception and logging only `str(err)`, losing the traceback; use `log.exception`.

## Key terms

- **Log level**: DEBUG, INFO, WARNING, ERROR or CRITICAL.
- **Logger**: a named source of messages, usually one per module.
- **Handler**: where messages go, such as the terminal or a file.
- **Formatter**: how each message is turned into text.
- **Structured logging**: one JSON object per line, with named fields.
