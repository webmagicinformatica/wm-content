# LDAP user and group accounts with SSSD

A company has forty servers. A new engineer joins, and someone has to create her account forty times, with the same UID everywhere, and remember to remove all forty copies when she leaves. Nobody does that for long. Instead, the accounts live in one **directory**, and every server asks it.

Local accounts are a guest list at each door; LDAP is one guest list that every door checks.

## What a directory gives you

**LDAP** (Lightweight Directory Access Protocol) is the standard way to store and look up users and groups in a central server. With a directory:

- each user and group is defined once, with one UID and GID everywhere;
- a password change or a removed account takes effect on every server;
- servers keep working for users who logged in before, even if the directory is briefly unreachable, when credential caching is on.

Common LDAP servers are **OpenLDAP** (the `slapd` daemon) and **389 Directory Server**. For the exam you configure the **client** side: a host that accepts users from an existing directory.

## The pieces on the client

| Piece | Job |
|---|---|
| **SSSD** (System Security Services Daemon) | talks to the LDAP server, caches answers |
| **NSS** (Name Service Switch) | answers "who is UID 5001?" for every program; `/etc/nsswitch.conf` says where to look |
| **PAM** (Pluggable Authentication Modules) | checks passwords and sets up the login session |

A lookup such as `id ldapuser` goes: program, NSS, SSSD, LDAP server, and back. A login also passes through PAM, which asks SSSD to check the password.

Install the client:

```bash
# Ubuntu
sudo apt install sssd-ldap ldap-utils
# RHEL family
sudo dnf install sssd openldap-clients oddjob-mkhomedir
```

## /etc/sssd/sssd.conf

```ini
[sssd]
services = nss, pam
domains = example.com

[domain/example.com]
id_provider = ldap
auth_provider = ldap
ldap_uri = ldaps://ldap.example.com
ldap_search_base = dc=example,dc=com
ldap_tls_reqcert = demand
ldap_tls_cacert = /etc/ssl/certs/ldap-ca.crt
cache_credentials = true
```

- `domains` names the domain sections to use; each has its own `[domain/<name>]` block.
- `id_provider = ldap` takes users and groups from LDAP; `auth_provider = ldap` checks passwords there too.
- `ldap_uri` is the server. `ldaps://` uses TLS from the start; with `ldap://`, add `ldap_id_use_start_tls = true`. SSSD will not send passwords over an unencrypted connection.
- `ldap_search_base` is where in the directory tree to look.
- `ldap_tls_cacert` is the certificate of the authority that signed the server's certificate, and `ldap_tls_reqcert = demand` refuses servers that do not match it.

The file must be owned by root with mode **0600**, or SSSD refuses to start:

```bash
sudo chown root:root /etc/sssd/sssd.conf
sudo chmod 600 /etc/sssd/sssd.conf
sudo systemctl enable --now sssd
sudo systemctl restart sssd
```

Every option is described in `man sssd.conf` and `man sssd-ldap`.

## Wiring SSSD into NSS and PAM

**RHEL family**: `authselect` writes `/etc/nsswitch.conf` and the PAM files for you.

```bash
sudo authselect select sssd with-mkhomedir --force
sudo systemctl enable --now oddjobd
```

`with-mkhomedir` creates a home directory at a user's first login, done by the `oddjobd` service.

**Ubuntu**: installing the SSSD packages adds `sss` to `/etc/nsswitch.conf` and to PAM. For home directories, enable the `pam_mkhomedir` module:

```bash
sudo pam-auth-update --enable mkhomedir
```

Either way, check `/etc/nsswitch.conf`. The `passwd` and `group` lines must include `sss` after `files`:

```text
passwd:  files systemd sss
group:   files systemd sss
```

`files` first means local accounts, including root, still work when the directory is down.

An older client, **nslcd** (from the `nss-pam-ldapd` packages), does the same job without SSSD's caching. You may meet it on older systems; for new setups use SSSD.

## Verifying

```bash
getent passwd ldapuser
id ldapuser
su - ldapuser
```

- `getent passwd ldapuser` prints a passwd-style line that came from the directory. Note that plain `getent passwd`, with no name, usually lists only local users, because SSSD does not list a whole directory by default.
- `id ldapuser` shows the UID and the groups, including LDAP groups.
- `su - ldapuser` proves PAM and the home directory work.

When nothing comes back:

- `journalctl -u sssd` shows connection and certificate errors.
- `sudo sss_cache -E` clears SSSD's cache, so changes in the directory or in `sssd.conf` show up at once.
- `ldapsearch -H ldaps://ldap.example.com -x -b dc=example,dc=com uid=ldapuser` tests the server directly, without SSSD.

## Worked example

Task: "Configure `node2` to accept users from the LDAP server at `ldap.example.com`, base `dc=example,dc=com`. User `ldapuser` must be able to log in and get a home directory."

1. `ssh node2`, `sudo -i`, install `sssd-ldap` and `ldap-utils`.
2. Write `/etc/sssd/sssd.conf` as above, `chmod 600`, restart `sssd`.
3. Run `pam-auth-update --enable mkhomedir`.
4. Verify: `getent passwd ldapuser`, `id ldapuser`, `su - ldapuser -c pwd` prints `/home/ldapuser`.
5. `exit` back to `node1`.

## Try it

Without an LDAP server you can still practise the client side on `node2`:

1. Install the packages, then read `man sssd.conf` and search `/ldap_uri` in `man sssd-ldap`.
2. Run `grep -E '^(passwd|group):' /etc/nsswitch.conf` and check for `sss`.
3. Clean up: `sudo apt remove sssd-ldap ldap-utils` if you do not want to keep them.

## Exam tips

- `chmod 600 /etc/sssd/sssd.conf`, or SSSD will not start.
- RHEL family: `authselect select sssd with-mkhomedir` and enable `oddjobd`. Ubuntu: `pam-auth-update --enable mkhomedir`.
- Verify with `getent passwd <user>` and `id <user>`, not with plain `getent passwd`.
- After any change, restart `sssd` and run `sss_cache -E`; read `journalctl -u sssd` when lookups fail.

## Key terms

- **LDAP**: a protocol and data model for a central directory of users and groups.
- **SSSD**: the client daemon that fetches and caches directory accounts.
- **NSS**: the system that answers user and group lookups, configured in `/etc/nsswitch.conf`.
- **PAM**: the framework that checks passwords and sets up login sessions.
