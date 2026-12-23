# Work with SSL/TLS certificates: openssl create, inspect and verify

A colleague asks why the internal dashboard shows a certificate warning, and whether the certificate expires before the holidays. You need to read the certificate, see who issued it and for which names, and maybe make a new one. All of that is done with one tool, `openssl`, and the LFCS exam expects you to use it from the command line.

## What a certificate proves

A **certificate** binds a public key to a name, and is signed by an issuer. Its main fields:

- **Subject**: who the certificate is for, for example `CN=node1.lab.example`.
- **Issuer**: who signed it. In a **self-signed** certificate, subject and issuer are the same.
- **Validity**: `notBefore` and `notAfter`, the dates between which it is valid.
- **Subject Alternative Name (SAN)**: the host names (and IP addresses) it is valid for. Browsers and `curl` check the SAN, not the CN, so a certificate without the right SAN fails even if the CN matches.

A client trusts a certificate when it can follow the **chain** of signatures up to a **certificate authority (CA)** in its trust store. The matching **private key** stays on the server and must stay secret.

## Create a key and a self-signed certificate

One command makes both, with OpenSSL 3 (current Ubuntu LTS and RHEL 9 or later):

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout node1.key -out node1.crt -days 365 \
  -subj "/CN=node1.lab.example" \
  -addext "subjectAltName=DNS:node1.lab.example"
```

- `-x509` writes a self-signed certificate instead of a request.
- `-newkey rsa:2048` creates a new 2048-bit RSA key; `-nodes` leaves the key unencrypted so a service can read it at start (newer releases also accept `-noenc`).
- `-days 365` sets the validity; `-subj` sets the subject without questions.
- `-addext` adds the SAN. List several names with commas: `DNS:node1.lab.example,DNS:node1`.

You can also make the key on its own first: `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out node1.key`.

## A CSR for a real CA, or your own small CA

A **certificate signing request (CSR)** carries your public key and the names you want. You send it to a CA, which returns the signed certificate.

```bash
openssl req -new -key web.key -out web.csr \
  -subj "/CN=web.lab.example" -addext "subjectAltName=DNS:web.lab.example"
openssl req -in web.csr -noout -text      # read it back
```

In a lab you can be the CA yourself. Make a CA certificate once, then sign requests with it:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt \
  -days 3650 -subj "/CN=Lab CA"
openssl x509 -req -in web.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out web.crt -days 365 -copy_extensions copy
```

`-copy_extensions copy` (OpenSSL 3) keeps the SAN from the request; without it the signed certificate has no SAN.

## Inspect certificates and keys

```bash
openssl x509 -in node1.crt -noout -text            # everything
openssl x509 -in node1.crt -noout -subject -issuer # who for, who by
openssl x509 -in node1.crt -noout -dates           # notBefore and notAfter
openssl x509 -in node1.crt -noout -ext subjectAltName
openssl x509 -in node1.crt -noout -checkend 2592000
```

`-checkend` takes seconds: it prints "Certificate will not expire" if the certificate is still valid 30 days from now, and exits with status 1 if not, which suits a monitoring script.

To check that a key matches a certificate, compare their public keys:

```bash
openssl x509 -in node1.crt -noout -pubkey | sha256sum
openssl pkey -in node1.key -pubout | sha256sum
```

The two hashes must be identical.

## Check a server and verify a chain

```bash
openssl s_client -connect node1.lab.example:443 \
  -servername node1.lab.example -CAfile node1.crt < /dev/null
```

`s_client` connects like a client and prints the certificate the server sends. `-servername` sends the name the server should answer for (SNI), and `< /dev/null` makes it exit instead of waiting for input. Near the end, `Verify return code: 0 (ok)` means the chain checked out; code 18 means a self-signed certificate that you have not told it to trust. To check a file against a CA without a server, use `openssl verify -CAfile ca.crt web.crt`, which prints `web.crt: OK`.

## Trust a CA, and protect keys

To make every program on a host trust your lab CA:

| | Ubuntu | RHEL family |
|---|---|---|
| Copy the CA to | `/usr/local/share/ca-certificates/lab-ca.crt` | `/etc/pki/ca-trust/source/anchors/lab-ca.crt` |
| Then run | `update-ca-certificates` | `update-ca-trust` |

On Ubuntu the file name must end in `.crt`. Private keys should be owned by root with mode `600` (`chmod 600 node1.key`); the certificate itself is public and can be `644`.

## Worked example

You create `node1.key` and `node1.crt` with the `req -x509` command above. `openssl x509 -noout -dates` shows `notAfter` one year away, and `-ext subjectAltName` shows `DNS:node1.lab.example`. After nginx starts serving it, `openssl s_client -CAfile node1.crt` from another host ends with `Verify return code: 0 (ok)`.

## Try it

1. In a new folder, run the `openssl req -x509` command above.
2. Read it with `openssl x509 -in node1.crt -noout -subject -issuer -dates`.
3. Check the SAN with `-ext subjectAltName`.
4. Compare the public-key hashes of the key and the certificate.
5. Run `openssl x509 -in node1.crt -noout -checkend 31536000` and explain the answer.
6. Clean up: delete the folder.

## Exam tips

- Always add the SAN with `-addext`; a task that is checked with `curl` fails without it. (EC)
- Use `-subj` so `openssl req` does not stop to ask questions. (EC)
- `openssl x509 -noout -dates` or `-enddate` answers "when does it expire" directly. (EC)
- Set the key to mode 600 and keep paths exactly as the task gives them. (EC)
- `man openssl-req` and `man openssl-x509` hold every option. (EC)

## Key terms

- **Certificate**: a signed document that binds a public key to one or more names.
- **SAN**: Subject Alternative Name, the list of names a certificate is valid for.
- **CA**: certificate authority, an issuer that clients trust.
- **CSR**: certificate signing request, sent to a CA to get a certificate.
- **Self-signed certificate**: a certificate signed by its own key, trusted only where you install it.
- **SNI**: Server Name Indication, the host name a client sends so the server picks the right certificate.
