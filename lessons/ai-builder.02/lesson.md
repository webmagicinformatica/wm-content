# A professional Python setup for AI work: uv, Git and API keys

Your AI script works on your laptop. A teammate clones it and gets an import error. CI installs a newer version of a library and a test fails. Someone pastes an API key into a notebook "just for now", and it ends up in Git. None of this is about AI, but all of it stops AI projects.

A professional setup fixes these problems before they start: one tool for environments and packages, exact versions written down, Git from the first minute, and keys kept out of the code.

## uv: one tool for environments and packages

**uv** (from Astral) is a fast Python package and project manager. It creates the virtual environment, installs packages, records exact versions and runs your scripts. The everyday commands:

| Command | What it does |
|---|---|
| `uv init` | Creates a project: `pyproject.toml`, `.python-version`, a README and Git files |
| `uv add httpx pydantic` | Adds packages to `pyproject.toml`, installs them and updates `uv.lock` |
| `uv sync` | Makes `.venv` match the lock file exactly |
| `uv run python -m app` | Runs a command inside the project environment (syncing first if needed) |
| `uv python pin 3.12` | Writes the Python version to `.python-version` |

Two files work together, and they record different things:

- **`pyproject.toml`** lists what you *need*: your direct dependencies and the version ranges you accept, for example `httpx>=0.27`.
- **`uv.lock`** records what you *got*: the exact version of every package, including the dependencies of your dependencies, with hashes.

A lock file is a recipe with exact brands and weights, not "some flour". Everyone who follows it bakes the same cake. Commit `pyproject.toml`, `uv.lock` and `.python-version`, and your teammates, your CI pipeline and your container image all get identical environments with `uv sync`.

## Git from the first minute

Start the repository before the first experiment, not after it works.

- **Small commits** with clear messages, so you can find the change that broke something.
- **Branches for experiments**: try a new prompt or model on a branch, and merge it only when it is better.
- **A `.gitignore`** that keeps out what must never be committed:

```gitignore
.venv/
.env
__pycache__/
*.db
usage.jsonl
data/raw/
```

The virtual environment is rebuilt from the lock file, so it never goes into Git. Data dumps and logs can contain customer data, so they stay out too.

## API keys belong in the environment

An API key is a password that spends money. It never goes into code, notebooks, screenshots or chat messages.

- In production, keys come from **environment variables** set by the platform, or from a **secrets manager**.
- For local work, a **`.env`** file holds your own values and is loaded at start-up (for example with `python-dotenv`). It is listed in `.gitignore`.
- A committed **`.env.example`** lists the variable *names* with safe defaults and no secret values, so a new teammate knows what to set.

```bash
# .env.example (committed)
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:1.5b
LLM_API_KEY=ollama   # local Ollama ignores it; put a real key only in .env
DAILY_TOKEN_BUDGET=200000
```

### If a key lands in Git

Act at once, in this order:

1. **Revoke** the key in the provider's console, so it stops working.
2. **Create** a new key and put it where it belongs.
3. Check the provider's usage page for calls you did not make.
4. Then clean the history if you want to, but understand that deleting the commit is **not enough**: the key may already be in clones, forks, CI logs and caches.

Prevent it next time: GitHub **secret scanning** detects known key formats in repositories, and **push protection** blocks a push that contains one. Turn both on for your repositories where they are available.

## One settings module

Read configuration in one place. A small `settings.py` loads the environment once and exposes typed values: base URL, model, key, timeouts and the token budget. Every other file imports `settings` and never calls `os.environ` itself.

```python
# copilot/settings.py (shortened)
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()  # reads .env if it exists; real environment variables win

@dataclass(frozen=True)
class Settings:
    LLM_BASE_URL: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"))
    LLM_API_KEY: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", "ollama"))
    LLM_MODEL: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen2.5:1.5b"))
    TIMEOUT_S: float = field(default_factory=lambda: float(os.getenv("TIMEOUT_S", "60")))

settings = Settings()
```

Because the base URL, model and key are settings, switching from a local model to a hosted provider is a configuration change, not a code change.

## Worked example: a new project in five commands

```bash
uv init ai-builder-lab --python 3.12
cd ai-builder-lab
uv add httpx pydantic python-dotenv
uv add --dev pytest
uv run python -c "import httpx; print(httpx.__version__)"
```

After these commands you have `pyproject.toml` with three dependencies and one development dependency, a `uv.lock` with exact versions, a `.venv` folder, and a `.python-version` file. A teammate who clones the repository runs `uv sync` and gets the same environment.

## Try it

1. Install uv by following Astral's installation instructions, or use a GitHub Codespace where you can install it in one command.
2. Run the five commands above in an empty folder.
3. Open `pyproject.toml` and `uv.lock` and compare: one lists ranges, the other exact versions.
4. Create `.env.example` and `.gitignore` as shown, then run `git status` and confirm `.venv` and `.env` are not listed.
5. Clean up: delete the folder if you made it only for practice.

## Common mistakes

- Committing `.venv` or forgetting to commit `uv.lock`.
- Installing packages with plain `pip install` inside a uv project, so the lock file no longer matches.
- Deleting a leaked key's commit and assuming the problem is gone, instead of revoking the key.
- Reading `os.environ` in ten different files, so nobody knows which settings exist.

## Key terms

- **Virtual environment**: a folder with its own Python and packages, isolated from the system.
- **Lock file**: a file that records the exact version of every installed package.
- **Secret scanning / push protection**: GitHub features that detect keys in code and block pushes containing them.
- **Rotate**: replace a key with a new one and revoke the old one.
