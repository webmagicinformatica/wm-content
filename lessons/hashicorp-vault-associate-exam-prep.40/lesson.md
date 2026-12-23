# Cluster strategy: nodes, the active node, standbys and quorum

A single Vault server is a single point of failure. If the machine it runs on fails, every app that needs a secret starts returning errors. Production Vault therefore runs as a **cluster**: several servers, called **nodes**, that share the same data and can take over from each other. This topic covers how the nodes share the work, how a cluster survives failures, and how many nodes you need.

## One active node, the rest standbys

In high availability (HA) mode, a Vault cluster has exactly **one active node**. It handles every client request.

The other nodes are **standby nodes**. They are unsealed and ready, but they don't process requests themselves:

- If a client sends a request to a standby, the standby **forwards** it to the active node and returns the answer. This request forwarding is the default.
- If forwarding is turned off, the standby **redirects** the client to the active node's address instead.
- If the active node fails or steps down, a standby **takes over** and becomes the new active node. Clients carry on after a short pause.

Each node must be unsealed separately. A standby that is still sealed can't take over.

## Integrated Storage and Raft

With Integrated Storage (storage type `raft`), every node keeps its own copy of Vault's data, and the nodes agree on changes with the **Raft consensus protocol**:

- One node is the **leader**; the others are **followers**. With Integrated Storage, the Raft leader is also Vault's active node.
- Every write goes to the leader, which copies it to the followers.
- A write is committed only when a **quorum**, a majority of the voting nodes, has stored it.
- If the leader disappears, the remaining voters elect a new one, which needs a quorum too.

The size of a quorum decides how many failures a cluster survives:

| Voting nodes | Quorum (majority) | Failures it survives |
|---|---|---|
| 1 | 1 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |

A fourth node adds no extra tolerance, because its majority is three. That is why clusters use an **odd number of voting nodes**, usually **three or five**. Five nodes survive two failures, so you can lose one node during maintenance and still survive an unexpected failure.

## Performance standby nodes (Enterprise)

Vault Enterprise adds **performance standby nodes**. Like ordinary standbys, they forward writes to the active node, but they can **answer read requests themselves**, which spreads the load of read-heavy apps across the cluster. Community Edition standbys don't do this: they forward everything.

## Placing nodes: zones and regions

- **Spread nodes across availability zones.** A common design puts five nodes in three zones, for example two, two and one. If any one zone fails, at least three of the five nodes survive, which is still a quorum.
- **Keep one cluster inside one region.** Raft needs fast, reliable links between nodes. Don't stretch one cluster across distant regions.
- **Connect regions with replication.** To serve another region or to recover from losing a whole region, build a separate cluster there and connect the clusters with replication, a Vault Enterprise feature.

## Managing Raft peers, in outline

```bash
# List the nodes, their addresses, who is leader and who votes
vault operator raft list-peers

# Join this node to an existing cluster through one of its nodes
vault operator raft join https://vault-1.example.com:8200

# Show autopilot's view of cluster health
vault operator raft autopilot state

# Remove a node that is gone for good
vault operator raft remove-peer node3
```

`list-peers` prints one row per node with its node ID, address, state (`leader` or `follower`) and whether it is a voter. Instead of running `raft join` by hand, most teams add a `retry_join` block to each node's `storage "raft"` configuration so new nodes join automatically when they start.

**Autopilot** watches the health of the Raft cluster. With dead server clean-up turned on (`vault operator raft autopilot set-config -cleanup-dead-servers=true` plus a threshold and a minimum quorum), it removes nodes that have been out of contact for too long. Check the current documentation for the exact options and which autopilot features need Enterprise.

## Worked example

octo-app's Vault runs five nodes: two in zone A, two in zone B and one in zone C. The leader is in zone A. Zone A loses power, taking two nodes with it. Three of the five voters are still up, which is a majority, so they elect a new leader, the new leader becomes the active node, and Vault keeps serving. If zone B then fails too, only one node is left. One out of five is not a quorum, so the cluster stops serving requests until enough nodes come back.

## Try it

Use the server-mode Vault `vault-server` from the seal lab (port 8210).

1. Point the CLI at it and unseal it if `vault status` shows `Sealed true` (run `vault operator unseal` three times with three keys from `~/vault-lab/server/init.txt`):

```bash
export VAULT_ADDR=http://127.0.0.1:8210
vault status
```

2. Read `HA Enabled` (true) and `HA Mode` (active). A single node is its own active node.
3. Log in with the initial root token from the same file (`vault login`), then list the peers:

```bash
vault operator raft list-peers
```

You should see one row: `node1`, state `leader`, voter `true`.
4. Run `vault operator raft autopilot state` and look for the healthy flag and the list of servers.
5. Clean up: run `rm ~/.vault-token` to remove the stored root token. Keep `vault-server` for the Integrated Storage lab.

## Exam tips

- Only the active node handles requests; standbys forward requests to it (or redirect the client) and take over if it fails.
- Raft writes need a quorum, a majority of voters: three nodes survive one failure, five survive two.
- Even numbers don't add tolerance, so use an odd number of voting nodes.
- Performance standbys that answer reads are a Vault Enterprise feature.

## Key terms

- **Active node**: the one node in a cluster that handles requests.
- **Standby node**: an unsealed node that forwards or redirects requests and can take over.
- **Raft**: the consensus protocol behind Integrated Storage; one leader, the rest followers.
- **Quorum**: a majority of voting nodes, needed for every write and every leader election.
- **Performance standby**: an Enterprise standby that answers reads locally.
- **Autopilot**: Integrated Storage's health monitoring and dead server clean-up.
