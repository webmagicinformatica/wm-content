# Configuration and secrets: environment variables and .env files

A deployment script works on your laptop. A colleague copies it to the build server and it fails, because the bucket name, the region and an API key are typed into the code. Worse, the key is now in Git history, and anyone who can read the repository can use it. Keeping configuration and secrets **outside** the code fixes both problems: the same script runs everywhere, and nothing sensitive is committed.

## Configuration lives in the environment

The **twelve-factor app** guidelines describe the idea simply: anything that changes between environments (development, test, production), such as URLs, bucket names, timeouts and credentials, comes from the environment, not from the code. Every process has a set of **environment variables**, name and value pairs it inherits from the shell, the scheduler, the container or the CI system that started it. Python reads them through `os.environ`, which behaves like a dictionary of strings.

```python
import os

region = os.environ["AWS_REGION"]             # required: KeyError if missing
bucket = os.environ.get("BUCKET", "dev-bucket")  # optional, with a default
```

- `os.environ["NAME"]` raises `KeyError` when the variable is missing. Use it for settings the program can't run without, and catch it so the user sees a clear message rather than a traceback.
- `os.environ.get("NAME", default)` returns the default instead. Use it for optional settings.
- Every value is a **string**. `"15"` must be converted with `int()`, and `"false"` is a non-empty string, so it counts as true in an `if` unless you convert it deliberately.

## Converting and validating at start-up

Read and check all configuration **once, when the program starts**, so a missing or mistyped setting stops the run immediately with a clear message, not halfway through a deployment.

```python
import os

def env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        raise SystemExit(f"{name} must be a whole number, got {raw}")

def env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    return default if raw is None else raw.strip().lower() in ("1", "true", "yes", "on")

TIMEOUT = env_int("TIMEOUT", 10)
DRY_RUN = env_bool("DRY_RUN")
```

`SystemExit` with a message prints it and ends the program with exit status 1. Pydantic models, covered later, do the same job for larger sets of settings.

## .env files for local development

Typing a dozen `export` lines before every session gets old quickly. A **`.env` file** holds `NAME=value` lines for your machine, and the **python-dotenv** package loads them:

```python
from dotenv import load_dotenv

load_dotenv()   # reads .env; real environment variables win
```

By default `load_dotenv` doesn't overwrite variables that are already set, so the real environment on a server always takes priority. Two rules make `.env` safe:

1. Add `.env` to **`.gitignore`** before you create it, so it is never committed.
2. Commit a **`.env.example`** with the names and harmless placeholder values, so others know what to set.

## Where secrets belong

A **secret** is anything that grants access: passwords, API keys, tokens, connection strings, private keys. Secrets never go in code, in Git, in container images or in logs. In real environments they come from a **secret store**, which keeps them encrypted, controls who can read them and records every access:

- **AWS Secrets Manager** or Systems Manager Parameter Store;
- **Azure Key Vault**;
- **Google Cloud Secret Manager**;
- **CI secrets**, such as GitHub Actions secrets, which are passed to a job as environment variables and masked in its logs.

## Better still: no key at all

The safest secret is one that doesn't exist. Cloud platforms let code prove its identity without a stored key: an **IAM role** for an EC2 instance, Lambda function or ECS task on AWS, a **managed identity** on Azure, a **service account** attached to a workload on Google Cloud, and **workload identity federation**, which lets a GitHub Actions job exchange its own short-lived token for cloud credentials. The cloud SDKs find these credentials automatically, so your code contains no keys at all.

## When a secret leaks

GitHub **secret scanning** detects many kinds of known tokens in repositories, and **push protection** blocks a push that contains one before it lands. If a secret is ever committed, deleting the file isn't enough: it stays in history. **Revoke and rotate** the secret first, then clean up.

## Try it

1. In an empty folder, create `.gitignore` containing `.env`, then create `.env` with `TIMEOUT=15`.
2. Install python-dotenv (`uv add python-dotenv` in a project, or `pip install python-dotenv`) and save the start-up example above as `cfg.py`, with `load_dotenv()` and a `print(TIMEOUT, DRY_RUN)` at the end.
3. Run it, then run `TIMEOUT=30 DRY_RUN=yes python3 cfg.py` and see that the real environment wins.
4. Run `TIMEOUT=abc python3 cfg.py` and read the clear error.
5. Clean up: delete the folder.

## Common mistakes

- Hard-coding keys "just for testing" and then committing them.
- Forgetting that environment values are strings, so `"false"` counts as true.
- Reading settings deep inside the program, so a typo fails halfway through a run.
- Committing `.env`, or printing the whole configuration to a log.
- Deleting a leaked key from the latest commit without revoking it.

## Key terms

- **Environment variable**: a name and string value a process inherits from whatever started it.
- **Twelve-factor config**: keeping settings that differ between environments out of the code.
- **.env file**: a local, git-ignored file of `NAME=value` lines, loaded by python-dotenv.
- **Secret store**: a service such as Key Vault or Secrets Manager that holds secrets encrypted and audited.
- **Workload identity federation**: swapping a workload's own short-lived token for cloud credentials, with no stored key.
