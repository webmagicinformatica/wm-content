# Shared Python lessons (`python.*`, owner: CB42 Python for Cloud, DevOps and AI)

Wave 9 (24 Dec 2026) adds a shared family of practical Python lessons for cloud, DevOps and AI work. They are
written once, course-neutral, so later courses (AI, DevOps, cloud developer and exam courses) list them instead of
writing their own Python basics (one lesson, one video, many courses: README "One lesson, many courses").

**Rule:** before writing a Python lesson, look here and in `lessons/` on `main`. If a key fits, list it in your course
instead of writing a new one. If you need a shared Python lesson that isn't here, take the next free `python.NN`, add
a row here in the same pull request, and merge it to `main` early. Shared lessons have no course name, no "in this
course", no "in the lab" and no project names in the script; "next" only by topic.

The library's older plan in `library.json` (module `core-python`, `core-python.01`-`.07`) was never written; those keys
stay unused, and these lessons replace them. `core-python.08` (Testing with pytest, from GH-300) is reused as written.
Checked against Python 3.15 (3.15.3, December 2026) and the current PyPI releases of uv, pytest, Ruff, httpx,
Pydantic, Typer, boto3, the Azure SDK, google-cloud-storage, anthropic and openai.

Reused by CB42 from other families: `core-python.08`, `az-dev.01` (Azure SDKs for Python), `core-ai.03` (tokens) and
`core-ai-risk.02` (prompt injection).

## Planned by CB42, written by the CB42 session

| Key | Title | Minutes |
|---|---|---|
| `python.01` | Python today: versions, the interpreter and running code | 6 |
| `python.02` | Projects and dependencies with uv: Python versions, virtual environments and lockfiles | 7 |
| `python.03` | Values, variables and types: numbers, strings, booleans and None | 6 |
| `python.04` | Working with text: string methods, slicing and f-strings | 6 |
| `python.05` | Making decisions and repeating work: if, for, while and match | 7 |
| `python.06` | Lists, tuples and sets | 6 |
| `python.07` | Dictionaries: key-value data, nesting and frozendict | 6 |
| `python.08` | Functions: parameters, return values, scope and type hints | 7 |
| `python.09` | Modules, packages and the standard library | 6 |
| `python.10` | Files and paths with pathlib | 6 |
| `python.11` | JSON in Python: load, dump and handle bad data | 6 |
| `python.12` | YAML and TOML config files in Python | 6 |
| `python.13` | CSV and regular expressions for logs and reports | 6 |
| `python.14` | Exceptions: handling errors and failing clearly | 6 |
| `python.15` | Logging instead of print: levels, handlers and structured logs | 6 |
| `python.16` | Configuration and secrets: environment variables and .env files | 5 |
| `python.17` | Running commands from Python: subprocess done safely | 6 |
| `python.18` | Command-line tools with argparse: arguments, options and subcommands | 6 |
| `python.19` | Typer, entry points and installing your tool | 6 |
| `python.20` | Calling HTTP APIs with httpx and requests | 7 |
| `python.21` | Pagination, rate limits and retries with backoff | 6 |
| `python.22` | Modelling data with dataclasses and Pydantic | 6 |
| `python.23` | Doing many things at once: threads, asyncio and when it helps | 7 |
| `python.24` | AWS from Python with boto3: sessions, clients, paginators and errors | 7 |
| `python.25` | Google Cloud client libraries for Python: Application Default Credentials and Cloud Storage | 6 |
| `python.26` | One task on three clouds: portable cloud scripts and keyless access | 6 |
| `python.27` | Testing code that talks to APIs and clouds: fixtures, mocks and fakes | 6 |
| `python.28` | Code quality: Ruff, type checking and pre-commit | 6 |
| `python.29` | Packaging and sharing Python code: pyproject.toml, wheels and versions | 6 |
| `python.30` | Python in containers and CI: Dockerfiles with uv and GitHub Actions | 7 |
| `python.31` | Calling AI model APIs from Python: Anthropic and OpenAI SDKs | 7 |
| `python.32` | Structured output and tool calling from Python | 7 |
| `python.33` | AI in automation: costs, caching, testing and human review | 6 |
