# Lab: Require approval for fine-grained tokens and approve one

**Goal:** set your organization's personal access token policy so fine-grained tokens need an owner's approval and classic tokens are kept out, then create, approve, use and check the rate limit of one fine-grained token.

**Where and cost:** your free practice organization `<org>` in the browser, plus a Codespace on `org-handbook`. About 12 minutes. Free; the Codespace uses your personal free quota, so stop it at the end.

**Before you start**

- You are an owner of `<org>`, and `org-handbook` exists.
- Organization owners' own fine-grained tokens are approved automatically, so your token will not wait in **Pending requests**. To see a real request, you need a second GitHub account that is a member of `<org>` (invite it from **People > Invite member** if you have one). If you don't, follow the steps with your own account and read the pending requests page without a request on it.
- Never paste a token into an issue, a commit or a chat. Keep it in the Codespace terminal only.

## 1. Set the token policy

1. Open `https://github.com/<org>` and select **Settings**.
2. In the sidebar, under **Personal access tokens**, select **Settings**.
3. On the **Fine-grained tokens** tab:
   - Under access, select **Allow access via personal access tokens**.
   - Under approval, select **Require administrator approval**.
   - Select **Save**.
4. On the **Tokens (classic)** tab, select **Restrict personal access tokens (classic) from accessing your organizations**, then **Save**.
5. Read the **Set maximum lifetimes for personal access tokens** option on each tab and note the default. Leave it unchanged.

Expected result: both tabs show your choices. Classic tokens can still read public resources, but nothing private in `<org>`.

## 2. Create a fine-grained token

Use the second account if you have one; otherwise use your own.

1. Open **Settings** (your personal settings) **> Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**.
2. Fill in:
   - Token name: `lab-issues-reader`
   - Resource owner: `<org>`
   - Expiration: 7 days
   - Repository access: **Only select repositories**, then `org-handbook`
   - Permissions: under **Repository permissions**, set **Issues** to **Read and write** (Metadata read-only is added automatically)
3. Select **Generate token**. Copy the token now; GitHub shows it only once. From a member account, the token is created but stays pending for `<org>` until an owner approves it.

## 3. Review and approve the request

1. As the owner, open `<org>` **Settings > Personal access tokens > Pending requests**.
2. Select `lab-issues-reader`. Read the requesting user, the repository (`org-handbook` only) and the permissions (Issues: read and write, Metadata: read).
3. Select **Approve**.
4. Open **Personal access tokens > Active tokens** and find the token in the list.

If you used your own owner account, there is no request to approve: the token is active straight away. Open **Active tokens** and confirm it is listed.

## 4. Use the token and read its rate limit

1. Open `org-handbook` and select **Code > Codespaces > Create codespace on main**.
2. In the terminal, store the token in a shell variable for this session only (paste it when asked; nothing is shown):

```bash
read -s LAB_TOKEN && export LAB_TOKEN
```

3. List issues with the token:

```bash
GH_TOKEN="$LAB_TOKEN" gh api repos/<org>/org-handbook/issues --jq '.[].title'
```

Expect the titles of any open issues, or no output if there are none. `org-handbook` is public, and any token can read public resources whatever the policy, so this read works even before approval. The next step proves the approval with a write.

4. Create an issue with the token (Issues: read and write is what allows this):

```bash
GH_TOKEN="$LAB_TOKEN" gh api repos/<org>/org-handbook/issues -f title='Token lab check' --jq '.number'
```

Expect an issue number. An error such as "Resource not accessible by personal access token" means the request is not approved yet.

5. Read the token's REST budget:

```bash
GH_TOKEN="$LAB_TOKEN" gh api rate_limit --jq '.resources.core'
```

Expect JSON with `limit` (5000 for a user's token), `remaining`, `used` and `reset` (UTC epoch seconds). The `rate_limit` call itself does not use up the budget.

6. Optional: try the same write on a repository the token was not given: `GH_TOKEN="$LAB_TOKEN" gh api repos/<org>/payments-api/issues -f title='Should fail'`. Expect a 403 error such as "Resource not accessible by personal access token". (Reading `payments-api` would still work, because it is public.)

## Check your work

- The organization's token settings require approval for fine-grained tokens and restrict classic tokens.
- The token request was approved (or, as an owner, the token appears under **Active tokens**).
- The issue was created with the token, and the `rate_limit` response shows `limit` and `remaining` for the token.

## Clean up

1. Close the `Token lab check` issue in `org-handbook`.
2. In `<org>` **Settings > Personal access tokens > Active tokens**, select `lab-issues-reader` and revoke its access.
3. In the creating account's **Developer settings > Personal access tokens > Fine-grained tokens**, open `lab-issues-reader` and select **Delete**.
4. In the Codespace terminal, run `unset LAB_TOKEN`, then stop the Codespace (**Code > Codespaces > ... > Stop codespace**).
5. Keep the token policy: it is part of your organization's baseline.
