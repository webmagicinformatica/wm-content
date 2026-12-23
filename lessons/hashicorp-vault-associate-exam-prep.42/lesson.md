# Disaster recovery replication vs performance replication

octo-app's Vault cluster runs in one region. Two worries keep coming up. What happens if that whole region goes offline? And why are reads slow for the team on another continent? Vault has an answer to each, and they are two different kinds of replication. The exam often gives you a scenario and asks which kind fits, so the differences matter.

## What replication is

**Replication** copies data from one Vault cluster, the **primary**, to one or more other clusters, the **secondaries**. Each cluster has its own nodes, its own storage and its own high availability; replication runs between clusters, usually in different regions, and it is asynchronous.

- Replication is a **Vault Enterprise** feature. Vault Community Edition doesn't have it.
- HCP Vault Dedicated offers replication in some tiers. Check the current HCP documentation for which ones.
- There are two kinds: **disaster recovery (DR) replication** and **performance replication**.

## Disaster recovery replication

A **DR secondary** is a **warm standby** for the whole primary cluster.

- It receives **everything**: configuration, policies, secrets engines and their data, and also **tokens and leases**.
- Because tokens and leases are copied too, apps can keep using their existing tokens after a failover, and leases are still tracked and revoked on time.
- It **does not serve client requests**. It sits idle until you **promote** it to be the new primary.
- Promoting it needs a **DR operation token**. You generate that token on the DR secondary with a quorum of unseal key holders, or recovery key holders if the cluster uses auto-unseal, in the same way as generating a root token.

Use DR replication for **business continuity**: when a region, a data centre or the primary cluster is lost.

## Performance replication

A **performance secondary** is a working cluster that serves clients near it.

- It receives configuration, policies, secrets engines and secrets from the primary.
- It keeps **its own tokens and leases**. A token issued by the primary is not valid on a performance secondary; clients log in to the secondary they use. The one exception: orphan batch tokens created on the primary also work on performance secondaries.
- It answers **reads locally**. Requests that would change replicated data are **forwarded to the primary**.
- Dynamic secrets that a secondary issues have leases on that secondary.
- Data that must stay in one region can stay there:
  - a **local mount**, enabled with `vault secrets enable -local ...`, is never replicated to other clusters;
  - a **paths filter** on the primary controls which mounts a particular secondary receives.

Use performance replication for **scale and latency**: serving apps in several regions without every request crossing the world.

## Side by side

| | DR replication | Performance replication |
|---|---|---|
| Purpose | Business continuity, failover | Scale and lower latency in other regions |
| Tokens and leases | Copied from the primary | Its own; not shared with the primary |
| Serves clients | No, not until promoted | Yes, straight away |
| Writes | None until promoted | Forwarded to the primary for replicated data |
| Region-only data | Not applicable | Local mounts and paths filters |
| Edition | Vault Enterprise | Vault Enterprise |

Many designs use **both**: a primary with a DR secondary in another region, plus performance secondaries near users. A performance secondary can also have its own DR secondary.

## Setting it up, in outline

The pattern is the same for both kinds; only the path changes (`sys/replication/dr/...` or `sys/replication/performance/...`). On an Enterprise primary:

```bash
# Turn on DR replication on the primary
vault write -f sys/replication/dr/primary/enable

# Create an activation token for a new secondary called dr-east
vault write sys/replication/dr/primary/secondary-token id="dr-east"
```

The second command returns a wrapping token. On the cluster that will become the DR secondary:

```bash
vault write sys/replication/dr/secondary/enable token="<wrapping token from the primary>"
```

Enabling a secondary **replaces its existing data** with the primary's. To fail over, you generate a DR operation token on the secondary and promote it:

```bash
vault write sys/replication/dr/secondary/promote dr_operation_token="<DR operation token>"
```

For the exam you need what each type does, not every flag. Check the current documentation before you run these against a real cluster.

## Worked example

octo-app's primary cluster runs in Mumbai.

- The business asks for a way to keep serving if the Mumbai region fails. The answer is a **DR secondary** in another region. It sits idle with a full copy, tokens included. When Mumbai fails, the key holders generate a DR operation token and promote it, and apps reconnect with the tokens they already have.
- A team in Frankfurt complains that secret reads are slow. The answer is a **performance secondary** in Frankfurt. Apps there log in to it and read locally. A KV mount holding data that must stay in India is enabled as a local mount on the primary, so it is never copied to Frankfurt.

## Try it

Replication needs Vault Enterprise, so you can't run it on the dev server. Instead, classify these on paper, then check your answers against the table above:

1. A standby cluster that must take over with existing tokens still working.
2. Apps in a second region that need low-latency reads.
3. Customer data that must never leave one region.
4. A cluster that must not answer any client until an incident is declared.

Answers: DR; performance; a local mount or a paths filter with performance replication; DR. Nothing to clean up.

## Exam tips

- Replication of either kind needs Vault Enterprise (or an HCP Vault Dedicated tier that includes it), never Community Edition.
- DR secondaries copy tokens and leases but serve no clients until promoted.
- Performance secondaries serve local clients and keep their own tokens and leases.
- Promoting a DR secondary needs a DR operation token from a quorum of unseal or recovery key holders.

## Key terms

- **Primary**: the cluster that replication copies from.
- **DR secondary**: a warm standby with a full copy, including tokens and leases, that serves nothing until promoted.
- **Performance secondary**: a cluster that serves its own clients, with its own tokens and leases.
- **DR operation token**: the token needed to promote or manage a DR secondary.
- **Local mount**: a mount that is never replicated to other clusters.
- **Paths filter**: a rule on the primary that limits which mounts a secondary receives.
