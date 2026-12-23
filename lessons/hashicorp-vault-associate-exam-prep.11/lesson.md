# Entities, aliases and groups: one identity across auth methods

Asha is a support engineer. On Monday she signs in to Vault with single sign-on through OIDC. On Tuesday she uses a userpass account set up for an old tool. On Wednesday she logs in with GitHub. To Vault, without any extra setup, those are three different clients with three different sets of policies. If Asha changes teams, you have to find and update all three. The identity secrets engine fixes this by linking the logins to one identity.

## The identity secrets engine

Vault has a built-in **identity** secrets engine, mounted at `identity/`. It is always there and cannot be disabled. It keeps track of who the clients are, across every auth method. Its main objects are entities, aliases and groups.

## Entities and aliases

- An **entity** represents one person or one workload. It has a name, an ID, optional metadata and optional policies.
- An **alias** links one account in one auth method mount to an entity. It has a name (the login name on that mount, such as `asha`), the mount's **accessor** and the entity's ID (`canonical_id`).

One entity can have many aliases, but only **one alias per mount**. So Asha's entity can have one alias on `auth/oidc/`, one on `auth/userpass/` and one on `auth/github/`, and every login through any of them resolves to the same entity.

When a client logs in and no alias matches, Vault creates an entity and an alias for it automatically, with a generated name such as `entity_1a2b3c4d`. That is why a token from a fresh login already shows an `entity_id`. To join logins together, you create the entity yourself and add aliases that point to it.

## Where a token's policies come from

A token can get policies from three places:

| Source | Shown in the token as | When it is applied |
|---|---|---|
| The auth method (user, role) | `policies` / `token_policies` | Fixed when the token is created |
| The entity | `identity_policies` | Checked at request time |
| The entity's groups | `identity_policies` | Checked at request time |

The token's effective permissions are the union of all of them. Identity policies are worked out each time the token is used. If you add a policy to Asha's group, her existing tokens get it on their next request; she doesn't have to log in again.

## Groups

A **group** collects entities, and other groups, so you can grant policies once for many people.

| | Internal group | External group |
|---|---|---|
| Who manages membership | You, in Vault | An external identity provider |
| How members are added | `member_entity_ids` and `member_group_ids` | A **group alias** maps a group from LDAP, OIDC or GitHub teams |
| Typical use | Small teams, workloads, groups defined only in Vault | Mirror directory groups so joiners and leavers are handled there |

Groups can contain groups. A member of a subgroup gets the policies of the groups above it, so policies are inherited down the tree. For example, a `support-l2` group inside `support` gives its members both groups' policies.

## The commands

```bash
# 1. Create the entity and keep its ID
vault write identity/entity name=asha metadata=team=support
ENTITY_ID=$(vault read -field=id identity/entity/name/asha)

# 2. Find the userpass mount's accessor and link a login to the entity
USERPASS_ACCESSOR=$(vault auth list -format=json | jq -r '."userpass/".accessor')
vault write identity/entity-alias name=asha \
    canonical_id="$ENTITY_ID" mount_accessor="$USERPASS_ACCESSOR"

# 3. Create an internal group with the entity as a member
vault write identity/group name=support type=internal \
    policies=support member_entity_ids="$ENTITY_ID"
```

The entity's ID is also printed when you create it. For an external group, create the group with `type=external`, then write `identity/group-alias` with the name of the group in the provider, the provider mount's accessor and the group's ID as `canonical_id`.

In the UI, entities and groups are under **Access control** (called **Access** in Vault 1.19): **Entities** lists each entity with its aliases and policies, and **Groups** lists each group with its members. Menu names can change between Vault versions; if you can't find them, check the current documentation.

## Why it matters

Without identity, access is attached to each login. With identity, it is attached to the person or workload. One group membership grants Asha access whichever way she logs in, and removing her from the group removes it everywhere, at once. Templated policies can also use the entity's name or an alias's name to give each person their own path.

## Try it

1. On the dev server, create an entity: `vault write identity/entity name=demo-user`.
2. Read it back: `vault read identity/entity/name/demo-user`. Note `id` and the empty `aliases`.
3. Create a group: `vault write identity/group name=demo-team type=internal policies=default member_entity_ids=$(vault read -field=id identity/entity/name/demo-user)`.
4. Read the group with `vault read identity/group/name/demo-team` and find the entity's ID in `member_entity_ids`.
5. Clean up: `vault delete identity/group/name/demo-team` and `vault delete identity/entity/name/demo-user`.

## Exam tips

- An **entity** is one person or workload; an **alias** links one account on one auth mount to it. One alias per mount per entity.
- Aliases name the mount by its **accessor** (`mount_accessor`), not by its path.
- A token shows `policies` (from the auth method) and `identity_policies` (from the entity and its groups). Identity policies are checked at request time, so changes apply to existing tokens.
- **Internal** groups: you add members in Vault. **External** groups: membership comes from LDAP, OIDC or GitHub teams through a **group alias**.
- Policies on a parent group are inherited by its subgroups' members.

## Key terms

- **Identity secrets engine**: the built-in engine at `identity/` that stores entities and groups.
- **Entity**: one person or workload, across all auth methods.
- **Entity alias**: the link between one auth method account and an entity.
- **Internal group**: a group whose members are set in Vault.
- **External group**: a group whose membership comes from an identity provider through a group alias.
- **Identity policies**: policies a token gets from its entity and groups, evaluated at request time.
