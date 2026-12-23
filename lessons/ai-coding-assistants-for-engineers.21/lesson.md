# Secrets and data: keeping keys and customer data out of prompts and agents

A test fails only in production. To get help quickly, you paste the error, the last hundred lines of the production log and your `.env` file into the chat. The answer is useful. But the log held customer email addresses, and the `.env` file held the database password. Both have now left your machine. This page shows where secrets and customer data leak when you work with AI tools, and the habits and guards that stop it.

## Where leaks happen

With AI coding tools, secrets and personal data usually leak in four ways:

| Leak | How it happens |
|---|---|
| Pasted into chat | You paste a `.env` file, a config with a connection string, or a production log with customer data |
| Read by an agent | An agent opens `.env` or a credentials file while it explores the project |
| Printed into a transcript | An agent runs a command that prints a token, and the token is now in the session log |
| Written into code | The assistant hard-codes a key "to make it work", and the key gets committed |

A **secret** is anything that grants access: passwords, API keys, tokens, private keys, connection strings with credentials. **Customer data** is any information about real people, such as names, email addresses or order history.

## The rules

Three rules cover most cases:

- **No real secrets or customer data in prompts.** The assistant needs the shape of the problem, not the real values.
- **Use fake or masked data.** Replace a password with `<PASSWORD>`, a real email with `test.user@example.com`, real rows with invented ones.
- **Follow your company's data policy.** It says which tools are approved and which classes of data may go into them.

## Technical guards

Rules depend on people remembering. Guards work even when someone forgets:

- **Ignore and exclusion settings.** Many tools let you keep files out of the assistant's context. GitHub Copilot content exclusion is a Business and Enterprise feature and is not a security boundary, so use it as one layer, not as the only one.
- **Deny rules for agents.** Terminal agents can block reading certain paths. In Claude Code, for example, a `Read` deny rule in `.claude/settings.json` stops the agent's file tools from reading `.env` files, and a deny rule wins over any allow rule. Claude Code also applies it to shell commands it recognises, such as `cat .env`, but not to every command: a script that opens the file itself can still read it. So keep approving shell commands yourself, or use a sandbox for a hard boundary.
- **Secrets in a secret manager, not in files.** If the key is never in the repository or the working folder, no agent can read it there. Your app reads it at run time from a secret manager or from environment variables set by your platform.
- **Agents never get production credentials.** An agent working on code needs test values, not the keys to the live system.

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"]
  }
}
```

This example is a Claude Code `.claude/settings.json`. Other tools have their own settings; check each tool's documentation for the current names.

## Catch the mistakes that slip through

Even with rules and guards, a key will sometimes end up in a file. Catch it before it spreads:

- **Pre-commit secret scanners**, such as `detect-secrets` or `gitleaks`, run on your machine and stop a commit that contains something that looks like a key.
- **Secret scanning** on the repository finds keys in pushed code and in history.
- **Push protection**, for example on GitHub, blocks a push that contains a recognised secret before it reaches the server.

## If a secret leaks

Order matters. Do it in this order:

1. **Revoke and rotate the secret first.** Make the old one stop working and issue a new one. Until you do, anyone who saw it can use it.
2. **Update the places that use it** with the new value, from the secret manager.
3. **Then clean up**: remove the key from the code, and from Git history if your team's process asks for it.

Deleting the chat, or rewriting history, does not make a leaked key safe. Someone may already have a copy. Only revoking it does.

## Plans, retention and training

What happens to your prompts depends on the tool and the plan. Business and enterprise plans usually add admin controls and stronger data commitments, such as not training on your code. Before you use a tool at work, find out what it keeps, for how long, and whether your data may be used for training. Terms change, so check the vendor's current terms and trust documentation rather than relying on memory.

## Try it

1. Open your lab repository and check that `.gitignore` lists `.env`.
2. Find the setting in your assistant that excludes files from context or blocks an agent from reading them. Note its name and what it covers.
3. Write a prompt about a failing database connection that uses only placeholders: `<PASSWORD>`, `db.example.com` and an invented sample row.
4. Install a pre-commit secret scanner such as `detect-secrets` and run `detect-secrets scan` in the repository.
5. Clean up: if you created a test file with a fake key, delete it.

## Common mistakes

- Pasting a whole `.env` file or production log "just this once".
- Assuming a content exclusion setting makes it safe to keep secrets in the repository.
- Cleaning Git history before revoking the key, which leaves a working key in someone else's copy.
- Giving an agent the same credentials you use for production.
- Assuming every plan keeps and uses your data the same way.

## Key terms

- **Secret**: a credential that grants access, such as a key, token or password.
- **Masked data**: real values replaced with placeholders or invented values.
- **Deny rule**: an agent setting that blocks a tool or path, whatever else is allowed.
- **Secret manager**: a service that stores secrets and hands them to apps at run time.
- **Push protection**: a repository check that blocks pushes containing recognised secrets.
- **Rotate**: replace a secret with a new one after revoking the old one.
