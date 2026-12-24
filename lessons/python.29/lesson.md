# Packaging and sharing Python code: pyproject.toml, wheels and versions

Three teams want your command-line tool. Today they would clone your repository, find the right Python version, create an environment and hope the dependencies resolve the same way. Packaging turns your project into a single file anyone can install with one command, with a version number that tells them what changed. A **wheel** is like a flat-pack kit with instructions: anyone can assemble it the same way, without visiting the factory.

## pyproject.toml is the one file

Everything a packaging tool needs lives in `pyproject.toml`:

```toml
[project]
name = "svc"
version = "0.2.0"
description = "Check and report on services"
readme = "README.md"
requires-python = ">=3.13"
dependencies = ["httpx>=0.29", "typer>=0.29"]

[project.scripts]
svc = "svc.cli:app"

[build-system]
requires = ["uv_build>=0.14.0,<0.15.0"]
build-backend = "uv_build"
```

| Table | What it holds |
|---|---|
| `[project]` | Name, version, description, the Python versions you support, and runtime **dependencies** |
| `[project.scripts]` | Commands created when the package is installed |
| `[build-system]` | The **build backend** that turns the source into packages; `uv_build` here, others include hatchling and setuptools |
| `[dependency-groups]` | Development-only tools such as pytest and Ruff, which are not installed for users |

Current uv creates this layout for you: `uv init svc` makes a packaged project with `src/svc/__init__.py`, a `[project.scripts]` entry and the `uv_build` backend.

## Source distributions and wheels

`uv build` writes two files to `dist/`:

```text
$ uv build
Successfully built dist/svc-0.2.0.tar.gz
Successfully built dist/svc-0.2.0-py3-none-any.whl
```

- The **source distribution** (sdist, `.tar.gz`) contains the source and metadata. An installer must build it before installing.
- The **wheel** (`.whl`) is ready to install: files are simply unpacked into place, which is fast and repeatable. The name records the version and compatibility: `py3-none-any` means "any Python 3, no compiled code, any platform".

Anyone can install the wheel directly, for example `uv tool install dist/svc-0.2.0-py3-none-any.whl` for a command-line tool, or `uv pip install` into an environment.

## Versions that mean something

**Semantic versioning** uses `MAJOR.MINOR.PATCH`:

| Change | Example | Bump |
|---|---|---|
| Bug fix, nothing else changes | 0.2.0 to 0.2.1 | PATCH |
| New feature, old usage still works | 0.2.1 to 0.3.0 | MINOR |
| Breaking change: users must change something | 0.3.0 to 1.0.0 | MAJOR |

`uv version` shows the current version and `uv version --bump minor` changes it in `pyproject.toml`. Record each release in a **changelog** (for example `CHANGELOG.md`) and tag the commit (`git tag v0.3.0`), so people know what changed and can return to it.

## Ways to share

| Option | Good for |
|---|---|
| **Install from Git**: `uv tool install git+https://github.com/my-org/svc@v0.3.0` | Small teams, no extra service |
| **A private package index**: AWS CodeArtifact, Azure Artifacts, Google Artifact Registry | Company-internal packages with access control |
| **PyPI**, the public Python Package Index | Open-source packages for everyone |

GitHub Packages is often used for container images alongside these, but it doesn't host Python packages.

`uv publish` uploads the files in `dist/` to PyPI or to an index you configure; **twine** is the long-standing alternative. For PyPI, prefer **trusted publishing**: you register your GitHub Actions workflow with PyPI once, and the workflow then publishes using a short-lived OIDC token, with no API token stored anywhere.

## Pins for applications, ranges for libraries

- An **application** (a tool or service you deploy) should install exactly what you tested: commit the **lockfile** (`uv.lock`) and install with it.
- A **library** (code others import) should declare **looser ranges** such as `httpx>=0.29`, so it can live alongside other packages in someone else's environment. Exact pins in a library cause conflicts for its users.

## Supply-chain hygiene

- Check a package before you add it: is it maintained, widely used, with a clear licence and source?
- Watch for **typosquatting**: malicious packages with names one letter away from popular ones (`reqeusts`).
- The lockfile records a **hash** for each file, so a changed download is rejected.
- Pin build tools too, and review dependency updates rather than accepting them blindly.

## Try it

1. Run `uv init svc`, then `cd svc` and `uv run svc` to see the greeting.
2. Run `uv version --bump minor`, then `uv build` and list `dist/`.
3. Install the wheel as a tool: `uv tool install dist/svc-0.2.0-py3-none-any.whl`, and run `svc` from another folder.
4. Rename the `.whl` to `.zip` in a scratch copy and look inside: your code plus a `.dist-info` folder of metadata.
5. Clean up: `uv tool uninstall svc` and delete the project folder.

## Common mistakes

- Committing `dist/` to Git; build it in CI instead.
- Changing behaviour without changing the version, so nobody knows what they have.
- Exact pins in a library's dependencies.
- Storing a long-lived PyPI token in CI when trusted publishing is available.
- Installing a package because its name looks right, without checking its source.

## Key terms

- **Build backend**: the tool named in `[build-system]` that builds your packages.
- **Source distribution (sdist)**: a `.tar.gz` of source and metadata that must be built before install.
- **Wheel**: a ready-to-install `.whl` package.
- **Semantic versioning**: `MAJOR.MINOR.PATCH`, where each part signals the kind of change.
- **Package index**: a server that hosts packages, such as PyPI or a private index.
- **Trusted publishing**: publishing to PyPI from CI with a short-lived OIDC token instead of an API token.
- **Typosquatting**: publishing a malicious package under a name close to a popular one.
