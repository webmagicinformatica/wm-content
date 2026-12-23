# Shamir and unsealing in a production cluster

It's two in the morning. A kernel update reboots all five nodes of your Vault cluster, and every one of them comes back sealed. Until they are unsealed, no app can read a secret. Who gets woken up? The answer depends on how you set up the seal, and on how well you planned who holds the keys.

## Shamir unsealing, node by node

With the default **Shamir seal**, Vault's root key (formerly called the master key) is split into **key shares** at init. By default there are **5 shares with a threshold of 3**: any three shares rebuild the root key and unseal Vault.

In a cluster this has two consequences:

- **Each node unseals on its own.** Unsealing one node doesn't unseal the others. Every node needs three shares entered with `vault operator unseal`.
- **Every restart seals the node again.** Rolling upgrades, reboots, crashes and power cuts all end with sealed nodes.

A sealed standby can't take over from the active node, so a cluster with sealed nodes has less protection than it looks. With five nodes and a threshold of three, one full restart means fifteen unseal operations, by people who must be reachable at any hour.

## Auto-unseal

Most production clusters use **auto-unseal**. Instead of splitting the root key among people, Vault encrypts it with a key held in a trusted external service, configured with a `seal` block:

- **Cloud KMS**: AWS KMS (`seal "awskms"`), Azure Key Vault (`seal "azurekeyvault"`) and Google Cloud KMS (`seal "gcpckms"`). Available in Community Edition.
- **Transit**: another Vault cluster's transit engine (`seal "transit"`).
- **HSM**: a hardware security module over PKCS #11 (`seal "pkcs11"`). This is a **Vault Enterprise** feature.

When a node starts, it asks the KMS or HSM to decrypt the root key and unseals by itself. Nobody is paged.

Two things change with auto-unseal:

- At init you get **recovery keys** instead of unseal keys (`vault operator init -recovery-shares=5 -recovery-threshold=3`). **Recovery keys cannot unseal Vault.** They are used for quorum operations: generating a new root token, generating a DR operation token and rekeying the recovery keys.
- **The KMS key becomes critical.** If it is deleted, disabled or unreachable, Vault can't unseal. Protect it with the cloud provider's access controls and deletion safeguards.

## Key custody

Shamir only protects you if the shares are spread out and well kept:

- **Different people hold different shares**, so no one person can unseal Vault or generate a root token alone. Spread them across teams and time zones so three can always be reached.
- **PGP-encrypt the shares at init.** Pass one PGP public key per share; Vault encrypts each share to its holder, so the shares never appear in plain text. You can do the same for the initial root token:

```bash
vault operator init -key-shares=5 -key-threshold=3 \
  -pgp-keys="asha.asc,ravi.asc,lin.asc,omar.asc,mei.asc" \
  -root-token-pgp-key="asha.asc"
```

- **Keep shares offline**, for example in a password manager vault or a safe, never in a chat, ticket or shared drive.
- **Rekey when a holder leaves.** `vault operator rekey` creates a new root key and a new set of shares; the old shares stop working. It needs a quorum of the current holders:

```bash
vault operator rekey -init -key-shares=5 -key-threshold=3
vault operator rekey -nonce=<nonce from the init step>   # each holder, once
```

With auto-unseal, rekey the recovery keys with `-target=recovery`. Don't confuse rekey with `vault operator rotate`, which rotates the encryption key that protects data, not the shares.

## The root token and break glass

- The **initial root token** from init is for first setup only. Once auth methods and admin policies are in place, **revoke it** (`vault token revoke <token>`).
- When you truly need root again, **`vault operator generate-root`** is the break-glass route. One person starts it with `-init`, which prints a nonce and a one-time password (OTP). A quorum of unseal key holders, or recovery key holders with auto-unseal, each submit a share. The result is an encoded token that the starter decodes with the OTP. Revoke that root token as soon as the work is done.

## Monitoring the seal

- `vault status` exits with **code 2 when Vault is sealed** (0 when unsealed, 1 on an error), which is easy to check in a script.
- `GET /v1/sys/health` returns **200** on an unsealed active node, **429** on an unsealed standby and **503** when the node is sealed. Load balancers and monitoring tools use it.
- **Alert on any sealed node**, and watch which node is the leader (`vault status` shows `HA Mode` and the active node's address). A leader that keeps changing needs a person to look.

## Worked example

octo-app's five-node cluster runs in AWS with `seal "awskms"`. A kernel update reboots the nodes one by one; each asks AWS KMS to decrypt its root key and unseals alone. Five recovery key holders, PGP-encrypted at init, are needed only for generate-root or a DR operation token. When one holder leaves the company, the team runs a recovery key rekey the same week.

## Try it

Use the dev server `vault-lab` (port 8200). It uses Shamir with a single key share, which is enough to see the behaviour.

1. Check the health endpoint and the status exit code:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
curl -s -o /dev/null -w '%{http_code}\n' $VAULT_ADDR/v1/sys/health
vault status > /dev/null; echo $?
```

Expect `200` and `0`.
2. Find the dev server's unseal key with `docker logs vault-lab 2>&1 | grep 'Unseal Key'`. Seal the server with `vault operator seal` and run both commands from step 1 again. Expect `503` and `2`. Then run `vault operator unseal` and paste the key: one share is the threshold on a dev server.
3. Start and cancel a root token generation to see the break-glass flow: `vault operator generate-root -init` prints a nonce and an OTP; `vault operator generate-root -cancel` cancels it.
4. Nothing to clean up, as long as `vault status` shows `Sealed false` again. Keep the dev server running.

## Exam tips

- With Shamir, every node must be unsealed separately after every restart.
- Recovery keys can't unseal Vault; they authorise quorum operations such as generate-root.
- HSM auto-unseal is Enterprise; cloud KMS auto-unseal is in Community Edition.
- Revoke the initial root token; use `vault operator generate-root` when you need one again.

## Key terms

- **Key share**: one piece of the Shamir-split root key; the threshold number rebuilds it.
- **Auto-unseal**: unsealing with a KMS, HSM or transit key instead of people.
- **Recovery keys**: quorum keys issued with auto-unseal; they can't unseal.
- **Rekey**: replacing the root key and its shares, for example when a holder leaves.
- **Generate root**: the quorum-based way to create a new root token.
