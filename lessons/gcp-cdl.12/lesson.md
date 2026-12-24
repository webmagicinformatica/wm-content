# Data governance, openness and breaking down data silos

A bank's marketing team says it has 2 million active customers. Finance says 1.7 million. Risk says 1.9 million. Each
team keeps its own copy of the data in its own tool, with its own definition of "active". Nobody trusts the numbers,
nobody can see the whole picture, and a new AI project stalls because nobody knows which data it may use. The bank has
two problems: **weak data governance** and **data silos**. This lesson explains both, and why openness and
interoperability help solve them.

## What data governance is

**Data governance** is the set of policies, roles and processes that decide how data is collected, stored, secured,
shared, used and deleted across an organisation. It answers questions such as:

- Who **owns** this data, and who looks after its quality?
- How **sensitive** is it, and who may see it?
- Where did it **come from**, and how was it changed along the way?
- How long must we **keep** it, and when must we delete it?
- What is the **agreed definition** of a key number, such as "active customer"?

## Why it matters

- **Trust**: people make decisions only on numbers they believe.
- **Privacy and regulation**: laws on personal data require control over who sees what and how long it is kept.
- **Security**: knowing where sensitive data lives is the first step to protecting it.
- **Safe AI**: models should be trained and grounded only on data the organisation may use, of known quality.

## Governance in practice

- **Owners and stewards**: a business owner is accountable for each important dataset; a data steward looks after its
  quality and definitions day to day.
- **Classification**: label data by sensitivity (public, internal, confidential, personal).
- **Access control**: give people access based on their role and the data's sensitivity.
- **Quality checks**: test data automatically for problems.
- **Lineage**: record where data came from and how it was transformed.
- **Retention**: keep data only as long as needed.

On Google Cloud, **Dataplex Universal Catalog** helps teams discover data across the organisation, describe it, track
lineage and quality, and manage access policies in one place.

Good governance **enables** use. Its purpose is to let the right people use the right data confidently, not to lock
everything away.

## Data silos

A **data silo** is data trapped inside one system, team or tool, out of reach of the rest of the organisation.
Silos grow naturally: each department buys its own software. The result is duplicate copies, conflicting numbers,
wasted effort and no single view of the customer.

## Openness and interoperability

**Interoperability** means different systems and tools can work with the same data. **Openness** means using open
standards and **open formats** (such as Apache Iceberg tables or Parquet files) and open engines, rather than formats
only one product can read.

This matters because:

- **One copy, many tools**: analysts, data scientists and AI services can all use the same data without copying it.
- **No lock-in**: data in open formats can be used by other tools, and moved if needed.
- **Fewer silos**: when data can be shared easily and safely, teams stop building private copies.

Google Cloud supports this with BigQuery's ability to query open-format data in Cloud Storage, and with tools to analyse
data held in other clouds.

## A worked example

| Problem at the bank | Fix |
|---|---|
| Three definitions of "active customer" | One agreed definition, owned by a named data owner |
| Copies in three tools | One governed copy in open formats, queried by each team's tool |
| Nobody knows what the AI project may use | Data classified; the catalogue shows what is approved for AI |
| Personal data kept forever | Retention rules applied automatically |

## Try it

1. Name one number your organisation argues about, such as customers, revenue or headcount.
2. Write who should own its definition and where the single trusted version should live.
3. List the tools that keep their own copy today.

## Exam tips

- Data governance covers **ownership, quality, security, access, lineage and retention**.
- **Data silos** are data trapped in separate systems; the fix involves sharing a governed, single source.
- **Open formats and interoperability** reduce silos and **avoid vendor lock-in**.
- Governance should **enable** safe use of data, including for AI.

## Key terms

- **Data governance**: policies, roles and processes for managing data across its life.
- **Data steward**: the person who looks after a dataset's quality and definitions.
- **Data lineage**: the record of where data came from and how it changed.
- **Data silo**: data trapped in one system or team.
- **Open format**: a data format many tools can read, such as Parquet or Apache Iceberg.
