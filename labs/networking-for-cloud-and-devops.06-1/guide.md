# Lab: TLS with your own certificate authority

**Goal:** read a real certificate chain, build a small certificate authority (a root and an intermediate), serve HTTPS from nginx with your certificate, break it three ways and record the errors, then turn on HTTP/2.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 30 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace and run `scripts/reset.sh`. Create `tls-notes.md` for the errors you will collect. The `.gitignore` from the setup lab keeps `tls/pki/` out of Git, so your private keys never reach GitHub.

## Read a real certificate chain

1. Connect to a public site and print every certificate it sends:

```bash
openssl s_client -connect github.com:443 -servername github.com -showcerts </dev/null 2>/dev/null | grep -E '^ *[0-9] s:|^ *i:|^ *v:|Verify return'
```

Certificate `0` is the server's own: its subject (`s:`) names the site. Its issuer (`i:`) is the subject of certificate `1`, an intermediate CA. The `v:` lines give `NotBefore` and `NotAfter`. `Verify return code: 0 (ok)` means the chain ends at a root your Codespace trusts. `-servername` sends SNI, so the server knows which certificate to present.

2. Read the names and dates of the server certificate:

```bash
openssl s_client -connect github.com:443 -servername github.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

Note the Subject Alternative Names (the `DNS:` entries) and how many days the certificate lives between `notBefore` and `notAfter`.

## Build a root, an intermediate and a server certificate

1. Create the root CA:

```bash
mkdir -p tls/pki && cd tls/pki
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Lab Root CA"
```

2. Create the intermediate CA, signed by the root:

```bash
openssl req -newkey rsa:2048 -nodes -keyout int.key -out int.csr -subj "/CN=Lab Intermediate CA"
printf "basicConstraints=critical,CA:TRUE,pathlen:0\nkeyUsage=critical,keyCertSign,cRLSign\n" > int.ext
openssl x509 -req -in int.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 180 -extfile int.ext -out int.crt
```

3. Create the server certificate for `web.lab.internal`, signed by the intermediate, with the name in the Subject Alternative Name (clients check the SAN, not the CN):

```bash
openssl req -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=web.lab.internal"
printf "subjectAltName=DNS:web.lab.internal\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n" > server.ext
openssl x509 -req -in server.csr -CA int.crt -CAkey int.key -CAcreateserial -days 30 -extfile server.ext -out server.crt
cat server.crt int.crt > fullchain.crt
cp fullchain.crt served.crt
openssl verify -CAfile ca.crt -untrusted int.crt server.crt
```

The last command prints `server.crt: OK`. `fullchain.crt` is the server certificate followed by the intermediate: what a server must send. `served.crt` is the file nginx will use; you will swap its contents to break things.

4. Create an expired certificate for the same name, with a validity window in the past. `openssl ca` accepts exact start and end dates:

```bash
mkdir -p ca-db && touch ca-db/index.txt && echo 1000 > ca-db/serial
cat > expired.cnf <<'EOF'
[ ca ]
default_ca = lab

[ lab ]
database      = ca-db/index.txt
new_certs_dir = ca-db
serial        = ca-db/serial
default_md    = sha256
policy        = any_name

[ any_name ]
commonName = supplied

[ server ]
subjectAltName   = DNS:web.lab.internal
basicConstraints = CA:FALSE
extendedKeyUsage = serverAuth
EOF
openssl ca -batch -config expired.cnf -cert int.crt -keyfile int.key -in server.csr -out expired.crt \
  -startdate 20250101000000Z -enddate 20250201000000Z -extensions server -notext
cat expired.crt int.crt > expired-chain.crt
cd ../..
```

`openssl x509 -in tls/pki/expired.crt -noout -dates` shows `notAfter=Feb  1 00:00:00 2025 GMT`.

## Serve HTTPS from nginx

1. Create the nginx site and the Compose file:

```bash
mkdir -p tls/conf.d
cat > tls/conf.d/default.conf <<'EOF'
server {
    listen 443 ssl;
    server_name web.lab.internal;

    ssl_certificate     /etc/nginx/pki/served.crt;
    ssl_certificate_key /etc/nginx/pki/server.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        default_type text/plain;
        return 200 "hello over TLS from web.lab.internal\n";
    }
}
EOF
cat > tls/compose.yaml <<'EOF'
name: tls-lab
services:
  web:
    image: nginx:alpine
    container_name: tls-web
    labels:
      netlab: "1"
    ports:
      - "8443:443"
    volumes:
      - ./conf.d:/etc/nginx/conf.d:ro
      - ./pki:/etc/nginx/pki:ro
networks:
  default:
    labels:
      netlab: "1"
EOF
cd tls && docker compose up -d
sleep 2
```

The folders are mounted rather than single files, so edits you make later reach the container. After each `nginx -s reload` the commands wait a second, because nginx starts new worker processes in the background.

2. Call it without trusting your CA. `--resolve` makes curl use `127.0.0.1` for the name, so you need no DNS record:

```bash
curl -sS --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443
```

It fails with a `curl: (60)` error that says `unable to get local issuer certificate`: the chain ends at a root curl doesn't know. The words around that phrase depend on your curl version.

3. Trust your root for this one call:

```bash
curl -v --cacert pki/ca.crt --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443
```

In the verbose output find `SSL connection using TLSv1.3`, `subject: CN=web.lab.internal`, `issuer: CN=Lab Intermediate CA`, a `subjectAltName` line saying that `web.lab.internal` matches the certificate, and `SSL certificate verified` (older curl versions print `SSL certificate verify ok`). The body is `hello over TLS from web.lab.internal`. Note `ALPN: server accepted http/1.1`.

## Break it three ways

Record each error in your notes.

1. **Wrong name.** Ask for a name the certificate doesn't cover:

```bash
curl -sS --cacert pki/ca.crt --resolve wrong.lab.internal:8443:127.0.0.1 https://wrong.lab.internal:8443
```

Error: `curl: (60) SSL: no alternative certificate subject name matches target hostname 'wrong.lab.internal'`.

2. **Expired certificate.** Serve the expired chain and reload nginx:

```bash
cp pki/expired-chain.crt pki/served.crt
docker compose exec web nginx -s reload
sleep 1
curl -sS --cacert pki/ca.crt --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443
```

Error: `curl: (60)` with `certificate has expired`.

3. **Missing intermediate.** Serve only the server certificate:

```bash
cp pki/server.crt pki/served.crt
docker compose exec web nginx -s reload
sleep 1
curl -sS --cacert pki/ca.crt --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443
openssl s_client -connect 127.0.0.1:8443 -servername web.lab.internal -CAfile pki/ca.crt </dev/null 2>/dev/null | grep -E '^ *[0-9] s:|Verify return'
```

curl says `unable to get local issuer certificate` again, even though you passed the root: it can't build the path from the server certificate to the root without the intermediate. `openssl s_client` shows only certificate `0` and `Verify return code: 21 (unable to verify the first certificate)`. Some browsers hide this problem by fetching or caching intermediates, which is why it often appears first in scripts and API clients.

4. Put the full chain back:

```bash
cp pki/fullchain.crt pki/served.crt
docker compose exec web nginx -s reload
sleep 1
```

## Turn on HTTP/2

1. Add `http2 on;` under the `listen` line and reload:

```bash
sed -i 's/    listen 443 ssl;/    listen 443 ssl;\n    http2 on;/' conf.d/default.conf
docker compose exec web nginx -t
docker compose exec web nginx -s reload
sleep 1
```

`nginx -t` prints `syntax is ok` and `test is successful`.

2. Confirm the protocol:

```bash
curl -v --http2 --cacert pki/ca.crt --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443 2>&1 | grep -E 'SSL connection|ALPN|using HTTP|< HTTP'
```

You see `SSL connection using TLSv1.3`, `ALPN: server accepted h2`, `using HTTP/2` and `< HTTP/2 200`. The client and server agreed on HTTP/2 inside the TLS handshake, through ALPN.

## Check your work

- `curl --cacert pki/ca.crt --resolve web.lab.internal:8443:127.0.0.1 https://web.lab.internal:8443` returns the page over TLS 1.3 and HTTP/2.
- Your notes hold the exact error for the wrong name, the expired certificate and the missing intermediate.

## Clean up

1. In `tls/`, run `docker compose down`. It removes the container and its network.
2. Run `scripts/reset.sh` from the repository root (`cd ..` first).
3. Keep `tls/pki` if you like; it is ignored by Git. Delete it with `rm -rf tls/pki` when you no longer need it. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
