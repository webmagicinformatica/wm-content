# Storage accounts: types, performance and blob access tiers

A hospital keeps three kinds of files in Azure. Today's scans are opened many times a day. Last year's scans are opened a few times a month. Records older than seven years must be kept by law but are almost never read. Storing all of them the same way wastes money. A **storage account** with the right **access tiers** stores each kind at the right price.

## What a storage account is

A **storage account** is the container for your Azure Storage data: blobs, file shares, queues and tables. It gives your data a **unique namespace** that you can reach from anywhere over HTTP or HTTPS.

- The account name must be **globally unique** across all of Azure, 3 to 24 characters, lowercase letters and numbers only.
- Each service gets its own **endpoint** built from the name:

| Service | Endpoint |
|---|---|
| Blob Storage | `https://<account>.blob.core.windows.net` |
| Azure Files | `https://<account>.file.core.windows.net` |
| Queue Storage | `https://<account>.queue.core.windows.net` |
| Table Storage | `https://<account>.table.core.windows.net` |

- Settings such as **redundancy**, networking and encryption are chosen for the whole account.

## Account types and performance

| Type | Performance | Use |
|---|---|---|
| **Standard general-purpose v2** | Standard (HDD-based) | Blobs, files, queues and tables; the recommended choice for most scenarios |
| **Premium block blobs** | Premium (SSD) | High transaction rates, small objects, low latency |
| **Premium file shares** | Premium (SSD) | Enterprise and high-performance file shares |
| **Premium page blobs** | Premium (SSD) | Page blobs only, for high-performance page blob scenarios |

**Standard** is cheaper per gigabyte; **premium** gives lower, more consistent latency.

## Blob access tiers

For block blobs in a standard account, you choose an **access tier** per blob, and a default for the account. The tiers trade **storage cost** against **access cost**:

| Tier | For data that is | Minimum storage period | Availability |
|---|---|---|---|
| **Hot** | Accessed often | None | Online |
| **Cool** | Accessed infrequently | 30 days | Online |
| **Cold** | Rarely accessed | 90 days | Online |
| **Archive** | Rarely accessed, can wait hours | 180 days | Offline |

- From hot to archive, **storage gets cheaper** and **reading gets more expensive**.
- Hot, cool and cold blobs can be read immediately. An **archived** blob is offline: you must **rehydrate** it (change its tier to hot, cool or cold, or copy it) before reading, which can take **hours**.
- The account default can be **hot or cool** (not cold or archive); you set cold or archive on individual blobs.
- Moving data out of cool, cold or archive before the minimum period triggers an **early deletion charge**.
- **Lifecycle management** rules move blobs between tiers automatically, for example "move to cool after 30 days without access, archive after 180 days".

## A worked example

The hospital uses one Standard general-purpose v2 account with the default tier **hot**.

1. New scans arrive in **hot**: doctors open them all day.
2. A lifecycle rule moves scans to **cool** 30 days after their last change, then to **cold** after 90 days.
3. Records older than seven years go to **archive**. When a court asks for one, staff rehydrate it and wait a few hours.

## Try it

1. In the Azure portal, start creating a storage account: notice the **Performance** (Standard or Premium) and **Redundancy** options on the Basics tab.
2. On the **Advanced** tab, find the default **Access tier** (Hot or Cool).
3. Cancel, or create it and delete it afterwards.

## Exam tips

- **Standard general-purpose v2** is the recommended account type for most uses.
- **Hot, cool, cold** are online; **archive** is offline and must be **rehydrated**.
- Minimums: cool **30**, cold **90**, archive **180** days.
- Cheaper storage tiers cost more to read.

## Key terms

- **Storage account**: the container and namespace for Azure Storage data.
- **Access tier**: the hot, cool, cold or archive pricing level of a blob.
- **Rehydration**: bringing an archived blob back online.
- **Lifecycle management**: rules that move or delete blobs automatically.
