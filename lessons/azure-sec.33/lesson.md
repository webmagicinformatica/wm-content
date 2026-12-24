# Data overexposure in SharePoint: data access governance reports, site access reviews and Restricted Content Discovery

The week Microsoft 365 Copilot rolls out, an employee asks it to "summarise recent salary discussions". It returns a spreadsheet from an HR site. Copilot didn't break any permission: the site was shared with **Everyone except external users** three years ago, so every employee could already open it. They just never found it. Copilot and agents only show what a user can already access, which makes old oversharing suddenly visible.

## Where oversharing comes from

- **Everyone except external users (EEEU)**: a built-in group containing every internal user, added to a site or file.
- **Anyone links**: sharing links that work for anyone who has the link, with no sign-in.
- **"People in your organization" links** created in bulk.
- **Broken inheritance**: folders and files with unique permissions that nobody tracks.
- Public Microsoft 365 groups and teams, which every user can join.

## SharePoint Advanced Management

**SharePoint Advanced Management (SAM)** provides the tools below. Tenants with Microsoft 365 Copilot get SAM capabilities to support the Copilot rollout once at least one user has a Copilot licence; otherwise it's an add-on (and Microsoft 365 E7 includes it). Microsoft 365 E5 alone gives limited data access governance reporting. Check the current licensing.

### Data access governance (DAG) reports

In the **SharePoint admin center > Reports > Data access governance**:

| Report | Type | What it finds |
|---|---|---|
| Site permissions across your organization | Snapshot | Sites with the broadest access: thousands of users, guests, EEEU |
| Site permissions for users or groups | Snapshot | Every site a given user or group can reach |
| Sensitivity label applied to files | Snapshot | Sites holding files with a chosen label |
| Sharing links | Activity (28 days) | Sites where users created the most Anyone, organization or specific-people links |
| Shared with 'Everyone except external users' | Activity (28 days) | Sites recently shared with the whole organization |

Run snapshot reports quarterly for the baseline and activity reports monthly for new risk.

### Site access reviews

From a DAG report, an admin can start a **site access review**. The site owner gets a request to check the site's permissions and sharing links and fix them, and the admin can track the reviews. This puts the decision with the people who know the content.

### Restricted access control (RAC)

A **restricted access control** policy limits a SharePoint site (or a OneDrive) to members of specified groups. Even if a file is shared more widely, users outside those groups can't open it, so Copilot can't surface it to them either.

### Restricted Content Discovery (RCD)

**Restricted Content Discovery** hides a site's content from **organization-wide search and Microsoft 365 Copilot** results, and removes AI entry points on the site. It **doesn't change permissions**: people who have access can still open files directly. It's meant as a temporary control while you review. Turn it on in **Active sites > (site) > Settings > Restrict content from Microsoft Copilot**, or:

```powershell
Set-SPOSite -Identity https://contoso.sharepoint.com/sites/HR -RestrictContentOrgWideSearch $true
```

Changes take time to reach the index; very large sites can take more than a week.

## The cross-workload view in Microsoft Purview

**Data risk assessments** (formerly oversharing assessments) in Microsoft Purview **Data Security Posture Management** (and in **DSPM for AI (classic)**) run weekly by default for the top 100 SharePoint sites by usage, with custom assessments for chosen users or sites. Each site shows items shared with anyone, with everyone in the organization and externally, plus remediation options: restrict access by label with DLP, restrict all items with Restricted Content Discovery, auto-labelling, retention, and starting a site access review.

## Prevent the next round

- **Default sensitivity label for a document library**, so new and edited files get a label automatically.
- **Sharing link defaults**: in **SharePoint admin center > Policies > Sharing**, make **Specific people** the default link type and restrict or disable Anyone links. Sensitivity labels can also set a default sharing link type.
- **DLP for Microsoft 365 Copilot**, which stops Copilot processing items with chosen labels.

## A remediation order

1. **Find**: DAG reports and data risk assessments.
2. **Label**: default library labels and auto-labelling for sensitive content.
3. **Restrict**: RAC for sensitive sites, RCD as a temporary shield, remove Anyone links.
4. **Review**: site access reviews, then repeat the reports.

## Worked example

Contoso plans its Copilot rollout. The **Site permissions across your organization** report flags 40 sites with EEEU, including `/sites/HR`. The engineer turns on **Restricted Content Discovery** for the HR site at once, starts **site access reviews** for all 40, and applies a **restricted access control** policy to HR limiting it to the HR security group. The site owner removes EEEU and three Anyone links. A default **Confidential** label is set on the HR library. Next month's EEEU activity report shows no new organization-wide sharing on those sites, and RCD is turned off again.

## Try it

1. As a SharePoint administrator, open **Reports > Data access governance**.
2. Run **Site permissions across your organization** and wait for it to complete.
3. Open the report and find a test site with EEEU.
4. On that test site, turn on **Restrict content from Microsoft Copilot**.
5. Clean up: turn the setting off again on the test site.

## Exam tips

- Copilot respects permissions; oversharing is a permissions problem, not a Copilot bug.
- **Restricted Content Discovery** hides a site from Copilot and org-wide search but doesn't change access.
- **Restricted access control** changes who can access the site.
- **DAG reports** find overshared sites; **site access reviews** ask owners to fix them.

## Key terms

- **EEEU**: Everyone except external users, every internal account.
- **SharePoint Advanced Management**: SharePoint's governance feature set.
- **Data risk assessment**: Purview's scan of sites for oversharing.
