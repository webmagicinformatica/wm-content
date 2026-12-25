# Lab: Issue short-lived TLS certificates with the PKI secrets engine

**Goal:** turn Vault into a small certificate authority for octo-app: create a root CA, a role that allows only `octo-app.internal` names, issue a 24-hour certificate, check it with `openssl`, see the role refuse a wrong name and cap a long TTL, then revoke a certificate and find it in the CRL.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI, `jq` and `openssl`. About 20 minutes. No cloud account and no cost.

## Before you start

- The dev server `vault-lab` from the lab "Start a Vault dev server in Docker and talk to it three ways" is running (`docker start vault-lab` if it's stopped).
- Point the CLI at it and work in a lab folder:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
mkdir -p ~/vault-lab/pki && cd ~/vault-lab/pki
vault status
```

`vault status` shows `Sealed false`. A dev server keeps everything in memory: if it restarted, anything from an earlier run is gone, which is fine here.

- In production you'd keep the root CA offline and let Vault run an intermediate CA. One root is enough to see how the engine works.

## 1. Enable the engine and create a root CA

1. Enable PKI and raise its maximum TTL to ten years, so it can hold a long-lived root:

```bash
vault secrets enable pki
vault secrets tune -max-lease-ttl=87600h pki
```

Each prints `Success!`. Like every secrets engine, PKI is limited by its mount's maximum TTL, which defaults to 32 days.

2. Generate the root CA. Its private key is created inside Vault and never leaves it (`internal`):

```bash
vault write -field=certificate pki/root/generate/internal \
  common_name="octo-lab Root CA" issuer_name="root-2026" ttl=87600h > octo-root-ca.crt
openssl x509 -in octo-root-ca.crt -noout -subject -issuer -enddate
```

`subject` and `issuer` are both `CN = octo-lab Root CA` (a root signs itself), and `notAfter` is ten years from today.

3. Tell Vault which URLs to put in the certificates it issues, so clients can find the CA and the revocation list:

```bash
vault write pki/config/urls \
  issuing_certificates="$VAULT_ADDR/v1/pki/ca" \
  crl_distribution_points="$VAULT_ADDR/v1/pki/crl"
```

## 2. A role, then a certificate

4. A role is the policy for issuing: which names, which key type, which lifetime. Allow only names under `octo-app.internal`, for at most 72 hours:

```bash
vault write pki/roles/octo-app allowed_domains="octo-app.internal" allow_subdomains=true max_ttl=72h
```

Vault prints the full role, including defaults such as `key_type rsa`, `key_bits 2048` and `server_flag true`.

5. Issue a certificate for the API:

```bash
vault write -format=json pki/issue/octo-app common_name="api.octo-app.internal" ttl=24h > api.json
jq -r '.data | keys[]' api.json
jq -r .data.certificate api.json > api.crt
jq -r .data.private_key api.json > api.key
openssl x509 -in api.crt -noout -subject -issuer -enddate
openssl x509 -in api.crt -noout -text | grep -A1 "Subject Alternative Name"
openssl verify -CAfile octo-root-ca.crt api.crt
```

The keys include `ca_chain`, `certificate`, `expiration`, `issuing_ca`, `private_key`, `private_key_type` and `serial_number`. The certificate is for `CN = api.octo-app.internal`, issued by `octo-lab Root CA`, expires in 24 hours, and the Subject Alternative Name line reads `DNS:api.octo-app.internal`. `verify` prints `api.crt: OK`.

This is a dynamic secret: the private key was made just now, for this request, and Vault returned it once. Vault doesn't keep the private key; it keeps only the certificate. That's why short-lived certificates are practical: an app asks for a new one every day instead of a person renewing a two-year certificate by hand.

## 3. The role says no

6. Ask for a name outside the allowed domain:

```bash
vault write pki/issue/octo-app common_name="evil.example.com" ttl=1h
```

Error `400` with `common name evil.example.com not allowed by this role`.

7. Ask for a longer lifetime than the role allows:

```bash
vault write -format=json pki/issue/octo-app common_name="long.octo-app.internal" ttl=100h \
  | jq -r .data.certificate | openssl x509 -noout -enddate
date -u
```

No error: the certificate is issued, but `notAfter` is 72 hours from now, not 100. Vault caps the TTL at the role's `max_ttl` (and at the mount's maximum).

## 4. Revoke and check the CRL

8. List the certificates Vault knows, then revoke the API certificate by its serial number:

```bash
vault list pki/certs
SERIAL=$(jq -r .data.serial_number api.json)
vault write pki/revoke serial_number=$SERIAL
```

The list shows the CA and the two certificates you issued, by serial number. The revoke prints `state revoked` and the revocation time.

9. Download the certificate revocation list (CRL) and find the serial:

```bash
curl -s $VAULT_ADDR/v1/pki/crl/pem | openssl crl -noout -text | grep -A1 "Serial Number"
echo "$SERIAL" | tr -d : | tr 'a-f' 'A-F'
```

The CRL lists the serial (in capitals, without colons) with its revocation date; the second command prints your serial in the same form, and the two match. Clients that check the CRL now refuse `api.crt`, even though it hasn't expired. With short TTLs you often skip revocation and let certificates expire; for very high volumes a role can set `no_store=true`, at the cost of not being able to list or revoke its certificates.

## Check your work

- `openssl verify -CAfile octo-root-ca.crt api.crt` printed `api.crt: OK` before the revoke.
- The role refused `evil.example.com` and capped the 100-hour request at 72 hours.
- The CRL contains the API certificate's serial number.

## Clean up

Disable the engine (this deletes the CA and every certificate it issued) and remove the files:

```bash
vault secrets disable pki
cd ~ && rm -r ~/vault-lab/pki
```

Keep the dev server `vault-lab` for later labs.

## Troubleshooting

- **`path is already in use at pki/`.** You enabled it in an earlier attempt. Run `vault secrets disable pki`, then start again from step 1.
- **The root's `notAfter` is only 32 days away.** The `tune` in step 1 didn't run. Disable the engine and start again.
- **`openssl crl` says it can't load the CRL.** Check the URL with `curl -s $VAULT_ADDR/v1/pki/crl/pem | head -2`; it should start with `-----BEGIN X509 CRL-----`. Check `VAULT_ADDR` is set in this terminal.
