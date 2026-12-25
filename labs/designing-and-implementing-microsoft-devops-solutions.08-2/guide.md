# Lab: Publish an npm package to GitHub Packages, version it with SemVer, and resolve version ranges

## Goal

Publish a small library from `az401-app` to GitHub Packages with `GITHUB_TOKEN` when you push a version tag, release a patch and a minor version, see which version each SemVer range resolves to, and give your Azure Pipelines runs a date-based (CalVer) run number.

## Where and cost

- Your `az401-app` repository, a local clone with Node.js 22 or later and the GitHub CLI, and your Azure DevOps project.
- About 30 minutes. Free: GitHub Packages storage and transfer are free for public packages.

## Before you start

- Lab 08-1 is done (you used Azure Artifacts; this lab is the GitHub side, so you can compare them).
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on Azure Artifacts versus GitHub Packages and on SemVer and CalVer in this section.

In the commands below, replace `your-account` with your GitHub username **in lowercase**. GitHub Packages npm packages must be scoped to the owner (`@your-account/...`).

## Step 1: Create the library

In your clone, on a branch:

```bash
git switch main && git pull
git switch -c feat/sum-package
mkdir -p packages/sum && cd packages/sum
```

Create `packages/sum/package.json`:

```json
{
  "name": "@your-account/az401-sum",
  "version": "1.0.0",
  "description": "Adds two numbers (az401 practice package)",
  "main": "index.js",
  "license": "MIT",
  "repository": {
    "type": "git",
    "url": "https://github.com/your-account/az401-app.git",
    "directory": "packages/sum"
  },
  "publishConfig": {
    "registry": "https://npm.pkg.github.com"
  }
}
```

Create `packages/sum/index.js`:

```javascript
module.exports = (a, b) => a + b;
```

The `repository` field links the package to `az401-app`, so it inherits the repository's access and shows up on its home page.

## Step 2: Add a publishing workflow

Create `.github/workflows/publish-sum.yml` in the repository root:

```yaml
name: publish sum

on:
  push:
    tags:
      - 'sum-v*'

permissions:
  contents: read
  packages: write

jobs:
  publish:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: packages/sum
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with:
          node-version: '22'
          registry-url: 'https://npm.pkg.github.com'
      - name: Check the tag matches package.json
        run: |
          PKG_VERSION=$(node -p "require('./package.json').version")
          test "sum-v$PKG_VERSION" = "$GITHUB_REF_NAME" || { echo "Tag $GITHUB_REF_NAME does not match $PKG_VERSION"; exit 1; }
      - run: npm publish
        env:
          NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

`GITHUB_TOKEN` with `packages: write` is all it needs: no personal access token is stored.

Commit, push, open a pull request and merge it:

```bash
cd ../..
git add packages/sum .github/workflows/publish-sum.yml
git commit -m "feat: add az401-sum package and publish workflow"
git push -u origin feat/sum-package
gh pr create --fill
```

## Step 3: Publish 1.0.0, 1.0.1 and 1.1.0

1. Tag the merged commit and push the tag:

   ```bash
   git switch main && git pull
   git tag sum-v1.0.0
   git push origin sum-v1.0.0
   ```

   **Actions > publish sum** runs and publishes `1.0.0`. The repository's home page now lists the package under **Packages**.
2. Make a patch release (a bug fix). On a branch, bump the version without letting npm create its own tag:

   ```bash
   git switch -c fix/sum-patch
   cd packages/sum && npm version patch --no-git-tag-version && cd ../..
   git commit -am "fix: sum 1.0.1"
   git push -u origin fix/sum-patch && gh pr create --fill
   ```

   Merge it, then on `main` tag and push `sum-v1.0.1`.
3. Make a minor release (a new, backward-compatible feature) the same way with `npm version minor` (version `1.1.0`) and tag `sum-v1.1.0`.

## Step 4: Resolve SemVer ranges

GitHub Packages needs a token to install npm packages, even public ones. Give the GitHub CLI's token the `read:packages` scope and point the scope at GitHub Packages, only for this test folder:

```bash
gh auth refresh -s read:packages
mkdir -p ~/semver-test && cd ~/semver-test
npm init -y >/dev/null
echo "@your-account:registry=https://npm.pkg.github.com" > .npmrc
echo "//npm.pkg.github.com/:_authToken=$(gh auth token)" >> .npmrc
```

Ask the registry which version each range picks:

```bash
npm view @your-account/az401-sum versions
npm view @your-account/az401-sum@"~1.0.0" version
npm view @your-account/az401-sum@"^1.0.0" version
npm view @your-account/az401-sum@"1.0.0" version
```

Expected:

- `versions` lists `1.0.0`, `1.0.1` and `1.1.0`.
- `~1.0.0` (patch updates only) matches `1.0.0` and `1.0.1`, but not `1.1.0`.
- `^1.0.0` (minor and patch updates) matches all three.
- `1.0.0` (exact pin) matches only `1.0.0`.

When a range matches several versions, `npm view` prints one line per version; `npm install` picks the highest match. Install with a caret range and check the lockfile:

```bash
npm install @your-account/az401-sum@^1.0.0
grep -A2 '"node_modules/@your-account/az401-sum"' package-lock.json
```

The lockfile records `1.1.0` exactly, so every later `npm ci` installs the same version until you update it on purpose.

## Step 5: Give pipeline runs a CalVer number

1. In `az401-app`, on a branch, add this line at the very top of `azure-pipelines.yml` (lab 06-1's pipeline):

   ```yaml
   name: $(Date:yyyy.MM.dd)$(Rev:.r)
   ```

2. Merge it. The next run of the `az401-app` pipeline is named like `2026.12.24.1`, and a second run on the same day `2026.12.24.2`. That number is `$(Build.BuildNumber)`, which lab 06-1's deploy step prints, so an artifact or release can always be traced to its run.

## Check your work

- The package page (**Packages > az401-sum**) lists versions `1.0.0`, `1.0.1` and `1.1.0`, each published by a **publish sum** run.
- `~1.0.0` matched up to `1.0.1`, `^1.0.0` up to `1.1.0`, and the lockfile pins `1.1.0`.
- The latest `az401-app` pipeline run is named with today's date.

## Clean up

1. Delete `~/semver-test` (it contains your token in `.npmrc`): `rm -rf ~/semver-test`.
2. Optionally delete the package: **Packages > az401-sum > Package settings > Delete this package**.
3. Optionally remove the `read:packages` scope again with `gh auth refresh -r read:packages`.

Nothing here costs money.

## Troubleshooting

- **`npm publish` returns 403 or 404:** the package scope must be your account name in lowercase, `publishConfig.registry` must be `https://npm.pkg.github.com`, and the workflow needs `packages: write`.
- **`You cannot publish over the previously published versions`:** versions are immutable. Bump the version and tag again.
- **The tag check fails:** the tag must be exactly `sum-v` plus the version in `package.json`. Delete the wrong tag with `git push origin :refs/tags/<tag>` and push the right one.
- **`npm view` returns 401:** the token lacks `read:packages`. Run `gh auth refresh -s read:packages` and rewrite `.npmrc`.
