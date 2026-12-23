# Blob Storage containers, access tiers and lifecycle management

A company keeps every invoice PDF in Blob Storage. Last month's invoices are opened every day. Invoices from last year are opened a few times. Invoices older than five years are kept only because the law says so. Paying the same price for all three makes no sense, and nobody wants to move files by hand.

## Containers and blobs

- A **container** groups blobs, like a folder at the top level of the account.
- Blob types: **block blobs** (files, documents, media; the common case), **append blobs** (logs that only grow), **page blobs** (random read and write, used for VM disks).
- **Anonymous access level** per container: **Private** (no anonymous access), **Blob** (anonymous read of blobs only) or **Container** (also list the container). It only works if the account setting **Allow Blob anonymous access** is on, and it is **off** by default for new accounts.

## Access tiers

| Tier | For | Minimum days | Notes |
|---|---|---|---|
| **Hot** | Active data | none | Highest storage cost, lowest access cost |
| **Cool** | Infrequent access | **30** | Lower storage, higher access cost |
| **Cold** | Rare access, still online | **90** | Lower again |
| **Archive** | Compliance and long-term keep | **180** | **Offline**: must be rehydrated before reading |

- The **default account access tier** can be Hot, Cool or Cold (Hot unless you change it); blobs inherit it unless a tier is set on the blob.
- Moving or deleting a blob before its minimum days ends brings an **early deletion charge** for the remaining days.
- Archive is set **per blob**, not as the account default.

## Rehydrating from Archive

An archived blob can't be read. You either **change its tier** to Hot, Cool or Cold, or **copy** it to a new blob in an online tier.

- **Standard priority**: up to **15 hours**.
- **High priority**: usually **under an hour** for smaller blobs, at a higher cost.

## Lifecycle management

A **lifecycle management policy** on the storage account holds **rules**. Each rule has:

- **Filters**: blob type, **prefix** (such as `invoices/`), or **blob index tags**.
- **Actions** on base blobs, snapshots or versions: `tierToCool`, `tierToCold`, `tierToArchive`, `delete`.
- **Conditions**: days since **modification**, **creation**, or **last access** (the last one needs **last access time tracking** turned on).

```json
{"rules": [{"name": "invoices", "enabled": true, "type": "Lifecycle",
  "definition": {"filters": {"blobTypes": ["blockBlob"], "prefixMatch": ["invoices/"]},
    "actions": {"baseBlob": {
      "tierToCool": {"daysAfterModificationGreaterThan": 30},
      "tierToArchive": {"daysAfterModificationGreaterThan": 365},
      "delete": {"daysAfterModificationGreaterThan": 2555}}}}}]}
```

The platform runs the policy **about once a day**. A new or changed policy can take **up to 24 hours** to start acting.

## Worked example

For the invoices: new files land in **Hot**. A rule moves them to **Cool** after 30 days, to **Archive** after a year, and **deletes** them after seven years. When an auditor asks for an old invoice, the admin rehydrates that one blob with **high priority**.

## Try it

1. In a test storage account, upload a small file to a container and open its **Change tier** option. Move it to **Cool**, then to **Archive**.
2. Try to download the archived blob and read the error: the blob is offline.
3. Choose **Change tier** again, pick **Hot** with **Standard** priority, and watch the **Archive status** show that rehydration is pending.
4. Open **Lifecycle management**, add a rule with the list view (for example, move blobs under `logs/` to Cool after 30 days since modification) and look at the JSON it creates in the code view.
5. Clean up: delete the rule and the test blob.

You can do the same from Cloud Shell:

```bash
az storage blob set-tier --account-name <name> -c data -n f1.txt --tier Archive --auth-mode login
az storage account management-policy create -g <rg> --account-name <name> --policy @policy.json
```

## Common mistakes

- **Archiving data you still read.** Every read needs a rehydration that can take hours, and moving it back early triggers the early deletion charge.
- **Expecting a lifecycle rule to act at once.** It runs about once a day and a new policy can take a day to start.
- **Using "last accessed" without tracking.** The rule can't count days since last access until tracking is enabled, and only reads after that point count.
- **Making a container public to share one file.** Prefer a short-lived SAS; anonymous access stays off at the account level by default for a reason.

## Exam tips

- Minimum days: Cool **30**, Cold **90**, Archive **180**.
- Archive is **offline**; reading needs **rehydration** (standard up to 15 hours).
- "Move blobs not read for 60 days" needs **last access time tracking**.
- Lifecycle rules filter by **prefix** or **blob index tags**.
- A new policy can take **24 hours** to run.

## Key terms

- **Access tier**: the price and availability level of a blob.
- **Early deletion charge**: a fee for leaving a tier before its minimum days.
- **Rehydration**: bringing an archived blob back online.
- **Lifecycle management policy**: rules that tier or delete blobs automatically.
- **Blob index tags**: key-value tags on blobs that rules and queries can filter on.
