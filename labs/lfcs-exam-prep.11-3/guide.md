# Lab: Make and check a certificate for nginx

**Goal**

Create a private key and a self-signed certificate for `node1.lab.example` with a subjectAltName, serve HTTPS with it from nginx on node1, read the certificate's dates, subject and SAN with `openssl x509`, and prove from node2 that a client which trusts the certificate connects without any error.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Both servers are running, and from node1 `ssh node2 hostname` prints `node2`.
- nginx is on node1 from the load-balancing lab. If you removed it, the first step installs it again.
- OpenSSL 3 is installed on current Ubuntu LTS, so `openssl req` accepts `-addext`. Check with `openssl version`.

## Create the key and the self-signed certificate on node1

1. Open a shell on node1 and become root:

   ```bash
   multipass shell node1
   sudo -i
   ```

2. Make sure nginx is installed and running:

   ```bash
   apt install -y nginx
   systemctl is-active nginx
   ```

   The second command prints `active`.

3. Create the key and the certificate in one command. The key goes to `/etc/ssl/private`, which only root (and the `ssl-cert` group) can enter, and the certificate to `/etc/ssl/certs`:

   ```bash
   openssl req -x509 -newkey rsa:2048 -nodes \
     -keyout /etc/ssl/private/node1.key \
     -out /etc/ssl/certs/node1.crt \
     -days 365 \
     -subj "/CN=node1.lab.example" \
     -addext "subjectAltName=DNS:node1.lab.example"
   ```

   OpenSSL prints a line of dots and plus signs while it generates the key, then a line of dashes. No questions are asked, because `-subj` gives the subject.

4. Lock down the key and check both files:

   ```bash
   chown root:root /etc/ssl/private/node1.key
   chmod 600 /etc/ssl/private/node1.key
   ls -l /etc/ssl/private/node1.key /etc/ssl/certs/node1.crt
   ```

   The key shows `-rw-------` and owner `root`. The certificate is public and shows `-rw-r--r--`.

On Rocky Linux the usual places are `/etc/pki/tls/private/` and `/etc/pki/tls/certs/`; the `openssl` command is the same.

## Serve HTTPS with nginx

1. Create a page and an HTTPS site:

   ```bash
   mkdir -p /var/www/tls
   echo "Hello from node1 over HTTPS" > /var/www/tls/index.html

   cat > /etc/nginx/sites-available/node1-tls <<'EOF'
   server {
       listen 443 ssl;
       server_name node1.lab.example;

       ssl_certificate     /etc/ssl/certs/node1.crt;
       ssl_certificate_key /etc/ssl/private/node1.key;

       root /var/www/tls;
       index index.html;
   }
   EOF
   ln -s /etc/nginx/sites-available/node1-tls /etc/nginx/sites-enabled/node1-tls
   ```

   On Rocky Linux, put the same `server` block in `/etc/nginx/conf.d/node1-tls.conf` instead; there are no `sites-` folders.

2. Test the configuration and reload:

   ```bash
   nginx -t
   systemctl reload nginx
   ss -tlnp | grep ':443'
   ```

   `nginx -t` reports `syntax is ok` and `test is successful`. `ss` shows nginx listening on port 443. If you turned on a firewall on node1, allow the port as well (`ufw allow 443/tcp`; on Rocky Linux `firewall-cmd --permanent --add-service=https` and `firewall-cmd --reload`).

3. Test locally on node1. `--resolve` points the name at this host just for this request:

   ```bash
   curl --cacert /etc/ssl/certs/node1.crt \
     --resolve node1.lab.example:443:127.0.0.1 https://node1.lab.example
   ```

   It prints `Hello from node1 over HTTPS`.

## Inspect the certificate

1. Read the subject, issuer and dates:

   ```bash
   openssl x509 -in /etc/ssl/certs/node1.crt -noout -subject -issuer -dates
   ```

   Both `subject` and `issuer` are `CN = node1.lab.example`, because the certificate is self-signed. `notBefore` is today and `notAfter` is one year later.

2. Read the SAN:

   ```bash
   openssl x509 -in /etc/ssl/certs/node1.crt -noout -ext subjectAltName
   ```

   It prints `X509v3 Subject Alternative Name:` and `DNS:node1.lab.example`. `-noout -text` shows every field, if you want to see the rest.

3. Confirm that the key belongs to the certificate. The two hashes must be identical:

   ```bash
   openssl x509 -in /etc/ssl/certs/node1.crt -noout -pubkey | sha256sum
   openssl pkey -in /etc/ssl/private/node1.key -pubout | sha256sum
   ```

4. Copy the certificate (never the key) to node2, then leave the root shell:

   ```bash
   exit
   scp /etc/ssl/certs/node1.crt node2:
   ```

   You are user `ubuntu` again, and `scp` uses your SSH key, so `node1.crt` lands in ubuntu's home folder on node2.

## Check it from node2

1. Go to node2. It needs to know the name `node1.lab.example`, so add it to `/etc/hosts` with node1's address:

   ```bash
   ssh node2
   getent hosts node1
   echo "$(getent hosts node1 | awk '{print $1; exit}') node1.lab.example" | sudo tee -a /etc/hosts
   getent hosts node1.lab.example
   ```

   The last command prints node1's address and `node1.lab.example`. If it was already there from an earlier lab, remove the duplicate line with `sudo nano /etc/hosts`.

2. Check the server with `openssl s_client`:

   ```bash
   openssl s_client -connect node1.lab.example:443 \
     -servername node1.lab.example -CAfile node1.crt < /dev/null
   ```

   Near the top you see the certificate chain with `CN = node1.lab.example`, and near the end `Verify return code: 0 (ok)`. Run it again without `-CAfile node1.crt`: the code becomes `18 (self-signed certificate)`, because node2 does not trust it yet.

3. Check it with curl, first without and then with the certificate:

   ```bash
   curl https://node1.lab.example
   curl --cacert node1.crt https://node1.lab.example
   ```

   The first command fails with `SSL certificate problem: self-signed certificate`. The second prints `Hello from node1 over HTTPS`.

**Check your work**

On node2, in ubuntu's home folder:

```bash
curl --cacert node1.crt https://node1.lab.example
```

The lab is done when it returns the page without a certificate error. If curl reports that no alternative certificate subject name matches, the SAN is missing: check step 2 of "Inspect the certificate". If it cannot resolve the host, check the `/etc/hosts` line on node2. Run `exit` to go back to node1.

**Clean up**

You can keep the HTTPS site for the final mock exam. To remove it instead, on node1:

```bash
sudo rm /etc/nginx/sites-enabled/node1-tls /etc/nginx/sites-available/node1-tls
sudo rm -r /var/www/tls
sudo nginx -t && sudo systemctl reload nginx
```

Either way, the key stays readable by root only: `sudo ls -l /etc/ssl/private/node1.key` shows `-rw-------`. If you delete the certificate and key as well, delete `~/node1.crt` on node2 too. The `/etc/hosts` line on node2 is harmless and can stay.
