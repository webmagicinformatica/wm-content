# Lab: Serve a web page from a custom folder with SELinux enforcing

**Goal**

Serve a web page with Apache (`httpd`) from `/srv/web` on rocky1 while SELinux stays in enforcing mode. You will watch the request fail, find the denial in the audit log, fix the file labels the persistent way, and then make Apache also listen on port 8081 with an SELinux port label.

**Where and cost**

- **Environment:** your Rocky Linux lab VM, rocky1 (see the lab setup lesson), as a user with `sudo`. Everything runs in its terminal.
- **Time:** about 15 minutes.
- **Cost:** free. The packages come from the Rocky Linux repositories.

**Before you start**

- Start rocky1 and log in. If you use VirtualBox or UTM, take a snapshot first so you can roll back.
- Run `getenforce`. It must print `Enforcing`. If it prints `Permissive`, run `sudo setenforce 1` and set `SELINUX=enforcing` in `/etc/selinux/config`.

## Install Apache and point it at /srv/web

1. Install the web server and the SELinux management tools:

   ```bash
   sudo dnf install -y httpd policycoreutils-python-utils
   ```

   The output ends with `Complete!`, or says the packages are already installed.

2. Create the folder and a page:

   ```bash
   sudo mkdir -p /srv/web
   echo '<h1>Hello from /srv/web on rocky1</h1>' | sudo tee /srv/web/index.html
   ```

3. Add a configuration file that moves the document root. Files in `/etc/httpd/conf.d/` are read after the main configuration, so this `DocumentRoot` replaces the default `/var/www/html`:

   ```bash
   sudo tee /etc/httpd/conf.d/srv-web.conf <<'EOF'
   DocumentRoot "/srv/web"
   <Directory "/srv/web">
       Require all granted
   </Directory>
   EOF
   ```

4. Check the syntax, then enable and start Apache:

   ```bash
   sudo apachectl configtest
   sudo systemctl enable --now httpd
   ```

   `configtest` prints `Syntax OK`. `systemctl is-active httpd` prints `active`.

## See SELinux block the page

1. Ask for the page and show only the status line:

   ```bash
   curl -sI http://localhost/ | head -n 1
   ```

   You get `HTTP/1.1 403 Forbidden`. The permissions are fine (`ls -l /srv/web` shows the file is readable by everyone), so the block comes from SELinux.

2. Look at the labels:

   ```bash
   ls -Zd /srv/web
   ls -Z /srv/web/index.html
   ```

   Both show the type `var_t`, the generic label for files under `/srv`. Apache runs as `httpd_t`, which is not allowed to read `var_t` files.

3. Find the denial in the audit log:

   ```bash
   sudo ausearch -m AVC -ts recent
   ```

   Look for a line with `avc:  denied`, `comm="httpd"`, `scontext=system_u:system_r:httpd_t:s0` and `tcontext=...:var_t:s0`. The permission in braces is usually `{ getattr }` or `{ read }`.

## Fix the labels without changing the mode

1. Add a file-context rule for the folder and everything in it, then apply it:

   ```bash
   sudo semanage fcontext -a -t httpd_sys_content_t '/srv/web(/.*)?'
   sudo restorecon -Rv /srv/web
   ```

   `restorecon` prints a `Relabeled ... from ...var_t... to ...httpd_sys_content_t...` line for the folder and for `index.html`.

2. Check the rule is stored and the page loads:

   ```bash
   sudo semanage fcontext -l | grep /srv/web
   curl http://localhost/
   ```

   The first command lists your rule. `curl` prints your `<h1>` line. `getenforce` still prints `Enforcing`.

## Add port 8081

1. Tell Apache to listen on port 8081 as well, and restart it:

   ```bash
   echo 'Listen 8081' | sudo tee -a /etc/httpd/conf.d/srv-web.conf
   sudo systemctl restart httpd
   ```

   The restart fails with `Job for httpd.service failed`. `sudo journalctl -u httpd -n 5` shows `Permission denied: AH00072: make_sock: could not bind to address ...:8081`.

2. Find the reason:

   ```bash
   sudo ausearch -m AVC -ts recent | grep name_bind
   sudo semanage port -l | grep -w 8081
   ```

   The denial is `{ name_bind }` on `src=8081` with `tcontext=system_u:object_r:transproxy_port_t:s0`. The second command shows why: port 8081 is already labelled `transproxy_port_t` in the default policy, and `httpd_t` may only bind ports labelled `http_port_t`.

3. Change the port's type. Because the port already has a type, `-a` (add) would fail with `Port tcp/8081 already defined`, so use `-m` (modify):

   ```bash
   sudo semanage port -m -t http_port_t -p tcp 8081
   sudo semanage port -l | grep -w http_port_t
   ```

   The `http_port_t` line now includes `8081`. For a port with no label at all, you would use `-a` instead.

4. Restart Apache and test:

   ```bash
   sudo systemctl restart httpd
   curl http://localhost:8081/
   ```

   `systemctl is-active httpd` prints `active`, and `curl` prints your page. (To reach it from another machine you would also open the port in firewalld; this lab only tests locally.)

**Check your work**

All three must be true on rocky1:

```bash
getenforce                        # Enforcing
ls -Zd /srv/web                   # ...:httpd_sys_content_t:s0 /srv/web
curl http://localhost:8081/       # <h1>Hello from /srv/web on rocky1</h1>
```

The `semanage` rule and port label are stored in the policy, so they survive a reboot. Reboot rocky1 and run the three commands again if you want to prove it.

**Clean up**

Stop and disable Apache, then shut down the VM:

```bash
sudo systemctl disable --now httpd
sudo poweroff
```

Keep the file-context rule, the port label and the files: they do no harm, and they are a useful reference. Nothing on node1 or node2 changed.
