# Azure SQL platform security: Microsoft Entra-only authentication, firewall rules, private access, TDE and Always Encrypted

An old connection string turns up in a shared folder: a SQL login called `sqladmin` and its password, for a server that also has the firewall rule **Allow Azure services and resources to access this server** turned on. Anyone who finds that string, from almost anywhere in Azure, can try it. Securing Azure SQL means closing each of those doors in turn: who can sign in, from where, and what they can read if they get in.

## Layer 1: authentication

- **Microsoft Entra admin**: set one Entra user or, better, a group as the admin of the logical server or managed instance. It must exist before you can enable Entra-only authentication.
- **Microsoft Entra-only authentication**: turns off SQL authentication for the whole server or instance, including the SQL server admin. Existing SQL logins can't connect. Enabling it needs Owner, Contributor or **SQL Security Manager**; the **SQL Server Contributor** role can't, by design (separation of duties).
- **Contained database users** from Entra identities: `CREATE USER [name] FROM EXTERNAL PROVIDER;` creates a user in one database for an Entra user, group or app, with no server login.
- **Managed identities for apps**: an App Service or Function connects with its managed identity, so there is no password in the connection string.

```bash
az sql server ad-admin create -g rg-data -s sql-contoso-prod \
  --display-name "SQL Admins" --object-id <group-object-id>
az sql server ad-only-auth enable -g rg-data -n sql-contoso-prod
```

## Layer 2: network

- **Server-level IP firewall rules** apply to every database; **database-level IP firewall rules** (set with T-SQL `sp_set_database_firewall_rule`) apply to one database.
- **Allow Azure services and resources to access this server** adds a rule for all Azure IP addresses, including other customers' resources. Avoid it.
- **Virtual network rules** admit a subnet that has the `Microsoft.Sql` service endpoint.
- **Private endpoints** give the server a private IP address in your virtual network. Then set **Public network access** to **Disable**, and only private endpoint connections are accepted. With public access disabled, you can't add firewall rules at all.
- **Minimum TLS version**: TLS 1.0 and 1.1 are retired, and the lowest minimum you can set is TLS 1.2. Set it explicitly so policies can check it.
- **Outbound firewall rules**: with **Restrict outbound networking** on, the server can only reach the FQDNs you list, which limits data exfiltration.

**Azure SQL Managed Instance** is different: it lives in a **delegated subnet** inside your virtual network. Its **public endpoint is off by default**. If you turn it on, it listens on **port 3342**, and you must also add an inbound NSG rule for that port. Enabling it is a two-step job: the instance admin turns it on and a network admin opens the NSG.

## Layer 3: transparent data encryption (TDE)

TDE encrypts data files, logs and backups at rest. It's **on by default** for new databases, with a **service-managed key**.

- With **customer-managed keys**, the **TDE protector** is a key in **Azure Key Vault** or **Managed HSM**. It wraps the database encryption key. The server reaches it through a managed identity with the **Key Vault Crypto Service Encryption User** role (get, wrap key, unwrap key).
- **Database-level CMK** (Azure SQL Database only) gives one database its own TDE protector, through a user-assigned managed identity.
- If the protector becomes inaccessible, the database becomes inaccessible too. Keep old key versions so that backups can still be restored.

## Layer 4: Always Encrypted

TDE protects data on disk, but administrators who can query the database still see plaintext. **Always Encrypted** encrypts chosen columns in the **client driver**. The column master key stays with the client, for example in Key Vault, so the database engine and its administrators never see the plaintext.

- **Deterministic** encryption: the same value always gives the same ciphertext, so equality lookups and joins work, but patterns can leak.
- **Randomized** encryption: stronger, but the server can't search or compare the column.
- **Always Encrypted with secure enclaves** lets the engine run richer queries, such as pattern matching and range comparisons, inside a protected enclave. Azure SQL Database uses VBS enclaves; check the current documentation for regions and attestation.

## Three more controls, in one line each

- **Dynamic data masking** hides part of a value, such as most of a card number, from users who lack the UNMASK permission. It isn't encryption.
- **Row-level security** filters rows per user with a security predicate function.
- **Ledger tables** make tampering with rows detectable with a cryptographic history.

## Checking at scale

Azure Policy built-ins and Defender for Cloud recommendations cover these settings, for example **Azure SQL Database should have Microsoft Entra-only authentication enabled**, **Auditing on SQL server should be enabled**, public network access disabled, and **SQL servers should use customer-managed keys to encrypt data at rest**. Use a Deny effect for Entra-only authentication.

## Worked example

Contoso's `sql-contoso-prod` holds a payments database.

1. It sets the group **SQL Admins** as Microsoft Entra admin, then enables Microsoft Entra-only authentication.
2. The orders app gets a contained user for its managed identity: `CREATE USER [app-orders] FROM EXTERNAL PROVIDER; ALTER ROLE db_datareader ADD MEMBER [app-orders];`
3. It adds a private endpoint in `vnet-data`, deletes the "Allow Azure services" rule, sets **Public network access** to **Disable** and the minimum TLS version to 1.2.
4. TDE moves to a customer-managed key in `kv-contoso-cmk`.
5. The `CardNumber` column gets Always Encrypted with randomized encryption, because nobody searches by card number.

## Try it

1. Create a test logical server with a Microsoft Entra admin (you), and a Basic or serverless database.
2. On **Security > Networking**, note the **Public network access** setting and the **Connectivity** tab's **Minimum TLS Version**.
3. Run `az sql server ad-only-auth enable -g <rg> -n <server>`, then try to connect with the SQL admin login and read the error.
4. Connect with your Entra account instead; it works. Run `SELECT SERVERPROPERTY('IsExternalAuthenticationOnly');` and see `1`.
5. Clean up: `az sql server delete -g <rg> -n <server> --yes`.

## Exam tips

- **Microsoft Entra-only authentication** needs the Entra admin set first; SQL Server Contributor can't toggle it.
- With **Public network access** disabled, only private endpoints connect and firewall rules can't be edited.
- SQL Managed Instance: delegated subnet, public endpoint off by default, port **3342** plus an NSG rule.
- **TDE** protects at rest and is on by default; **Always Encrypted** keeps keys with the client. Deterministic allows equality lookups; randomized doesn't.

## Key terms

- **TDE protector**: the key that encrypts each database encryption key.
- **Contained database user**: a user defined in the database, not tied to a server login.
- **Column master key**: the client-held key that protects Always Encrypted column keys.
- **Delegated subnet**: a subnet dedicated to one Azure service, here SQL Managed Instance.
