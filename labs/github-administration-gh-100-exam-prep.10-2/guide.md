# Lab: Share a reusable workflow from a central repository

**Goal:** create `platform-workflows`, a central repository that holds a reusable Markdown check, release it as `v1`, and call it from `org-handbook` on every pull request, so one file serves many repositories.

**Where and cost:** your free practice organization (`<org>` below) in the browser, plus a Codespace for the checks at the end. About 15 minutes. Free: both repositories are public, so GitHub-hosted runner minutes cost nothing. The Codespace uses your personal free quota; stop it at the end.

**Before you start**

- Continue in `<org>` with the Actions policies from the previous lab. Reusable workflows from repositories owned by `<org>` are allowed by that policy, and `actions/checkout` is created by GitHub.
- `org-handbook` exists from the first lab, and its `main` branch has no ruleset (only `payments-api` is targeted).

## 1. Create the central repository and the reusable workflow

1. Open `https://github.com/organizations/<org>/repositories/new`.
2. Fill in:
   - Owner: `<org>`
   - Repository name: `platform-workflows`
   - Visibility: **Public**
   - Tick **Add a README file**
3. Select **Create repository**.
4. Select **Add file > Create new file**. Name: `.github/workflows/lint.yml` (typing `/` creates the folders).
5. Paste:

```yaml
name: Markdown check

on:
  workflow_call:
    inputs:
      strict:
        description: Fail the job when a Markdown file has no title
        type: boolean
        default: false

permissions:
  contents: read

jobs:
  markdown:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Say who is running
        run: echo "Shared check from platform-workflows, called by ${{ github.repository }}"

      - name: Check every Markdown file starts with a title
        run: |
          missing=0
          for f in $(git ls-files '*.md'); do
            if ! head -n 1 "$f" | grep -q '^# '; then
              echo "::warning file=$f::First line is not a '# ' title"
              missing=1
            fi
          done
          if [ "${{ inputs.strict }}" = "true" ] && [ "$missing" = "1" ]; then
            exit 1
          fi
          echo "Markdown check finished"
```

6. Select **Commit changes** and commit directly to `main`.

The `workflow_call` trigger is what makes this file reusable. It runs in the caller's context, so `actions/checkout` checks out the calling repository, not `platform-workflows`.

## 2. Release it as `v1`

1. In `platform-workflows`, open **Releases** (right-hand side of the Code tab) and select **Create a new release** (or **Draft a new release**).
2. Open **Choose a tag**, type `v1` and select **Create new tag: v1 on publish**. Target: `main`.
3. Release title: `v1`. Description: `First shared Markdown check.`
4. Select **Publish release**.

Expected result: the repository shows one release and one tag, `v1`.

CLI fallback (in a Codespace on `platform-workflows`):

```bash
git pull
git tag v1
git push origin v1
```

`git push` prints `* [new tag] v1 -> v1`.

## 3. Call it from `org-handbook`

1. Open `https://github.com/<org>/org-handbook` and select **Add file > Create new file**.
2. Name: `.github/workflows/docs-check.yml`
3. Paste:

```yaml
name: Docs check

on:
  pull_request:

permissions:
  contents: read

jobs:
  lint:
    uses: <org>/platform-workflows/.github/workflows/lint.yml@v1
    with:
      strict: false
```

4. Replace `<org>` with your organization's name.
5. Select **Commit changes** and commit directly to `main`.

Because `platform-workflows` is public, no extra sharing setting is needed. If it were private, you would open its **Settings > Actions > General > Access** and allow repositories in the organization.

## 4. Open a pull request and watch the shared job

1. In `org-handbook`, open `README.md` and select the pencil icon to edit it.
2. Add one line at the end, for example `Docs are checked by the platform team's shared workflow.`
3. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `docs-check-test` and select **Propose changes**.
4. Select **Create pull request**.
5. In the checks box on the pull request, wait for **Docs check / lint / markdown** (the names of the caller workflow, the calling job and the called job).
6. Select **Details**. In the run, the job graph shows the `lint` job with the called `markdown` job inside it.
7. Open the `markdown` job and expand **Set up job**. Find the line that names the reusable workflow: it shows `<org>/platform-workflows/.github/workflows/lint.yml` at `refs/tags/v1` with a commit SHA. The exact layout of the log can vary; search the log for `platform-workflows` if you do not see it at once. Expand **Say who is running** to see `called by <org>/org-handbook`.

### Check from the command line

Open a Codespace on `org-handbook` (**Code > Codespaces > Create codespace on main**) and run:

```bash
gh run list -R <org>/org-handbook --workflow "Docs check" --limit 3
id=$(gh run list -R <org>/org-handbook --workflow "Docs check" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run view "$id" -R <org>/org-handbook --log | grep -m 3 "platform-workflows"
```

The first command lists the pull request run with status `completed` and conclusion `success`. The next two take the newest Docs check run and print log lines that mention `platform-workflows`, including the `v1` ref.

## Check your work

- The **Docs check** run on your pull request shows the called workflow's `markdown` job, and it passed.
- The job log names `<org>/platform-workflows/.github/workflows/lint.yml` at tag `v1`.
- You can explain why a fix released as a moved `v1` tag would reach `org-handbook` without editing `docs-check.yml`.

## Clean up

1. Merge the pull request (**Merge pull request > Confirm merge**) or close it, and delete the `docs-check-test` branch when GitHub offers it.
2. Keep `platform-workflows` and its `v1` release: the runner lab uses this repository. Keep `docs-check.yml` in `org-handbook` too.
3. Stop the Codespace: **Code > Codespaces**, then **...** next to it and **Stop codespace**.
