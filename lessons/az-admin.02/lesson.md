# Microsoft Entra licences and self-service password reset

On Monday morning the help desk has forty tickets. Half say "I forgot my password", and the other half say "Teams doesn't work", because new starters were never given a licence. Both problems have the same cure: let the directory do the routine work. **Group-based licensing** gives every member of a group the right licences, and **self-service password reset (SSPR)** lets users reset their own passwords after proving who they are.

## Microsoft Entra ID editions

Microsoft Entra ID comes in editions, and some features need a paid licence for each user who benefits:

| Edition | Adds, for example |
|---|---|
| **Free** | Users, groups, basic security defaults, self-service password change for cloud users |
| **P1** | Dynamic groups, group-based licensing, Conditional Access, SSPR with password writeback for hybrid users |
| **P2** | Everything in P1, plus Privileged Identity Management and ID Protection |

P1 and P2 are also included in bundles such as Microsoft 365 E3 and E5. The exact feature list changes over time, so check the current licensing documentation before you buy.

## Assigning licences

You assign product licences (Microsoft 365, Microsoft Entra ID P1 and others) to users in **Microsoft Entra ID > Users > *user* > Licenses**, or to groups in **Groups > *group* > Licenses**.

One rule catches people out: **a user needs a usage location before a licence can be assigned.** Services are not available in every country, so the directory must know where the user works. Set it in the user's properties.

## Group-based licensing

With group-based licensing you assign licences to a Security group. Every member gets them, new members get them automatically, and people who leave the group lose them. You can turn off individual service plans in the assignment, for example a product without its phone system plan.

When a licence can't be applied, the group shows an error and the user's licence state says why:

| Error | Fix |
|---|---|
| Not enough licences | Buy more, or remove licences from other users |
| Conflicting service plans | Two products include plans that can't be combined; disable one plan |
| Usage location not allowed or missing | Set the user's usage location |
| Dependency violation | A plan needs another plan that is turned off |

After fixing the cause, use **Reprocess** on the user or the group. A user can have licences both directly and through groups; remove the direct one when you move to groups.

## Self-service password reset

Open **Microsoft Entra ID > Password reset**. The main settings:

- **Properties**: SSPR enabled for **None**, **Selected** (one group) or **All** users. Start with a pilot group.
- **Authentication methods**: how many methods are required to reset (**1 or 2**) and which ones: Microsoft Authenticator notification or code, email, mobile phone, office phone, security questions. Since the migration of the legacy settings in 2025, the methods themselves are managed in the **Authentication methods** policy.
- **Registration**: require users to register when they sign in, and ask them to reconfirm their details after a number of days.
- **Notifications**: notify users when their password is reset, and notify all administrators when another administrator resets theirs.
- **On-premises integration**: **password writeback** through Microsoft Entra Connect Sync or Cloud Sync, so hybrid users can reset a password that lives in on-premises Active Directory.

**Administrators are a special case.** Accounts with administrator roles are always enabled for SSPR, must use **two methods**, and can't use security questions, whatever the policy for users says.

## Worked example

An organization assigns Microsoft 365 E3 to a dynamic group of all employees, with the usage location set by HR at hiring. A new starter appears in the group and gets the licence within minutes. SSPR is enabled for a pilot group with two methods (Authenticator and mobile phone) and registration at sign-in; after a week without problems, the scope moves to All. Password writeback is on, because many users are synchronized from on-premises Active Directory.

## Try it

1. In the Azure portal open **Microsoft Entra ID > Licenses > All products** and see which products your tenant has (a trial is fine).
2. Open a test user, check **Usage location** under **Properties**, and set it if it is empty.
3. Open **Password reset > Properties**, choose **Selected** and pick a test group, then look at **Authentication methods** and **Registration** (save only in a test tenant).
4. Clean up: set **Self service password reset enabled** back to its earlier value and remove any test licence you assigned.

## Exam tips

- "Cannot assign a licence" with no usage location: set the usage location first.
- Licences for everyone in a department, automatically: group-based licensing on a dynamic group (P1).
- SSPR **Selected** scope takes one group; to cover more people, use **All** or a group that contains the others.
- Administrators always need two methods for SSPR and can't use security questions.
- Hybrid users resetting an on-premises password need **password writeback**.

## Key terms

- **Usage location**: the country where a user works; required before licensing.
- **Group-based licensing**: licences assigned to a group and inherited by its members.
- **Service plan**: a part of a licensed product that can be turned on or off.
- **SSPR**: self-service password reset.
- **Password writeback**: sends a password reset in the cloud back to on-premises Active Directory.
