# Token hierarchy and orphan tokens

An operator, Ravi, uses his admin token to create a token for octo-app's long-running worker. Months later, Ravi leaves the company and his token is revoked. The next morning, the worker can't read its secrets. What happened? The worker's token was a **child** of Ravi's token, and revoking a parent revokes its children. This is the token hierarchy, and the way out of it is an **orphan token**.

## Tokens form a tree

When one token creates another, the new token is its **child**, and the creator is its **parent**. The child can create children of its own, so tokens form a tree.

The rule that matters:

- **Revoking a parent revokes all of its children**, their children, and so on down the tree.
- The **leases** those tokens created, such as dynamic database credentials, are revoked with them.

The same happens when a parent **expires**. That is useful for cleaning up. If a CI job's token creates short-lived tokens for its steps, revoking the job's token removes everything it made. But it is a trap for anything that must outlive its creator.

## Orphan tokens

An **orphan token** has no parent. It is the root of its own tree. When the token that created it is revoked or expires, the orphan is **not** affected. It lives until its own TTL runs out, or until someone revokes it directly.

A lookup shows this in the `orphan` field: `true` for an orphan, `false` for a child.

## How orphans are made

There are three ways:

1. **`vault token create -orphan`**. This uses `auth/token/create` with no parent. It needs `sudo` on `auth/token/create`, or a root token.
2. **The `create-orphan` endpoint**. A policy with `update` on `auth/token/create-orphan` lets a token create orphans without `sudo`:

   ```bash
   vault write auth/token/create-orphan policies=octo-app ttl=1h
   ```

3. **A token role with `orphan=true`**. Every token created through that role is an orphan, with no `sudo` needed:

   ```bash
   vault write auth/token/roles/worker allowed_policies=octo-app orphan=true
   vault token create -role=worker -policy=octo-app
   ```

And one way you get them without asking: **logins through auth methods**. When asha logs in with userpass or octo-app logs in with AppRole, the token Vault returns has no parent. Each login starts its own tree, so a login token is an orphan in that sense. Revoking another user's token never revokes it.

## Revoking a token but keeping its children

`vault token revoke` normally revokes the whole branch. You can choose otherwise with `-mode=orphan`:

```bash
vault token revoke -mode=orphan <token>
```

This revokes only that token. Its children survive and become orphans. This mode needs `sudo` or root, because it uses the `auth/token/revoke-orphan` endpoint. Use it when you must revoke a token urgently but can't afford to break everything it created.

## A worked example

Picture this tree:

- Ravi's admin token
  - CI token (child)
    - step token (grandchild)
  - worker token (created with `-orphan`, so no parent)

Revoke Ravi's token with a normal revoke:

| Token | After the revoke |
|---|---|
| Ravi's admin token | revoked |
| CI token | revoked, because its parent was |
| step token | revoked, because its grandparent was |
| worker token | still valid: it is an orphan |

If Ravi's token had been revoked with `-mode=orphan`, the CI token would survive as a new orphan, and its step token would stay its child.

## When to use an orphan, and the risk

Use an orphan when a token must **survive the token that created it**:

- a long-running service whose token an operator created by hand;
- a token handed to another system that manages its own lifetime;
- tokens issued by a tool whose own token rotates often.

The risk is the flip side. Orphans don't disappear with their creator, so **nothing cleans them up for you** except their TTL. Track them (keep their accessors), give them sensible TTLs or periods, and revoke them on their own when they are no longer needed.

## Try it

On your dev server (`VAULT_TOKEN=root`):

1. Create a parent with permission to make tokens. Write a small policy and use it:
   `vault policy write token-maker - <<< 'path "auth/token/create" { capabilities = ["create", "update"] }'`
   then `vault token create -policy=token-maker -policy=octo-app -ttl=1h`.
2. With the parent's token in `VAULT_TOKEN`, create a child: `vault token create -policy=octo-app -ttl=30m`.
3. As root again, create an orphan: `vault token create -orphan -policy=octo-app -ttl=30m`.
4. Look up each and compare `orphan`.
5. Revoke the parent with `vault token revoke <parent>`. Look up the child (gone) and the orphan (still valid).
6. Clean up: `vault token revoke <orphan>` and `vault policy delete token-maker`.

## Exam tips

- Revoking a parent revokes all its children and their leases. An orphan is not revoked when its creator is.
- `-orphan` needs `sudo` on `auth/token/create` or root; `auth/token/create-orphan` needs only `update`.
- A token role with `orphan=true` issues orphans to anyone allowed to use the role.
- `vault token revoke -mode=orphan` revokes one token and turns its children into orphans.
- Orphans must be tracked and revoked on their own.

## Key terms

- **Parent token**: the token that created another token.
- **Child token**: a token created by another token; revoked when its parent is.
- **Orphan token**: a token with no parent, the root of its own tree.
- **`-mode=orphan`**: a revoke that keeps the token's children as orphans.
