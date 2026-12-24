# TLS and certificates: the handshake, chains, SNI, mutual TLS and shorter certificate lifetimes

Monday morning, and a site that worked on Friday shows a full-page browser warning. Nobody changed the code. The certificate expired over the weekend. Certificate errors are among the most common outages, and nearly all of them are avoidable once you know how TLS works.

A certificate is like a passport. A trusted authority vouches that the name matches the holder, it has an expiry date, and border control checks the issuer's stamp before letting you through.

## What TLS gives you

**Transport Layer Security (TLS)** protects a connection in three ways:

- **Encryption**: nobody on the path can read the data.
- **Integrity**: nobody can change the data without it being detected.
- **Server authentication**: the client can check that it is talking to the real server for that name.

**TLS 1.3** is the current version and **TLS 1.2** is still common. Older versions (SSL, TLS 1.0 and 1.1) are switched off in modern browsers and should be off on your servers.

## The handshake in plain words

1. **Client hello**: the client says which versions and ciphers it supports and includes **SNI (Server Name Indication)**, the hostname it wants. One IP address can host many sites, so the server uses SNI to choose the right certificate.
2. **Server certificate**: the server sends its certificate and the intermediate certificates.
3. **Key agreement**: both sides agree on fresh session keys. The server proves it holds the private key that matches the certificate.
4. **Encrypted data**: the HTTP request and everything after it travel encrypted.

TLS 1.3 completes the handshake in one round trip, which is one reason it is faster than TLS 1.2.

## Certificates and chains

A certificate binds a **public key** to one or more names, listed in the **Subject Alternative Name (SAN)** field, and it is signed by a **certificate authority (CA)**. The client checks a **chain**:

- The **leaf** certificate for `shop.example.com` is signed by an **intermediate** CA.
- The intermediate is signed by a **root** CA.
- The root is already in the client's **trust store**, shipped with the operating system or browser.

The server must send the leaf and the intermediates. It never needs to send the root. If it forgets the intermediate, some browsers still work because they already hold that intermediate, but curl, scripts and many apps fail.

## The usual errors

| Error | Cause | Fix |
|---|---|---|
| Expired | The certificate's end date has passed | Renew, then automate renewal |
| Name mismatch | The hostname isn't in the SAN list | Issue a certificate with the right names |
| Incomplete chain | The server doesn't send the intermediate | Install the full chain file |
| Not trusted | Self-signed, or issued by a private CA the client doesn't trust | Use a public CA, or add the private CA to the client's trust store |

## Worked example: read a server's chain

```bash
openssl s_client -connect shop.example.com:443 -servername shop.example.com </dev/null

openssl s_client -connect shop.example.com:443 -servername shop.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

The first command prints the certificate chain the server sent (each certificate's subject and issuer) and a verification result at the end; `Verify return code: 0 (ok)` means the chain checks out. `-servername` sends SNI, so you get the certificate for that name. The second command prints the leaf's subject, issuer, start and end dates and SAN list. If the chain shows only one certificate and the verification fails, the intermediate is missing.

## Certificate lifetimes are shrinking

The CA/Browser Forum sets the maximum lifetime of public TLS certificates. It was 398 days. It fell to **200 days on 15 March 2026**, falls to **100 days on 15 March 2027**, and to **47 days on 15 March 2029**. Manual renewal can't keep up with that, so automate it:

- The **ACME** protocol, used by **Let's Encrypt** and other CAs, issues and renews certificates automatically.
- **cert-manager** does this inside Kubernetes.
- Cloud services renew for you: **AWS Certificate Manager**, **Azure Key Vault** certificates and **Google Cloud Certificate Manager**.

Monitor expiry dates anyway, so a broken renewal is caught early.

## Mutual TLS

In normal TLS only the server shows a certificate. In **mutual TLS (mTLS)** the client presents one too, and the server checks it. It is used between services, so each one proves its identity, and service meshes set it up for every connection automatically.

## Where TLS ends

- **Termination** at a load balancer or proxy: TLS ends there, and traffic to the backend is plain HTTP inside your network. Certificates live in one place.
- **Re-encryption**: the proxy ends the client's TLS and opens a new TLS connection to the backend, for paths that must stay encrypted.
- **Passthrough**: the proxy forwards the encrypted bytes and the backend ends TLS.

## Try it

1. Run the first `openssl s_client` command against `example.com` and count the certificates in the chain.
2. Run the second command and read the `notAfter` date and the SAN list.
3. Run `curl -v https://example.com -o /dev/null` and find the TLS version and the certificate's subject in the output.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Installing only the leaf certificate, so clients without the intermediate fail.
- Testing with `openssl s_client` without `-servername` and seeing the wrong certificate.
- Renewing by hand and relying on a calendar reminder.
- Adding a new hostname to the site but not to the certificate's SAN list.
- Turning off certificate verification in a client to "fix" an error.

## Key terms

- **SNI**: the hostname sent in the client hello.
- **SAN**: the list of names a certificate is valid for.
- **Chain**: leaf, intermediates and root, each signed by the next.
- **ACME**: the protocol for automatic certificate issuance and renewal.
- **Mutual TLS**: both client and server present certificates.
