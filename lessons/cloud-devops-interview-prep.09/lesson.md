# Keep projects safe and cheap: secrets, costs and clean-up

You finish a project late at night and push it to a public repository. In the rush, a `.env` file with a cloud access key goes with it. Automated bots scan public repositories for keys all the time, so a leaked key can be found and misused quickly, and you may first hear about it from a bill or a security email. A portfolio project is meant to prove you can work safely. Keeping it free of secrets and surprise bills is part of that proof, and interviewers often ask about it.

## Never commit secrets

A **secret** is anything that grants access: API keys, cloud access keys, tokens, passwords, private keys and connection strings with passwords in them. None of them belong in a repository, public or private.

Keep them out with three habits:

- **`.gitignore`** lists files Git should never track. Add `.env` and similar files before you create them.
- **Environment variables** hold secrets at run time, so the code reads a value instead of containing it.
- **GitHub Actions secrets** store values for workflows, encrypted, under **Settings > Secrets and variables > Actions**. Workflows read them as `${{ secrets.NAME }}`, and GitHub masks them in logs.

```gitignore
# .gitignore
.env
*.pem
__pycache__/
```

```python
import os

API_KEY = os.environ.get("API_KEY")  # set in your shell or as a secret, never in the code
```

Better still, avoid secrets you don't need. A workflow that pushes an image to GitHub Container Registry can use the built-in `GITHUB_TOKEN`, which GitHub creates for each run and which expires when the job finishes, instead of a personal access token you would have to store.

```yaml
permissions:
  contents: read
  packages: write
```

## If a secret leaks

Act in this order:

1. **Revoke or rotate the secret first.** Disable the key in the provider's console and create a new one. This is the step that stops the damage.
2. **Check for misuse.** Look at the provider's activity or audit logs and billing for anything you didn't do.
3. **Remove it from the code and history.** Deleting the file in a new commit is not enough, because the secret is still in earlier commits. Tools such as `git filter-repo` rewrite history; then you force-push.
4. **Prevent a repeat.** Add the file to `.gitignore` and turn on push protection.

**Assume a pushed secret is already copied.** Forks, clones and caches may hold it, so cleaning history never replaces rotation.

## Secret scanning and push protection

GitHub has two features that help, both available for public repositories:

| Feature | What it does | When |
|---|---|---|
| **Secret scanning** | Scans the repository and its history for known secret formats and raises an alert | After the code is on GitHub |
| **Push protection** | Checks a push for known secret formats and blocks it before it lands | During the push |

When push protection blocks a push, the error names the file, the line and the type of secret. Remove the secret, amend the commit, and push again. You can bypass the block with a reason, but for a real key, don't.

Check the settings under **Settings > Advanced Security** in your repository (some accounts still show **Code security**). For public repositories, push protection for your pushes is usually on by default under your personal account's settings; check the current documentation. These features only catch known formats, so they are a safety net, not a replacement for the habits above.

## Costs: budgets and alerts

If any project uses a cloud account, set a **budget** with **alerts** before you create anything. AWS Budgets, Azure Cost Management budgets and Google Cloud Billing budgets all send an email when spending passes a threshold you choose.

**An alert is not a spending cap.** It tells you; it does not stop resources. You still have to delete them. Set a low threshold, read the emails, and check the billing page after each session.

## Prefer free tiers that stop by themselves

| Service | Why it suits a portfolio |
|---|---|
| GitHub Codespaces | A free monthly allowance for personal accounts; a codespace stops after a period of inactivity (30 minutes by default) |
| GitHub Actions | Free for public repositories on standard GitHub-hosted runners |
| GitHub Pages | Free for public repositories |
| GitHub Container Registry | Free for public packages |

One catch: a **stopped** codespace still uses storage. Delete codespaces you no longer need from **github.com/codespaces**. Check your usage under your account's billing settings.

## A "Costs and clean-up" section in every README

Every project README should end with what it costs and how to remove it. It protects anyone who tries your project, and it shows a reviewer you think like an operator.

```markdown
## Costs and clean-up
- Runs in GitHub Codespaces and GitHub Actions on a public repository: no cost within the free allowance.
- The image in GitHub Container Registry is public and free to keep.
- To remove everything: delete the codespace, delete the package under Packages, then delete the repository.
- Optional cloud deployment: set a budget alert first; run `terraform destroy` when you finish.
```

## A worked example

Vikram adds an optional cloud deployment to his project. Before writing any Terraform, he creates a budget with an email alert at a low amount. He stores no keys in the repository: the pipeline only runs `terraform fmt -check` and `terraform validate`, which need no credentials. He deploys from his own machine, takes screenshots, runs `terraform destroy`, and confirms on the billing page that nothing is left. His README's "Costs and clean-up" section lists each step. In an interview, this becomes a story about cost awareness.

## Try it

1. Open a project repository and add a `.gitignore` with `.env` in it, then commit.
2. Search the repository for words such as `key`, `token` and `password` and check nothing real is committed.
3. Open **Settings > Advanced Security** and check that secret scanning and push protection are on.
4. Add a "Costs and clean-up" section to the README.
5. Open **github.com/codespaces** and delete any codespace you no longer need. That is the clean-up step for this exercise.

## Common mistakes

- Deleting a leaked key from the latest commit and thinking it is gone.
- Cleaning history before revoking the key.
- Treating a budget alert as a cap and leaving resources running.
- Keeping old codespaces that still use storage.
- A README with no way to remove what the project creates.

## Key terms

- **Secret:** a value that grants access, such as a key, token or password.
- **Rotation:** replacing a secret with a new one and disabling the old one.
- **Secret scanning:** GitHub's detection of known secret formats in a repository.
- **Push protection:** a check that blocks pushes containing known secret formats.
- **Budget alert:** a notification when spending passes a threshold; it does not stop spending.
