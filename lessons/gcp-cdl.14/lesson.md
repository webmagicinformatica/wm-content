# Cloud Storage and its storage classes: Standard, Nearline, Coldline, Archive and Autoclass

A video streaming company stores three kinds of files. This week's new episodes are watched millions of times a day.
Last year's monthly reports are opened now and then by the finance team. And raw camera footage must be kept for seven
years for legal reasons, though almost nobody will look at it again. Paying the same price to store all three would
waste money. **Cloud Storage** solves this with **storage classes**: the more often data is read, the more it costs to
store and the less it costs to read.

## Object storage

**Cloud Storage** is Google Cloud's **object storage**. It keeps files of any type, called **objects**, in containers
called **buckets**. Capacity is practically unlimited and you pay for what you store. It fits:

- unstructured data: images, video, audio, documents;
- backups and archives;
- data lakes for analytics and AI;
- files served to websites and apps.

Object storage is not a file system you edit line by line, and not a database you query row by row. You store and
fetch whole objects.

## The four storage classes

| Class | Typical access | Minimum storage duration | Typical use |
|---|---|---|---|
| **Standard** | Frequently ("hot" data) | None | Websites, streaming, active analytics, new uploads |
| **Nearline** | About once a month or less | 30 days | Monthly reports, recent backups |
| **Coldline** | About once a quarter or less | 90 days | Disaster recovery copies, older backups |
| **Archive** | Less than once a year | 365 days | Legal and regulatory archives, long-term retention |

As you move from Standard to Archive:

- the **storage price** per gigabyte goes **down**;
- the **cost to read (retrieve)** data goes **up**;
- a **minimum storage duration** applies: delete or move an object earlier and you still pay for the minimum.

Importantly, **all classes have the same fast access** (milliseconds, not hours) and the same high durability. Colder
does not mean slower to reach; it means a different price model. Check the current pricing page for the numbers.

## Autoclass and lifecycle rules

- **Autoclass** watches how each object is accessed and moves it to the right class automatically: objects that
  aren't read drift to colder classes, and objects that are read again move back to Standard. It suits buckets where
  you can't predict access patterns.
- **Object Lifecycle Management** applies rules you set, such as "move objects to Coldline after 90 days" or "delete
  objects older than seven years".

## Location choices

When you create a bucket you choose where it lives:

- **Region**: one region, lowest latency for users and systems nearby, and helps meet data residency rules.
- **Dual-region**: two specific regions, for higher availability and resilience.
- **Multi-region**: a large area such as a continent, for content served widely.

## A worked example

| Data at the streaming company | Class |
|---|---|
| This week's episodes | Standard, in a multi-region near viewers |
| Monthly finance reports | Nearline |
| Last quarter's backups | Coldline |
| Raw footage kept seven years | Archive, with a lifecycle rule to delete after seven years |
| A shared bucket nobody can predict | Autoclass |

## Try it

1. List four kinds of files your organisation keeps, from busiest to least used.
2. Estimate how often each one is read.
3. Assign each to Standard, Nearline, Coldline or Archive, and decide whether Autoclass would be simpler.

## Exam tips

- Match the class to **access frequency**: monthly = **Nearline**, quarterly = **Coldline**, yearly or less =
  **Archive**, frequent = **Standard**.
- Colder classes are **cheaper to store, more expensive to read**, with **minimum storage durations**.
- All classes offer **millisecond access**; Archive is not slow to retrieve.
- Unpredictable access patterns point to **Autoclass**.

## Key terms

- **Object storage**: storing whole files as objects in buckets.
- **Bucket**: a container for objects in Cloud Storage.
- **Storage class**: a price model based on how often data is accessed.
- **Minimum storage duration**: the shortest period you pay for after storing an object.
- **Autoclass**: automatic movement of objects between classes based on access.
