# Lab: Load-balance two web servers with nginx

**Goal**

Install nginx on node1 and node2 so that each serves a page with its own host name (node2 on port 8081, beside the container on 8080). Then make nginx on node1 a load balancer on port 8000 that shares requests between both servers, and watch the answers alternate.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Continue from the nftables lab: node2's firewall drops every input port it does not list, so this lab opens 8081 in the same file.
- Nothing else on node1 uses ports 80 or 8000. Check with `sudo ss -tlnp | grep -E ':(80|8000)\b'`, which should print nothing.

## Set up the backend on node2 (port 8081)

1. Open a shell on node2 and become root:

   ```bash
   multipass shell node2
   sudo -i
   ```

2. Install nginx and write a page with the short host name:

   ```bash
   apt-get update
   apt-get install -y nginx
   hostname -s > /var/www/html/index.html
   cat /var/www/html/index.html
   ```

   It prints `node2`. The `-s` matters if you gave node2 the full name `node2.lab.example` in an earlier lab. Ubuntu's default site lists `index.html` before its own sample page, so this file wins.

3. Move the default site from port 80 to 8081 (port 80 on node2 is already sent to the container by your nftables rules):

   ```bash
   sed -i 's/listen 80 default_server;/listen 8081 default_server;/; s/listen \[::\]:80 default_server;/listen [::]:8081 default_server;/' /etc/nginx/sites-available/default
   grep -n 'listen' /etc/nginx/sites-available/default | head -2
   nginx -t
   systemctl restart nginx
   ```

   `grep` shows `listen 8081 default_server;` and `listen [::]:8081 default_server;`. `nginx -t` ends with `test is successful`.

4. Open port 8081 in the firewall. Edit `/etc/nftables.conf` and add one line under the 8080 rule in the `input` chain:

   ```text
           tcp dport 8081 counter accept comment "nginx backend"
   ```

   Then check and load the file:

   ```bash
   nft -c -f /etc/nftables.conf && nft -f /etc/nftables.conf
   nft list chain inet filter input | grep 8081
   curl -s http://localhost:8081
   ```

   The rule is listed, and curl prints `node2`. nginx is enabled at install time on Ubuntu; confirm with `systemctl is-enabled nginx`.

5. Type `exit` twice to leave node2.

## Set up node1: backend and load balancer

1. Open a shell on node1, become root, and install nginx:

   ```bash
   multipass shell node1
   sudo -i
   apt-get update
   apt-get install -y nginx
   hostname -s > /var/www/html/index.html
   curl -s http://localhost
   ```

   curl prints `node1`. node1's default site stays on port 80 and is the first backend.

2. Check that node1 reaches the second backend:

   ```bash
   curl -s http://node2:8081
   ```

   It prints `node2`. If it times out, go back to step 4 on node2.

3. Write the load balancer site:

   ```bash
   cat > /etc/nginx/sites-available/lb <<'EOF'
   upstream web_pool {
       zone web_pool 64k;
       server 127.0.0.1:80;
       server node2:8081 max_fails=3 fail_timeout=30s;
   }

   server {
       listen 8000;
       listen [::]:8000;

       location / {
           proxy_pass http://web_pool;
           proxy_set_header Host $host;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   EOF
   ln -s /etc/nginx/sites-available/lb /etc/nginx/sites-enabled/lb
   ```

   The `upstream` block lists both servers. Round robin is the default method. The `zone` line keeps the rotation in shared memory, so every nginx worker process takes turns in the same order and the answers alternate even on a server with several CPUs.

## Test and reload

1. Test the configuration, then reload:

   ```bash
   nginx -t
   systemctl reload nginx
   ss -tlnp | grep ':8000'
   ```

   `nginx -t` prints `syntax is ok` and `test is successful`, and `ss` shows nginx listening on port 8000. If `nginx -t` reports an error, it names the file and line: fix it before reloading.

2. Send four requests in a loop:

   ```bash
   for i in 1 2 3 4; do curl -s http://node1:8000; done
   ```

   The answers alternate, for example:

   ```text
   node1
   node2
   node1
   node2
   ```

   It may start with node2; what matters is that they take turns.

3. See what happens when a backend fails. On node2, run `sudo systemctl stop nginx`, then repeat the loop on node1: every answer is now `node1`, because nginx skips the server that does not answer. Start it again with `sudo systemctl start nginx` on node2 and the alternation comes back.

4. Read the proxy's logs on node1 if something looks wrong: `tail /var/log/nginx/error.log` shows lines like `connect() failed (111: Connection refused) while connecting to upstream` for a stopped backend.

On a RHEL-family server, the same proxy also needs `setsebool -P httpd_can_network_connect 1`, a firewalld rule for port 8000, and the site file in `/etc/nginx/conf.d/lb.conf`.

**Check your work**

- On node1, `for i in 1 2 3 4; do curl -s http://node1:8000; done` returns node1 and node2 alternately.
- `systemctl is-enabled nginx` prints `enabled` on both servers, so the setup survives a reboot.

**Clean up**

Remove the load balancer site and reload nginx on node1, or keep it for the final mock exam:

```bash
rm /etc/nginx/sites-enabled/lb /etc/nginx/sites-available/lb
nginx -t && systemctl reload nginx
```

Keep nginx on both servers and the 8081 rule on node2. Type `exit` twice to leave node1.
