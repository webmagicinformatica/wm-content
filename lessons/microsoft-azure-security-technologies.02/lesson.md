# Scenario review: identity, access and governance

SC-500 questions on identity, Key Vault and governance are rarely about definitions. They describe a company, a requirement and a constraint, then offer four controls that all sound reasonable. The fastest way through is to find the **clue words** in the requirement, map them to a control, then cross out the options that fail the constraint. This review practises that on the "Manage identity, access, and governance" skill area (20–25% of the exam).

## Clue words and what they point to

| Clue in the question | Points to |
|---|---|
| "just in time", "time-bound", "approval before using a role" | **PIM** eligible assignment with activation settings |
| "phishing-resistant" for a group of users or apps | Conditional Access with the **Phishing-resistant MFA** authentication strength |
| "enable a method for one group" | the **authentication methods policy** |
| "without secrets", "no credentials in code" | **managed identity** (Azure-hosted) or **federated identity credential** (GitHub Actions, other clouds) |
| "users may only consent to safe apps" | user consent for **verified publishers, low-impact permissions**, plus the **admin consent workflow** |
| "application permission", "all mailboxes" | **admin consent** is always required |
| "secrets must never be permanently deleted" | Key Vault **purge protection** |
| "Azure Backup must still reach the vault behind its firewall" | **Allow trusted Microsoft services** |
| "rotate automatically" (keys) | a key **rotation policy** |
| "deploy a missing setting" / "fix existing resources" | **DeployIfNotExists** with a managed identity and a **remediation task** |
| "add or change a tag or property" | **Modify** |
| "prevent creation" | **Deny** (test first with DoNotEnforce) |
| "nobody, even Owner, may delete" | a **Delete** resource lock |
| "protect backups from a rogue admin" | **immutable vault (Locked)** plus **multi-user authorization** with a Resource Guard elsewhere |

## A method for every scenario

1. Read the **last sentence** first: what are you asked to choose?
2. Underline the **requirement** and the **constraint** ("with the least administrative effort", "without storing credentials", "minimize cost").
3. Map the clue words to a control.
4. Cross out options that break the constraint, then options that solve a different problem.

## Five worked scenarios

**1. Temporary admin rights.** Helpdesk leads need the User Administrator role for urgent changes only, with their manager's approval, for up to four hours.
- Right: a **PIM eligible assignment** with **require approval** and a **four-hour maximum activation**.
- Wrong: an active assignment plus a Conditional Access policy (still standing access); a custom role (no time limit); an access review (finds old access after the fact but doesn't grant just in time).

**2. Phishing-resistant sign-in for admins.** Administrators must use phishing-resistant methods when they sign in to the Azure portal.
- Right: a **Conditional Access** policy for the admin roles and the Azure management resources, with the **Phishing-resistant MFA** strength.
- Wrong: per-user MFA (any method counts); security defaults (no control over method strength); a Temporary Access Pass (it doesn't satisfy phishing-resistant strength).

**3. An app without secrets.** A web app on App Service reads a database connection string from Key Vault. No credentials may be stored in code or settings.
- Right: a **system-assigned managed identity** with **Key Vault Secrets User** on the vault (Azure RBAC).
- Wrong: a client secret in app settings (a stored credential); **Key Vault Contributor** (control plane only, no secret access); a vault access policy (works, but new vaults should use Azure RBAC). For a GitHub Actions pipeline, the answer would be a **federated identity credential**.

**4. Consent phishing.** Users have consented to unverified apps that read their mail. Users should still be able to use low-risk apps and request others.
- Right: user consent for **apps from verified publishers, for selected permissions**, plus the **admin consent workflow**.
- Wrong: blocking all user consent (stops low-risk apps too, and is more work for admins); requiring assignment on every app (doesn't control consent); deleting the apps alone (users can consent again).

**5. Governance at scale.** Every storage account, existing and new, must send diagnostic logs to a workspace, and nobody may delete the production key vault, not even an Owner.
- Right: a **DeployIfNotExists** policy with a **remediation task** for the logs, and a **Delete lock** on the vault.
- Wrong: **Deny** (blocks creation, deploys nothing); **Modify** (changes properties and tags, not child resources like diagnostic settings); a custom role with **NotActions** for delete (subtracts from that role only; an Owner still can delete). Deny assignments can't be created directly; they come from deployment stacks and managed applications.

## Try it

1. For each row of the clue-word table, write one scenario sentence of your own and swap with a study partner.
2. Take one practice question you got wrong and write down the clue word you missed.
3. Revisit the PIM, Conditional Access and Azure Policy labs if any scenario above surprised you.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "Just in time" or "approval" means **PIM**; "phishing-resistant" means an **authentication strength**.
- "Without secrets" means a **managed identity** in Azure or a **federated credential** outside it; application permissions always need **admin consent**.
- Key Vault: **purge protection** stops permanent deletion; **trusted services** pass the firewall; data access needs a **data-plane role** such as Key Vault Secrets User.
- Policy effects: **Deny** blocks, **Modify** changes properties, **DeployIfNotExists** deploys and needs a managed identity and remediation.
- Backups: **Locked immutability** plus **multi-user authorization** stops a single rogue admin.

## Key terms

- **Clue word**: the phrase in a question that points to one control.
- **Constraint**: the condition (cost, effort, no credentials) that eliminates otherwise valid answers.
