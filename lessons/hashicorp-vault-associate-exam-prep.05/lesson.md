# Sealed and unsealed: Shamir key shares, initialisation and the first root token

A Vault server restarts at three in the morning after a host patch. The process is running, the storage is fine, and yet every application that asks for a secret gets an error. Nothing is broken. Vault has simply come back **sealed**, and it is waiting for people to unseal it. This page explains why that happens and how initialisation, unsealing and sealing work.

## Why Vault starts sealed

Vault's data is encrypted with keys protected by the **root key**, and the root key is stored encrypted by the **unseal key**. Vault never writes the unseal key to disk. So when a server starts, it can reach its storage but cannot decrypt anything. That state is called **sealed**.

In the sealed state Vault refuses almost every request. Only a few system endpoints answer, such as the seal status and the endpoints used to initialise and unseal it. With Shamir seals, people must unseal each server after every start. With **auto-unseal** (the next topic), the server asks a trusted service to decrypt the root key and unseals itself.

## Initialisation: once per cluster

A new server with empty storage is **not initialised**. You initialise it once:

```bash
vault operator init -key-shares=5 -key-threshold=3
```

Initialisation:

1. creates the root key and the keyring
2. creates the unseal key and splits it with **Shamir's secret sharing** into key shares
3. prints the **unseal keys** (the shares) and an **initial root token**

The defaults are **5 key shares** and a **threshold of 3**, so the flags above only make the defaults visible. Any 3 of the 5 shares can rebuild the unseal key. Fewer than 3 reveal nothing about it.

Vault prints the shares and the initial root token **once**. It does not store them in a form it can show again. Copy them somewhere safe immediately. If you lose enough shares to fall below the threshold, nobody can unseal Vault again, and the data is lost.

`vault operator init` also accepts `-pgp-keys` and `-root-token-pgp-key`, so each share and the root token come out encrypted with a different person's PGP public key. Then the person running init never sees the plain shares.

## Unsealing: reaching the threshold

Each key holder runs:

```bash
vault operator unseal
```

The command prompts for a share without echoing it. After each share, Vault reports `Unseal Progress`, for example 1/3, then 2/3. When the threshold is reached, Vault rebuilds the unseal key, decrypts the root key, keeps the root key in memory and reports `Sealed false`. The shares can be entered from different computers by different people; the progress is kept on the server.

`vault status` shows the state at any time: `Initialized`, `Sealed`, `Total Shares`, `Threshold` and `Unseal Progress`. Its exit code is 2 while Vault is sealed.

## Sealing: the emergency brake

```bash
vault operator seal
```

Sealing throws away the decrypted root key from memory. Vault stops serving requests until it is unsealed again with the threshold of shares. Use it in an emergency, for example if you suspect an intrusion.

Sealing requires a token with the `sudo` capability on the path `sys/seal`. The root token has it; ordinary application tokens should not.

## Rekeying: changing the shares

People leave and teams change. `vault operator rekey` creates a new unseal key and new shares, and can change the number of shares and the threshold. It needs the threshold of the **current** shares to authorise it, and it also accepts PGP keys for the new shares. Rekeying does not change the data encryption key; that is `vault operator rotate`.

The goal of all this is that **no single person can unseal Vault**. Give each share to a different person, ideally PGP-encrypted, and choose a threshold that survives holidays and departures.

## High availability clusters

In a cluster, each node is its own Vault server process with its own memory. Unsealing one node does **not** unseal the others. With Shamir seals, the active node and every standby node must each be unsealed, or a standby cannot take over when the active node fails. This is one of the main reasons production clusters use auto-unseal.

## Worked example

On the lab server you run `vault status`: `Initialized false`, `Sealed true`. You run `vault operator init -key-shares=5 -key-threshold=3` and save the output. Three unseal commands later, `vault status` shows `Sealed false`. You log in with the initial root token. Then you restart the container, and `vault status` shows `Sealed true` with progress 0/3 again: the root key existed only in memory.

## Try it

1. Do the lab on initialising and unsealing a server-mode Vault.
2. Watch `Unseal Progress` after each share.
3. Restart the server and confirm it comes back sealed.
4. Clean up as the lab describes; keep the init output until the lab says to delete it.

## Exam tips

- Defaults: 5 key shares, threshold 3.
- `vault operator init` prints the unseal keys and the initial root token once.
- After a restart, a server with Shamir seals is sealed until the threshold of shares is entered again.
- Sealing needs `sudo` on `sys/seal`.
- In an HA cluster with Shamir, every node, standbys included, must be unsealed.

## Key terms

- **Initialisation**: the one-time step that creates the root key and the unseal key shares.
- **Shamir's secret sharing**: an algorithm that splits a key into shares so that any threshold number of them rebuilds it.
- **Key share / unseal key**: one part of the split unseal key.
- **Threshold**: how many shares are needed to unseal.
- **Initial root token**: the token printed by init, with every permission.
- **Rekey**: replacing the unseal key and its shares.
