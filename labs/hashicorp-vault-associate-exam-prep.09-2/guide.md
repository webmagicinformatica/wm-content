# Lab: Build a three-node Raft cluster, then lose the leader and lose quorum

**Goal:** run three Vault servers with Integrated Storage that join one cluster by themselves (`retry_join`), see one active node and two standbys, stop the leader and watch a new one take over, then stop two nodes to see what losing quorum means. You see the cluster ideas from the exam (leader, followers, voters, quorum, failure tolerance) on your own computer.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI and `jq`. About 25 minutes. No cloud account and no cost. The three containers use about 300 MB of memory together.

## Before you start

- Do the lab "Run Vault with Integrated Storage and take a snapshot" first; it covers one Raft node. The Docker network `vault-net` from the first lab exists (`docker network ls` lists it; if not, `docker network create vault-net`).
- Ports 8221, 8222 and 8223 on your computer are free.
- TLS is disabled and one unseal key is used only because this is a lab. A real cluster uses TLS, five key shares (or auto-unseal) and three or five nodes in separate failure zones.

## 1. Configure and start three nodes

1. Write one config file per node. Each node knows the other two through `retry_join`, and advertises its own address by container name:

```bash
mkdir -p ~/vault-lab/cluster && cd ~/vault-lab/cluster
for n in 1 2 3; do
  mkdir -p node$n
  cat > node$n/vault.hcl <<EOF
storage "raft" {
  path    = "/vault/file"
  node_id = "node$n"
  retry_join { leader_api_addr = "http://vault-node1:8200" }
  retry_join { leader_api_addr = "http://vault-node2:8200" }
  retry_join { leader_api_addr = "http://vault-node3:8200" }
}
listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true
}
api_addr      = "http://vault-node$n:8200"
cluster_addr  = "https://vault-node$n:8201"
disable_mlock = true
ui            = true
EOF
done
cat node2/vault.hcl
```

`node2/vault.hcl` has `node_id = "node2"` and addresses with `vault-node2`. Port 8200 is for clients (the API); port 8201 is for traffic between nodes (Raft and request forwarding). Traffic on 8201 is always encrypted with TLS that Vault manages itself, even though the client listener has TLS turned off.

2. Start the three containers, publishing each API port on a different port of your computer:

```bash
for n in 1 2 3; do
  docker run -d --name vault-node$n --network vault-net --cap-add=IPC_LOCK -p 822$n:8200 \
    -v "$HOME/vault-lab/cluster/node$n:/vault/config" hashicorp/vault server
done
docker ps --filter name=vault-node --format '{{.Names}} {{.Ports}}'
```

Three containers, on `8221`, `8222` and `8223`.

## 2. Initialise once, unseal three times

3. Initialise the cluster through node 1. Only one node is ever initialised; the others join it:

```bash
export VAULT_ADDR=http://127.0.0.1:8221
unset VAULT_TOKEN
vault operator init -key-shares=1 -key-threshold=1 -format=json > init.json
jq -r '.unseal_keys_b64[0]' init.json > unseal.key
vault operator unseal "$(cat unseal.key)" | grep -E 'Sealed|HA Mode'
```

`Sealed false` and `HA Mode` `standby` at first; node 1 becomes active within a few seconds.

4. Unseal nodes 2 and 3. Each node keeps its own copy of the data and must be unsealed itself; the first unseal also lets it join the cluster. The loop waits until each node has reached node 1 and shows `initialized` as true, then unseals it. If it keeps waiting, press Ctrl+C and see Troubleshooting:

```bash
for n in 2 3; do
  until VAULT_ADDR=http://127.0.0.1:822$n vault status -format=json | jq -e .initialized > /dev/null; do sleep 1; done
  VAULT_ADDR=http://127.0.0.1:822$n vault operator unseal "$(cat unseal.key)" > /dev/null
done
sleep 15
export VAULT_TOKEN=$(jq -r .root_token init.json)
vault operator raft list-peers
```

```text
Node     Address             State       Voter
----     -------             -----       -----
node1    vault-node1:8201    leader      true
node2    vault-node2:8201    follower    true
node3    vault-node3:8201    follower    true
```

If Voter is still `false` for a new node, wait a few seconds more: autopilot promotes a new node to voter once it has been healthy for a short while.

## 3. Active node, standbys and forwarding

5. Look at the cluster from each node:

```bash
for n in 1 2 3; do echo "node$n:"; VAULT_ADDR=http://127.0.0.1:822$n vault status | grep -E 'HA Mode|Active Node Address'; done
vault operator raft autopilot state | grep -E 'Healthy:|Failure Tolerance|Leader'
```

Node 1 is `active`; nodes 2 and 3 are `standby` and name `http://vault-node1:8200` as the active node. Autopilot reports `Healthy: true` and `Failure Tolerance: 1`: three voters keep a quorum of two, so the cluster survives one lost node.

6. Write through the leader and read through a standby:

```bash
vault secrets enable -path=secret kv-v2
vault kv put -mount=secret octo-app/ha note=written-on-leader
VAULT_ADDR=http://127.0.0.1:8222 vault kv get -field=note -mount=secret octo-app/ha; echo
```

The read on node 2 prints `written-on-leader`. Standbys don't serve requests themselves (in the Community edition): they forward them to the active node over the cluster port.

## 4. Lose the leader

7. Stop node 1 and ask node 2 what happened:

```bash
docker stop vault-node1
sleep 15
export VAULT_ADDR=http://127.0.0.1:8222
vault status | grep -E 'HA Mode|Active Node Address'
vault operator raft list-peers
vault operator raft autopilot state | grep -E 'Healthy:|Failure Tolerance|Leader'
vault kv get -field=note -mount=secret octo-app/ha; echo
```

Node 2 or node 3 is now the leader (if it's node 3, node 2 still shows `standby` and forwards to it). `list-peers` still lists node 1 as a follower: it's a member that is down, not a removed one. Autopilot shows `Healthy: false` and `Failure Tolerance: 0`. The secret is still there.

8. Bring node 1 back. A restarted node is sealed, so unseal it:

```bash
docker start vault-node1
sleep 5
VAULT_ADDR=http://127.0.0.1:8221 vault operator unseal "$(cat unseal.key)" > /dev/null
sleep 10
vault operator raft list-peers
vault operator raft autopilot state | grep -E 'Healthy:|Failure Tolerance'
```

Node 1 rejoins as a follower; the leadership doesn't move back by itself. Autopilot's failure tolerance returns to `1`.

9. Hand over the leadership on purpose, as you would before maintenance on the leader:

```bash
LEADER=$(vault operator raft list-peers -format=json | jq -r '.data.config.servers[] | select(.leader) | .node_id')
echo "leader is $LEADER"
VAULT_ADDR=http://127.0.0.1:822${LEADER#node} vault operator step-down
sleep 8
vault operator raft list-peers
```

`Success! Stepped down` and, a few seconds later, another node is the leader.

## 5. Lose quorum

10. Stop two nodes, leaving one of three:

```bash
export VAULT_ADDR=http://127.0.0.1:8221
docker stop vault-node2 vault-node3
sleep 15
vault status | grep -E 'Sealed|HA Mode'
vault kv put -mount=secret octo-app/ha note=no-quorum
```

Node 1 is unsealed but `standby`, and the write fails with `Code: 500` and `local node not active but active cluster node not found`. One vote out of three isn't a majority, so no leader can be elected and the cluster stops serving rather than risk two halves accepting different writes. That's why clusters have an odd number of voters, and why five nodes (tolerating two failures) is the usual recommendation for production.

11. Restore quorum:

```bash
docker start vault-node2 vault-node3
for n in 2 3; do
  until VAULT_ADDR=http://127.0.0.1:822$n vault status -format=json | jq -e .initialized > /dev/null; do sleep 1; done
  VAULT_ADDR=http://127.0.0.1:822$n vault operator unseal "$(cat unseal.key)" > /dev/null
done
sleep 15
vault operator raft list-peers
vault kv get -field=note -mount=secret octo-app/ha; echo
```

Three peers with one leader again, and the note is still `written-on-leader`: the failed write never happened.

## Check your work

- `vault operator raft list-peers` shows three voters, one leader.
- You saw a new leader after stopping the old one, and `local node not active but active cluster node not found` with two nodes down.

## Clean up

```bash
docker rm -f -v vault-node1 vault-node2 vault-node3
cd ~ && rm -r ~/vault-lab/cluster
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
```

The last two lines point the CLI back at the dev server `vault-lab`. The cluster's `init.json` held the root token and unseal key; it's deleted with the folder.

## Troubleshooting

- **Nodes 2 and 3 stay `Sealed true` or don't appear in `list-peers`.** They can't reach node 1. Check all three containers are on `vault-net` (`docker network inspect vault-net`) and read `docker logs vault-node2 | tail -20` for `failed to retry join`.
- **`permission denied` or `missing client token`.** `VAULT_TOKEN` isn't the cluster's root token. Run `export VAULT_TOKEN=$(jq -r .root_token init.json)` in `~/vault-lab/cluster`.
- **`port is already allocated`.** Something uses 8221 to 8223. Stop it, or change `-p 822$n` and the `VAULT_ADDR` ports to free ones.
