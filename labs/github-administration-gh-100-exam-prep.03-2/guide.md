# Lab: Trace a request through authentication and authorization

**Goal:** see GitHub's two gates in action. You will create a read-only fine-grained personal access token, use it to read a repository (allowed), try to create an issue with it (refused), then repeat the write with your own CLI login (allowed), and explain which layer made the decision.

**Where and cost:** your free practice organization (`<org>`) in the browser and your `org-handbook` Codespace from the first lab. About 12 minutes. The token is free. The Codespace uses your personal free Codespaces quota, so stop it at the end.

## Before you start

- Continue in your `org-handbook` Codespace from the first lab, where the GitHub CLI is signed in as you.
- You are an owner of `<org>`, so your own **role** on `org-handbook` is admin. Keep that in mind: it is the second circle of the overlap.
- Never paste a token into chat, a file you commit, or an issue. You will type it only into a hidden terminal prompt.

## 1. Create a read-only fine-grained token

1. Select your profile picture > **Settings** > **Developer settings** (bottom of the sidebar) > **Personal access tokens** > **Fine-grained tokens**.
2. Select **Generate new token** and fill in:
   - **Token name:** `lab-read-only`
   - **Resource owner:** `<org>`
   - **Expiration:** **7 days**
   - **Repository access:** **Only select repositories**, then choose `org-handbook`
   - **Permissions > Repository permissions > Contents:** **Read-only** (**Metadata: Read-only** is added automatically)
   - Leave every other permission at **No access**, including **Issues**.
3. Select **Generate token** and copy the token now. GitHub shows it only once.
4. If the token page says the token is **pending** approval, open `<org>` **Settings > Personal access tokens > Pending requests** and approve it. As an organization owner your own request may already be approved; check the current documentation for your organization's policy.

## 2. Read the repository with the token

1. Open the Codespace (github.com/codespaces > your `org-handbook` codespace) and open a terminal.
2. Store the token in a shell variable without showing it on screen. Paste the token and press Enter; nothing is printed:

```bash
read -rs FG_TOKEN && export FG_TOKEN
```

3. Call the API as the token. `GH_TOKEN` takes priority over any other sign-in for this one command:

```bash
GH_TOKEN="$FG_TOKEN" gh api repos/<org>/org-handbook --jq '{full_name, permissions}'
```

Expect the repository name. If a `permissions` block appears, it shows `admin`, `maintain`, `push`, `triage` and `pull` as `true`: it describes **your account's role** on the repository, not the token's permissions. Authentication worked: GitHub knows the request comes from you.

## 3. Try to write with the same token

1. Try to create an issue with the GitHub CLI:

```bash
GH_TOKEN="$FG_TOKEN" gh issue create -R <org>/org-handbook --title "Token test" --body "This should be refused"
```

Expect an error that says the resource is **not accessible by personal access token**. No issue is created.

2. Try the same through the REST API and look at the response headers:

```bash
GH_TOKEN="$FG_TOKEN" gh api -i repos/<org>/org-handbook/issues -f title="Token test" -f body="This should be refused"
```

Expect `HTTP/2.0 403` at the top, a header `X-Accepted-Github-Permissions` that names `issues=write` (it may list more than one acceptable permission), and the message "Resource not accessible by personal access token". The header tells you which permission the token would need.

## 4. Compare with your own login

1. Switch back to your own CLI sign-in from the first lab and check it:

```bash
unset GITHUB_TOKEN
gh auth status
```

Expect "Logged in to github.com account" with your handle and the token's scopes listed (for example `repo` and `admin:org`).

2. Create the issue with that login:

```bash
gh issue create -R <org>/org-handbook --title "Token test" --body "Created with my own login"
```

Expect a link to the new issue, such as `https://github.com/<org>/org-handbook/issues/1`.

3. Close it again, replacing `<number>` with the number at the end of the link:

```bash
gh issue close <number> -R <org>/org-handbook
```

4. Write down your explanation. It should match this:
   - **Authentication** succeeded both times: both tokens belong to you.
   - **Your role** (admin) allows creating issues both times.
   - The **fine-grained token's permissions** (Contents: read only, no Issues) refused the write. Effective access is the overlap of the token and the role, so the token layer said no.

## Check your work

- The read call in step 2 returned the repository's JSON.
- The write calls in step 3 failed with a 403 "not accessible by personal access token" error.
- The same write with your own login in step 4 worked.
- You can say which layer refused the write: the token's permissions, not your role.

## Clean up

1. Delete the token: **Settings > Developer settings > Personal access tokens > Fine-grained tokens**, open `lab-read-only` and select **Delete**.
2. Remove it from the terminal: run `unset FG_TOKEN`.
3. Stop the Codespace: **Codespaces** menu (bottom left of the editor) > **Stop Current Codespace**. Keep the Codespace itself and your CLI sign-in for later labs.
