# Protecting relational data: encryption, Always Encrypted, masking, auditing and Defender for SQL

A database holding customer and payment data is a target. The architect protects it in layers: who can reach it on the network, who can sign in, what each person can see, how the data is encrypted at rest, in transit and in use, and what is recorded when something happens.

## Encryption at rest

**Transparent Data Encryption (TDE)** encrypts database files, backups and logs. It is **on by default** for new Azure SQL databases and managed instances, with a **service-managed key**. For control over the key, use **customer-managed keys** (bring your own key) in **Azure Key Vault** or Managed HSM: you can rotate, audit and revoke access to the TDE protector.

## Encryption in transit

All connections use TLS. Set the **minimum TLS version** to **1.2** (or later) on the logical server or managed instance so older clients can't connect with weaker protocols.

## Encryption in use: Always Encrypted

**Always Encrypted** encrypts chosen columns, such as card numbers or national IDs, **in the client driver**. The database engine stores and processes only ciphertext, so **DBAs, cloud operators and anyone with server access never see the plaintext**. The column encryption keys are protected by a column master key in Key Vault, which only the application can use.

- **Deterministic** encryption allows equality lookups; **randomised** is stronger but can't be searched.
- **Always Encrypted with secure enclaves** lets the engine run richer queries (pattern matching, range comparisons) inside a protected enclave.

## Limiting what users see

- **Dynamic data masking:** returns masked values to non-privileged users, such as `XXXX-XXXX-XXXX-1234`. The data isn't encrypted; it's a presentation rule. Good for support staff.
- **Row-level security:** a predicate filters rows by user, so a sales rep sees only their region's customers, or a tenant only its own rows.
- **Microsoft Entra authentication:** users and apps sign in with Entra ID and **managed identities**, not SQL logins; you can set **Microsoft Entra-only authentication**. Grant **least-privilege database roles**.

## Network

- **Private endpoints** to bring the server into your virtual network.
- **Deny public network access** once private access works.
- The **server firewall** for any remaining public access, with as few rules as possible. Managed Instance lives in your VNet already.

## Auditing and threat protection

- **Auditing** records database events to **Log Analytics**, a **storage account** or **Event Hubs**. Turn it on at the server level so every database is covered.
- **Microsoft Defender for SQL** adds **vulnerability assessment** (misconfigurations, excessive permissions) and **Advanced Threat Protection** (SQL injection, brute force, unusual access), with alerts in Defender for Cloud.
- **Ledger tables** make data tamper-evident: a cryptographic history proves rows haven't been changed behind your back.

## Exam patterns

- "**DBAs must not see card numbers**": **Always Encrypted**.
- "**Support staff see only the last four digits**": **dynamic data masking**.
- "Each tenant sees only its own rows": **row-level security**.
- "The company must **control and revoke** the encryption key": **TDE with customer-managed keys**.
- "Prove records haven't been altered": **ledger**.

## Worked example

An insurer stores policies, claims and bank details in Azure SQL Database. The design: **private endpoint**, public access denied; **Microsoft Entra-only** authentication, with the app using a managed identity; **TDE with a customer-managed key** in Key Vault with purge protection; minimum **TLS 1.2**; **Always Encrypted** on bank account numbers so DBAs can't read them; **dynamic data masking** on phone numbers for the call centre; **row-level security** so brokers see only their clients; server-level **auditing** to Log Analytics; **Defender for SQL** enabled; a **ledger** table for claim payments.

## Try it

1. Create a small Azure SQL database with the **AdventureWorksLT** sample.
2. Open **Dynamic Data Masking** in the portal, add a mask on `SalesLT.Customer.EmailAddress`, and save.
3. Query the table as a user without the UNMASK permission and see masked values.
4. Open **Microsoft Defender for Cloud** on the server and look at the options (no need to enable).
5. Clean up: delete the resource group.

## Exam tips

- Hide data from admins: **Always Encrypted**. Hide it from support staff: **dynamic data masking**.
- TDE is on by default; use **customer-managed keys** to control the key.
- Per-user row filtering: **row-level security**.
- Threat detection and vulnerability assessment: **Defender for SQL**.

## Key terms

- **TDE:** encryption of database files at rest.
- **Always Encrypted:** client-side column encryption the engine can't read.
- **Dynamic data masking:** masking values in query results for some users.
- **Row-level security:** filtering rows by who is asking.
- **Ledger:** tamper-evident tables with a cryptographic history.
