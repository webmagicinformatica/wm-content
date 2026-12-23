# Scenario review: identities, governance and storage

Exam questions rarely ask "what is a resource lock?". They describe a situation and give four answers that all sound reasonable. The trick is to find the **one requirement that decides** the answer, then cross out options that break it. Here are six scenarios from the identities, governance and storage areas, solved that way.

## Scenario 1: a group that maintains itself

**Requirement:** every user whose **department** is Sales must be in a group automatically, and leave it when they move.
**Options:** an assigned security group; a **dynamic user group** with the rule `user.department -eq "Sales"`; a Microsoft 365 group with owners adding members; an administrative unit.
**Answer:** a **dynamic user group**. "Automatically" rules out assigned groups and owners; administrative units scope admin rights, they don't grant access. Dynamic groups need **Microsoft Entra ID P1** licences.

## Scenario 2: a guest who reads one resource group

**Requirement:** a consultant from a partner company must **view** resources in **one resource group** only.
**Options:** create a cloud user; invite them as a **guest** and assign **Reader** on the resource group; assign Reader on the subscription; assign the Global Reader Entra role.
**Answer:** **guest (B2B) invitation + Reader at resource group scope.** Subscription scope is too wide; Global Reader is a Microsoft Entra role for the directory, not for Azure resources.

## Scenario 3: a policy that fixes existing resources

**Requirement:** all existing and new storage accounts must get the tag `costCenter`.
**Options:** a policy with **Audit**; **Deny**; **Modify** with a **remediation task**; a resource lock.
**Answer:** **Modify + remediation task.** Audit only reports; Deny blocks new non-compliant resources but changes nothing; existing resources are only fixed by a **remediation task**, which uses the assignment's **managed identity**.

## Scenario 4: a lock that breaks key listing

**Requirement:** after adding a **ReadOnly** lock to a storage account, an app's admin can't **list keys**.
**Why:** List keys is a **POST** operation, so a ReadOnly lock blocks it, even for Owners. Use a **CanNotDelete** lock if the goal is only to stop deletion, or move the app to **Microsoft Entra** authorization.

## Scenario 5: a revocable SAS

**Requirement:** partners get SAS URLs to a container, and you must be able to **revoke** them **without rotating account keys**.
**Options:** an ad hoc service SAS; an account SAS; a service SAS linked to a **stored access policy**; a user delegation SAS with long expiry.
**Answer:** **service SAS with a stored access policy.** Deleting or changing the policy revokes every SAS that uses it. An ad hoc SAS can only be revoked by rotating the key that signed it.

## Scenario 6: storage reachable from one subnet

**Requirement:** a storage account must accept requests only from VMs in **one subnet**.
**Answer:** set public network access to **selected networks**, enable a **Microsoft.Storage service endpoint** on the subnet, and add a **virtual network rule**. (A **private endpoint** with public access disabled also works, and is the answer if the question says traffic must use a **private IP**.)

## Traps to remember

- **Entra roles vs Azure roles**: Entra roles manage the directory (users, groups, licences); Azure roles manage resources.
- **NotActions is not deny**: it removes permissions from one role, but another role can still grant them.
- **Audit vs Deny vs Modify**: report, block, or change.
- **Ad hoc SAS** can only be revoked by rotating keys.
- **LRS to ZRS**: a **conversion** (customer-initiated or by support), not a quick setting change like LRS to GRS.
- **Archive** reads need **rehydration**: up to 15 hours at standard priority.

## Checklist: identities and governance

- Users, groups (assigned and dynamic), licences, guests, SSPR.
- Built-in roles, scopes and inheritance; reading role assignments.
- Policy effects, initiatives, remediation; locks; tags; management groups; budgets and Advisor.

## Checklist: storage

- Redundancy options and conversions; object replication; encryption.
- Keys, SAS types, stored access policies, firewall and virtual network rules; identity-based access for Azure Files.
- Tiers, lifecycle, soft delete, versioning, snapshots, file share protection.

## Try it

1. Close the notes and re-answer the six scenarios from memory. For each, write down the deciding requirement and your answer.
2. Compare with the answers above, and mark any you missed or got right for the wrong reason.
3. For each miss, revisit the lesson on that topic (dynamic groups, guest access, Azure Policy, locks, SAS, storage firewalls) and redo its lab or Try it steps.
4. Go through both checklists and explain each item aloud in one sentence. Anything you can't explain goes on your review list.

## Exam tips

- Underline the **requirement words**: automatically, only, without, least privilege, existing.
- Cross out options that break any requirement before choosing.
- When two answers both work, pick the one with **least privilege** or the **least admin effort**, whichever the question asks for.
