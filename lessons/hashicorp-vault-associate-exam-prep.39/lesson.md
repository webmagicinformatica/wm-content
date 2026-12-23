# Self-managed Vault vs HCP Vault Dedicated

Your team has decided to protect octo-app's secrets with Vault. Before anyone writes a policy, someone has to answer a plainer question: who is going to run the Vault servers? There are two broad answers. You run Vault yourself, or HashiCorp runs it for you as HCP Vault Dedicated. The exam expects you to tell them apart and to pick one for a scenario.

## Two ways to run Vault

**Self-managed** means you install and operate Vault yourself. You choose the edition:

- **Vault Community Edition**: the free edition with the core features.
- **Vault Enterprise**: the licensed edition with extra features for large organisations.

You can run either on physical servers, virtual machines or Kubernetes. On Kubernetes, HashiCorp's official Helm chart installs Vault for you. Either way, the cluster is yours from the operating system up.

**HCP Vault Dedicated** is Vault run by HashiCorp on the HashiCorp Cloud Platform (HCP). Each cluster is a **single-tenant** Vault Enterprise cluster: it belongs to you alone and is not shared with other customers, even though HashiCorp operates it.

## Who owns which layer

Think of a Vault deployment as a stack of layers and ask who is responsible for each one.

| Layer | Self-managed | HCP Vault Dedicated |
|---|---|---|
| Hardware, network and operating system | You | HashiCorp |
| Installing the Vault binary, TLS certificates | You | HashiCorp |
| Storage backend and high availability | You | HashiCorp |
| Unsealing after restarts | You | HashiCorp |
| Upgrades to new Vault versions | You | HashiCorp |
| Backups of Vault's data | You | HashiCorp |
| Auth methods, policies, secrets engines, secrets | You | You |

With self-managed Vault you also own monitoring, capacity planning and the on-call rota for the cluster. With HCP Vault Dedicated, HashiCorp looks after the infrastructure, and you can still send audit logs and metrics to your own tools. Check the current HCP documentation for what each tier includes.

The top of the stack never moves. Whoever runs the servers, **your team configures auth methods, writes policies, enables secrets engines and manages the secrets**.

## Details of HCP Vault Dedicated that come up often

- **Namespaces.** HCP Vault Dedicated uses namespaces, an Enterprise feature that splits one cluster into isolated areas, each with its own auth methods, policies and secrets. Your **top-level namespace is `admin`**. You create your own namespaces under it.
- **The CLI needs the namespace.** Set it once in your shell, or pass `-namespace=admin` on each command:

```bash
export VAULT_ADDR="https://<your-cluster-address>:8200"
export VAULT_NAMESPACE="admin"
vault status
```

- **Private networking.** HCP clusters live in a HashiCorp Virtual Network (HVN). You connect the HVN to your own cloud network with peering or a transit gateway, so apps reach Vault without the public internet. A public endpoint can be turned on or off.
- **Tiers.** HCP offers several tiers with different sizes, features and prices, and they change over time. Don't memorise them: check the current HCP documentation and pricing page.

## Community Edition, Enterprise and HCP

| | Community Edition | Vault Enterprise | HCP Vault Dedicated |
|---|---|---|---|
| Who runs it | You | You | HashiCorp |
| Core features (auth, policies, tokens, secrets engines, Integrated Storage, cloud KMS auto-unseal) | Yes | Yes | Yes |
| Namespaces | No | Yes | Yes (top level `admin`) |
| Replication, performance standbys, Sentinel | No | Yes | Depends on tier: check the documentation |
| HSM auto-unseal, seal wrap | No | Yes | Unsealing is handled by HashiCorp |

The pattern to remember: **namespaces, replication, performance standby nodes, Sentinel policies and HSM auto-unseal need Vault Enterprise** (or HCP Vault Dedicated, which runs Enterprise). Community Edition has none of them.

## How to choose

Self-managed gives you the most **control**. You pick the version, the network, the hardware and exactly where the data lives. That matters most for **compliance**: if a regulation says the servers must stay in your own data centre, or on a network with no internet connection, self-managed is the answer.

The price of control is **operating effort**. Someone has to patch, upgrade, back up and unseal Vault, and be on call when it breaks.

HCP Vault Dedicated trades some control for **time to value**. You get a production-grade cluster quickly, and your team spends its time on policies and secrets instead of servers.

**Cost** cuts both ways. Compare the HCP price for the tier you need with the full cost of running Vault yourself: servers, licences if you need Enterprise, and staff time. Use the current pricing page, not a number you remember.

## Worked example

A bank must keep every Vault server in its own data centre, on a network with no internet access. HCP Vault Dedicated runs in HashiCorp's cloud, so it can't meet that rule. The bank runs Vault Enterprise itself, because it also needs namespaces for separate business units.

A small start-up with two engineers and no operations team wants Vault running this week. HCP Vault Dedicated fits: HashiCorp handles unsealing, upgrades and backups, and the engineers set `VAULT_NAMESPACE=admin` and start writing policies.

## Try it

1. Make sure the dev server `vault-lab` is running, then point the CLI at it:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
vault status
```

2. Read the `Version` line. Enterprise builds add `+ent` to the version; the `hashicorp/vault` image is Community Edition, so you won't see it.
3. On paper, draw the layer table above for octo-app and mark who would own each layer if your team chose self-managed, then HCP Vault Dedicated.
4. Nothing to clean up: keep the dev server running.

## Exam tips

- HCP Vault Dedicated: HashiCorp handles the infrastructure, unsealing, upgrades and backups; you still own auth methods, policies and secrets.
- The top-level namespace in HCP Vault Dedicated is `admin`; set `VAULT_NAMESPACE` or pass `-namespace`.
- A requirement to keep servers in your own data centre or an air-gapped network points to self-managed.
- Namespaces, replication, performance standbys, Sentinel and HSM auto-unseal are not in Community Edition.

## Key terms

- **Self-managed**: you install and operate Vault Community Edition or Enterprise yourself.
- **HCP Vault Dedicated**: a single-tenant Vault Enterprise cluster run by HashiCorp on the HashiCorp Cloud Platform.
- **Single-tenant**: one customer per cluster; nothing is shared with other customers.
- **Namespace**: an isolated area inside one Vault Enterprise cluster; `admin` is the top level on HCP.
- **HVN**: HashiCorp Virtual Network, the network your HCP cluster lives in, connected to yours by peering or a transit gateway.
