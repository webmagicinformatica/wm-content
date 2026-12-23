# Managing subscriptions, management groups and resource groups: moves, limits and deletion

A company that started with one subscription now has fifteen: production, development and a few that teams created for experiments. Policies are assigned fifteen times, nobody knows who owns what, and a cleanup script once deleted the wrong resource group. Good administration of the hierarchy (management groups, subscriptions and resource groups) prevents most of this.

## Management groups

Management groups sit above subscriptions, so you can apply **Azure Policy** and **Azure role assignments** once and let them **inherit** to every subscription below.

- Every tenant has one **tenant root group** at the top. Everything else sits under it.
- A management group or subscription has **exactly one parent**.
- The tree can be up to **six levels deep**, not counting the root and the subscription level.
- A directory can hold up to **10,000** management groups.

A common shape is **Platform** (identity, connectivity, management) and **Landing zones** (Corp, Online), plus a **Sandbox** group with looser rules.

Create one in the portal (**Management groups > Create**) or with the CLI:

```bash
az account management-group create --name mg-landingzones --display-name "Landing zones"
az account management-group subscription add --name mg-landingzones --subscription <sub-id>
```

Moving a subscription needs **Owner** (or equivalent write access) on the subscription and **Management Group Contributor** on both the current and the new parent group. The subscription picks up the new parent's policies and roles straight away.

## Subscriptions

A subscription is a **billing boundary** and an **access boundary**, and it has **quotas** (limits such as vCPUs per region). Tasks you will meet:

- **Rename** a subscription (display name only).
- **Request a quota increase** in **Quotas** (or **Usage + quotas**) when a deployment fails with a quota error.
- **Transfer billing ownership** to another account: the resources stay, the payer changes.
- **Change the directory** (move the subscription to another Microsoft Entra tenant): **all Azure role assignments are removed**, and managed identities, Key Vault access and custom roles need to be recreated. Plan it carefully.

## Resource groups

A resource group is a **lifecycle container**: things that are deployed, managed and deleted together belong together.

- A resource belongs to **exactly one** resource group.
- Resources in a group can be in **different regions** from the group.
- The group's own **location only stores its metadata** (the list of resources and their properties).
- **Tags are not inherited** from the group by default; use Azure Policy to copy them down.

## Moving resources

You can move resources to another resource group or another subscription in the same tenant: **Move > Move to another resource group / subscription**, or `az resource move`.

```bash
az resource move --destination-group rg-prod \
  --ids $(az vm show -g rg-test -n web01 --query id -o tsv)
```

| What happens | Why it matters |
|---|---|
| The portal **validates** the move first | Not every resource type supports moves; check the move support list |
| Both resource groups are **locked** for writes during the move | No creates, updates or deletes there until it finishes |
| The **resource ID changes** | Scripts, dashboards and alerts that use the old ID must be updated |
| Move dependent resources together | For a VM: its disks, NIC and public IP (required when moving across subscriptions) |
| The resource stays in its **region** | A region move is a different process (Azure Resource Mover) |

## Deleting

Deleting a resource group **deletes everything in it**. Before you do:

- check the resource list, and use **Delete resource group** only when you mean all of it;
- remember that a **resource lock** (CanNotDelete or ReadOnly) on the group or any resource inside blocks the deletion;
- type the group name to confirm, which is a deliberate speed bump.

## Worked example

The fifteen subscriptions move under three management groups: Platform, Landing zones and Sandbox. Allowed-locations and tagging policies are assigned once at **Landing zones**. A test VM that became production moves from `rg-test` to `rg-prod` with its disk, NIC and public IP; the team updates its alert rules for the new resource ID. Production resource groups get a CanNotDelete lock, so the cleanup script fails safely.

## Try it

1. Create two resource groups, `rg-move-a` and `rg-move-b`, and a small storage account in `rg-move-a`.
2. Move it: `az resource move --destination-group rg-move-b --ids <storage account id>`.
3. Compare the resource ID before and after.
4. Clean up: `az group delete -n rg-move-a --yes` and `az group delete -n rg-move-b --yes`.

## Exam tips

- Changing a subscription's **directory** removes its Azure role assignments; transferring **billing** doesn't.
- Policies and roles at a management group apply to every subscription below it.
- A resource move **changes the resource ID** and locks both groups while it runs.
- The resource group's location is only where its **metadata** lives.
- A lock anywhere inside a resource group blocks deleting the group.

## Key terms

- **Tenant root group**: the top management group of a tenant.
- **Quota**: a limit on resources per subscription and region, which can often be raised.
- **Resource move**: changing a resource's resource group or subscription, not its region.
- **Lifecycle container**: a resource group holding resources that share a lifecycle.
