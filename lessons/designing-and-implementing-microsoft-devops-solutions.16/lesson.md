# GitHub Packages and versioning: SemVer, CalVer and pipeline artifacts

A teammate asks which build is running in production. Someone says "the latest one". Another says "1.4, I think". When versions are vague, rollbacks are guesswork and bug reports can't be matched to code. A clear versioning scheme, and a registry that keeps every published version, fixes that.

## GitHub Packages

GitHub Packages hosts packages next to your code on GitHub. It has registries for:

- **npm** (JavaScript)
- **NuGet** (.NET)
- **Maven** and **Gradle** (Java)
- **RubyGems** (Ruby)
- **Container registry** for Docker and OCI images, at `ghcr.io`

**Permissions.** A package either inherits access from the repository it is linked to, or, in registries that support granular permissions such as the Container registry, has its own access settings for users, teams and repositories. Check the current documentation for which registries support granular permissions.

## Publishing and consuming from GitHub Actions

To publish, a workflow uses the built-in `GITHUB_TOKEN` and asks for the `packages: write` permission:

```yaml
name: publish
on:
  release:
    types: [published]
permissions:
  contents: read
  packages: write
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          registry-url: https://npm.pkg.github.com
          scope: '@my-org'
      - run: npm ci
      - run: npm publish
        env:
          NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

To consume, a workflow in the same repository can use `GITHUB_TOKEN` with `packages: read`. A developer machine or another system uses a token with the `read:packages` scope. Keep that token in a secret, never in a file you commit.

## Semantic versioning

Semantic versioning (SemVer) uses `MAJOR.MINOR.PATCH`:

- **MAJOR**: a breaking change.
- **MINOR**: a new feature that is backward compatible.
- **PATCH**: a backward-compatible bug fix.

Two optional parts follow. A **pre-release** label after a hyphen, such as `-beta.3`, sorts before the release. **Build metadata** after a plus sign, such as `+build.77`, records where the build came from and is ignored when comparing versions. So `2.4.1-beta.3+build.77` is the third beta of 2.4.1, from build 77.

**Ranges and lock files.** In npm, `^2.4.1` accepts any 2.x.x from 2.4.1 up, and `~2.4.1` accepts only 2.4.x patches. A lock file such as `package-lock.json` records the exact versions that were resolved, and `npm ci` installs exactly those, so every build gets the same dependencies.

## Calendar versioning

Calendar versioning (CalVer) puts the date in the version, for example `2026.12.1` for the first release in December 2026. It suits products released on a schedule, where the date tells users more than a breaking-change signal. Ubuntu's `24.04` is a well-known example. Pick one format and document it.

| | SemVer | CalVer |
|---|---|---|
| Tells you | Whether the change breaks you | When it was released |
| Suits | Libraries and APIs | Apps and scheduled releases |
| Example | `2.4.1` | `2026.12.1` |

## Versioning pipeline artifacts

Every build should produce an artifact with a name you can trace back to one run and one commit.

- **Build number formats**: in Azure Pipelines, the `name` field sets the run number, for example `$(Date:yyyyMMdd)$(Rev:.r)`. In GitHub Actions, `github.run_number` counts the runs of a workflow.
- **Versions from Git**: tools such as GitVersion calculate a SemVer from branches and tags. `git describe --tags` prints the nearest tag plus the commits since it, such as `v2.4.1-5-g1a2b3c4`.
- **Immutable names**: never overwrite an artifact called `latest`. Name it with the version or build number, and deploy that exact artifact to every environment.

## Worked example

```yaml
name: 2.4.$(Rev:r)

steps:
  - script: npm ci && npm run build
  - publish: dist
    artifact: octo-app-$(Build.BuildNumber)
```

Each run gets a number such as `2.4.7`, and the artifact is called `octo-app-2.4.7`. Test, staging and production all deploy that one artifact, so you always know which build is where. When the team makes a breaking change, it raises the prefix to `3.0` in the YAML.

## Pin what you deploy, update on purpose

Pin the dependencies of anything you deploy: use a lock file, and pin base images and actions to a version or digest. Then let a tool raise updates for you. Dependabot version updates, configured in `.github/dependabot.yml`, open pull requests that bump versions, and your tests decide whether each one is safe to merge.

## Try it

1. In a test repository, run `git tag v1.0.0`, make one commit, and run `git describe --tags`. You'll see the tag, the commit count and a short hash.
2. Add a workflow that uploads an artifact named with `github.run_number`, and run it twice.
3. Compare the two artifact names in the Actions tab.
4. Clean up: delete the tag with `git tag -d v1.0.0` and remove the test workflow.

## Exam tips

- Publishing to GitHub Packages from Actions needs `packages: write` on `GITHUB_TOKEN`; consuming from outside needs `read:packages`.
- Pre-release labels sort before the release; build metadata is ignored for precedence.
- `^` allows minor and patch updates; `~` allows only patch updates; lock files make installs repeatable.
- Choose CalVer for scheduled releases and SemVer for libraries that others depend on.
- Name artifacts with the build number and promote the same artifact through every stage.

## Key terms

- **SemVer**: `MAJOR.MINOR.PATCH` versions that signal compatibility.
- **CalVer**: versions based on the release date.
- **Lock file**: a file that records the exact dependency versions installed.
- **Build number**: the identifier a pipeline gives each run.
- **Immutable artifact**: a build output that is never changed after it is published.
