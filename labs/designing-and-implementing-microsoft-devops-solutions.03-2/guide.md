# Lab: Add CODEOWNERS, a licence and a changelog, and generate release notes from Git history

## Goal

Give `az401-app` the standard documentation files a team expects, have Copilot draft a changelog from the Git history (and review it), and let GitHub generate categorised release notes from merged pull requests.

## Where and cost

- Your `az401-app` repository on GitHub and a local clone in VS Code (or Cloud Shell with the GitHub CLI).
- About 25 minutes. Nothing here costs money; Copilot Free is enough.

## Before you start

- Labs 01-1 and 03-1 are done. Lab 03-1 left an `AGENTS.md` pull request; merge it first so there's some history.
- The GitHub CLI is signed in (`gh auth status` shows your account).
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself. Add **Repository admin** to its **Bypass list** (**Settings > Rules > Rulesets > protect-main**) and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on repository documentation files and on release notes from Git history in this section.

## Step 1: Add a CODEOWNERS file

1. In your local clone, update `main` and create a branch:

   ```bash
   git switch main && git pull
   git switch -c docs/standard-files
   ```

2. Create `.github/CODEOWNERS` (replace `your-account` with your GitHub username):

   ```text
   # Default owner for everything
   *                     @your-account
   # Pipelines and agent instructions need the owner's review
   /.github/workflows/   @your-account
   /AGENTS.md            @your-account
   ```

   The last matching pattern wins, so put the general rule first and the specific ones after it.

## Step 2: Add a licence

1. GitHub's licence picker only works in the web editor, so use it there:
   - On `github.com/<your-account>/az401-app`, select **Add file > Create new file**.
   - Type the file name `LICENSE`. A **Choose a license template** button appears; select it, pick **MIT License** and select **Review and submit**.
   - Choose **Create a new branch for this commit**, name it `docs/license` and select **Commit changes**, then **Create pull request** and merge it.
2. Back in your clone: `git pull origin main` so your branch has the licence.

## Step 3: Draft a changelog with Copilot, then review it

1. Print the history Copilot will work from:

   ```bash
   git log --no-merges --date=short --pretty=format:'%ad %h %s'
   ```

   You see one line per commit: date, short hash and subject.
2. In VS Code, open Copilot Chat and ask:

   `Using the output of git log --no-merges in this repository, write CHANGELOG.md in the Keep a Changelog format with an Unreleased section. Group entries under Added, Changed and Fixed. Don't invent entries that aren't in the log.`

3. Review the file before you keep it:
   - Every entry matches a real commit (compare with the `git log` output).
   - Nothing is invented, and nothing sensitive (tokens, internal URLs) is quoted.
   - The headings are `## [Unreleased]`, `### Added`, `### Changed`, `### Fixed`.
4. Commit and push:

   ```bash
   git add .github/CODEOWNERS CHANGELOG.md
   git commit -m "docs: add CODEOWNERS and CHANGELOG"
   git push -u origin docs/standard-files
   gh pr create --fill --label documentation
   ```

   If the `documentation` label doesn't exist, run `gh label create documentation` first, or drop `--label`.
5. Open the pull request's **Files changed** tab and hover over the shield icon next to `CHANGELOG.md`: it says the file is owned by your account. GitHub doesn't request a review from a pull request's own author, so with a teammate as owner they'd be added as a reviewer automatically. Merge the pull request.
6. After merging, open `.github/CODEOWNERS` on GitHub: a note above the file says it's valid, or lists the lines with errors.

## Step 4: Configure categories for generated release notes

1. On a new branch, create `.github/release.yml`:

   ```yaml
   changelog:
     exclude:
       labels:
         - ignore-for-release
     categories:
       - title: New features
         labels:
           - enhancement
       - title: Bug fixes
         labels:
           - bug
       - title: Documentation
         labels:
           - documentation
       - title: Other changes
         labels:
           - "*"
   ```

2. Commit it through a pull request and merge it.

## Step 5: Create a release with generated notes

1. Create a pre-release from `main` and let GitHub write the notes:

   ```bash
   git switch main && git pull
   gh release create v0.0.1 --target main --title "v0.0.1" --generate-notes --prerelease
   ```

   The command prints the release URL.
2. Open it. The notes list your merged pull requests under **Documentation** and **Other changes**, with a **Full Changelog** link at the end.

## Check your work

- `.github/CODEOWNERS`, `LICENSE`, `CHANGELOG.md` and `.github/release.yml` are on `main`.
- GitHub shows `.github/CODEOWNERS` as valid, and the pull request showed your account as the owner of `CHANGELOG.md`.
- The `v0.0.1` pre-release groups pull requests by label.

## Clean up

Keep the files; later labs add to `CHANGELOG.md`. If you want to remove the test release and its tag:

```bash
gh release delete v0.0.1 --cleanup-tag --yes
```

Nothing here costs money.

## Troubleshooting

- **CODEOWNERS isn't applied:** the file must be in `.github/`, the repository root or `docs/`, on the base branch of the pull request, and the usernames need write access. GitHub shows an error banner on the file if a line is invalid.
- **Every pull request lands in Other changes:** generated notes group by the labels on the pull requests, not on commits. Add labels before merging, or edit the release notes afterwards.
- **`gh release create` says the tag exists:** pick a new version or delete the old release with the clean-up command.
