# Reading CLI output and policies in exam questions

Some exam questions show you a block of output and ask one short question about it. The block may have fifteen lines, but usually only one or two of them decide the answer. If you know where to look, these become some of the quickest marks on the exam. This page walks through the four exhibits you are most likely to meet: a token lookup, a status check, a dynamic credential read and a policy. All the values below are made up.

## Exhibit 1: `vault token lookup`

```text
$ vault token lookup
Key                  Value
---                  -----
accessor             EXAMPLEaccessorNotReal0001
creation_ttl         24h
display_name         approle
entity_id            00000000-0000-0000-0000-000000000001
explicit_max_ttl     0s
id                   hvs.EXAMPLEtokenNotReal
identity_policies    [team-readers]
num_uses             0
orphan               true
path                 auth/approle/login
period               24h
policies             [default octo-app]
renewable            true
ttl                  23h12m40s
type                 service
```

The output is shortened; real output has a few more lines, such as times and metadata. The fields that decide most questions:

| Field | How to read it |
|---|---|
| `type` | `service` or `batch`. Batch tokens can't be renewed and have no accessor |
| `ttl` | Time left now. `creation_ttl` is what it started with |
| `explicit_max_ttl` | `0s` means no hard limit is set |
| `period` | Present only on periodic tokens: each renewal resets the TTL to this value |
| `num_uses` | `0` means no use limit; any other number is a use limit |
| `orphan` | `true` means revoking its creator won't revoke it. Login tokens are orphans |
| `policies` | Policies attached to the token itself |
| `identity_policies` | Policies from the entity and its groups, checked at request time |

**Question**: the app renews this token every hour. Does it still work after 60 days? **Yes.** The deciding fields are `period 24h` and `explicit_max_ttl 0s`: a periodic token has no max TTL, so it lives as long as it is renewed in time.

## Exhibit 2: `vault status`

```text
$ vault status
Key                Value
---                -----
Seal Type          shamir
Initialized        true
Sealed             true
Total Shares       5
Threshold          3
Unseal Progress    2/3
Storage Type       raft
HA Enabled         true
```

The output is shortened; it also shows the unseal nonce and the version.

- **Sealed** `true`: the server can read its storage but not decrypt it. The command's exit code is 2.
- **Total Shares** and **Threshold**: here the Shamir defaults, 5 and 3.
- **Unseal Progress** `2/3`: two shares entered, so **one more** `vault operator unseal` is needed.
- **Seal Type** `shamir`: people unseal it. A cloud KMS type means auto-unseal, and then key holders have recovery keys, which cannot unseal.
- **Storage Type** `raft` and **HA Enabled** `true`: Integrated Storage in a cluster that supports high availability.

## Exhibit 3: a dynamic credential read

```text
$ vault read database/creds/readonly
Key                Value
---                -----
lease_id           database/creds/readonly/EXAMPLEleaseIdNotReal
lease_duration     1h
lease_renewable    true
password           EXAMPLE-not-a-real-password
username           v-approle-readonly-EXAMPLE
```

- `lease_id` is what you pass to `vault lease renew` or `vault lease revoke`. Its prefix, `database/creds/readonly`, is what `vault lease revoke -prefix` takes to revoke every credential that role issued.
- `lease_duration` `1h`: unless renewed, Vault revokes the database user after an hour.
- `lease_renewable` `true`: it can be renewed, but never past the role's or the mount's max TTL.

A KV read has no `lease_id`, because KV secrets have no lease. If an exhibit shows a KV secret, options about renewing it are wrong.

## Exhibit 4: a policy

```hcl
path "secret/data/team-a/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}

path "sys/seal" {
  capabilities = ["update"]
}
```

**Question** (choose two): which tasks fail for a token with only this policy?

1. Check the paths. `secret/data/team-a/*` covers reading and writing secrets under `team-a/` in a KV v2 engine mounted at `secret/`.
2. Look for `metadata/`. It is missing, so `vault kv list -mount=secret team-a` fails: listing needs `list` on `secret/metadata/team-a/*`.
3. Look for `sudo`. It is missing on `sys/seal`, so `vault operator seal` fails. Sealing needs `update` and `sudo`.

Reading `secret/data/team-a/app` and writing a new version both succeed.

## True/false and multiple-answer questions

- **Check each statement on its own.** Mark each one true or false before you look at the others. A statement that is mostly right but has one wrong detail is false.
- **Count how many to pick.** A multiple-answer question says how many answers it wants. Pick exactly that number.
- **Find the deciding field first.** Read the question, then go to the field that answers it, rather than reading the exhibit from the top.

## Try it

On your dev server:

1. `vault token create -policy=default -period=1h`, then `vault token lookup <token>`. Find `period`, `num_uses` and `orphan`.
2. `vault status` and `echo $?`. Compare **Sealed** with the exit code.
3. `vault token capabilities <token> secret/metadata/team-a/` shows what the new token may do on that path: only `deny`, because the default policy doesn't cover it.
4. Clean up: `vault token revoke <token>`.

## Exam tips

- Token exhibits: read `type`, `period`, `explicit_max_ttl` and `num_uses` before anything else (D3).
- Status exhibits: **Unseal Progress** and **Threshold** tell you how many keys are still needed (D7).
- Lease exhibits: the `lease_id` path is what renew, revoke and prefix revoke act on (D4).
- Policy exhibits: check `data/` vs `metadata/`, `*` only at the end, and `sudo` on root-protected paths (D2).

## Key terms

- **Exhibit**: output or configuration shown as part of an exam question.
- **Deciding field**: the one line in an exhibit that answers the question.
- **Unseal Progress**: how many key shares have been entered toward the threshold.
- **identity_policies**: policies a token gets through its entity and groups.
