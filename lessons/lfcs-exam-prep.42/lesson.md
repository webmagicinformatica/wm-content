# Application and service constraints: ports, users, files, limits and policies

An exam task says: "Make the web server listen on port 8081 and serve files from `/srv/web`." You change one line in the config, restart, and the service fails. A service depends on more than its config file. It needs a free port, a user that can read its files, enough resources, and permission from the security policy. Learn to read those constraints, and you can change any one of them without breaking the others.

## Read the service's contract

Start with what systemd runs:

```bash
systemctl cat nginx
```

This prints the unit file and every drop-in. Look for:

- `ExecStart=` and `ExecStartPre=`: the program, its options and any config test run before it starts.
- `User=` and `Group=`: the account it runs as. If there is none, the main process starts as root; many daemons, such as nginx, then switch their workers to another user named in their own config (`user www-data;` on Ubuntu, `user nginx;` on RHEL).
- `Limit*=`, `CPUQuota=`, `MemoryMax=`: resource limits.
- `EnvironmentFile=`: extra settings read from a file.

Then read the application's own config file, its man page and its documentation in `/usr/share/doc/<package>/`. Those are allowed in the exam.

## Ports: who is listening, and three places to change

```bash
sudo ss -tulpn
```

`-t` TCP, `-u` UDP, `-l` listening, `-p` process, `-n` numbers. "Address already in use" in the journal means another process holds the port; `ss` shows which.

Changing a service's port means changing three things together:

| Layer | Ubuntu | RHEL family |
|---|---|---|
| Application config | `listen 8081;` in the nginx site | `listen 8081;` in `/etc/nginx/nginx.conf` or `conf.d` |
| Firewall | `sudo ufw allow 8081/tcp` (if ufw is active) | `sudo firewall-cmd --permanent --add-port=8081/tcp`, then `--reload` |
| Security policy | usually nothing for AppArmor | `sudo semanage port -a -t http_port_t -p tcp PORT` |

Check the port first with `semanage port -l | grep -w PORT`. If it already has a type, `-a` fails with "already defined": use `-m` instead of `-a` to change it. Port 8081 is such a case, because the policy already labels it `transproxy_port_t`.

## Files: ownership and permissions

The service user needs to read its files and to enter every directory on the path. `namei` shows the whole path in one go:

```bash
namei -l /srv/web/index.html
sudo -u www-data cat /srv/web/index.html
```

`namei -l` lists the owner and mode of each directory from `/` down. A directory without `x` for the service user blocks everything under it. Testing as the service user with `sudo -u` proves access directly. Writable paths (logs, caches, sockets) need write permission, and a missing directory is a common reason for a failed start.

## Resource limits

Services do not read `/etc/security/limits.conf`; that file applies to login sessions through PAM. A service's limits come from its unit:

```bash
systemctl show -p LimitNOFILE nginx
cat /proc/$(pgrep -o nginx)/limits
```

To raise or set a limit, use a drop-in (`sudo systemctl edit nginx`):

```ini
[Service]
LimitNOFILE=65536
CPUQuota=50%
MemoryMax=1G
```

`systemctl edit` reloads systemd for you; if you write the drop-in file by hand, run `systemctl daemon-reload`. Then restart the service. "Too many open files" in the journal points to `LimitNOFILE`; a service killed for memory points to `MemoryMax` or the OOM killer.

## Security policies: SELinux and AppArmor

On RHEL-family systems, **SELinux** decides what each service may touch, even as root:

- Contexts: `ls -Zd /srv/web` must show a type the service may read, such as `httpd_sys_content_t`. Fix it with `semanage fcontext -a -t httpd_sys_content_t "/srv/web(/.*)?"` and `restorecon -Rv /srv/web`.
- Booleans: `getsebool -a | grep httpd`, and `setsebool -P httpd_can_network_connect on` for a proxy.
- Denials: `sudo ausearch -m AVC -ts recent`.

On Ubuntu, **AppArmor** confines programs that have a profile. `sudo aa-status` lists profiles in enforce or complain mode; profiles live in `/etc/apparmor.d/`, and denials appear in the kernel log as `apparmor="DENIED"` (`journalctl -k | grep DENIED`).

## A checklist after every change

1. Test the config: `nginx -t`, `sshd -t` or the service's own check.
2. `systemctl daemon-reload` if you changed a unit or drop-in by hand.
3. `systemctl restart nginx`, then `systemctl status nginx`.
4. `journalctl -u nginx -e` for new errors.
5. A real request: `curl -I http://localhost:8081`.
6. `systemctl is-enabled nginx`, so it also starts after a reboot.

## Worked example

On rocky1, nginx must listen on port 8081. You add `listen 8081;`, and `nginx -t` passes, but the restart fails. `journalctl -u nginx -e` shows "Permission denied" on binding the port, and `ausearch -m AVC -ts recent` shows a denial for port 8081. `semanage port -l | grep -w 8081` shows that 8081 is already labelled `transproxy_port_t`, so `semanage port -m -t http_port_t -p tcp 8081` fixes the policy, `firewall-cmd --permanent --add-port=8081/tcp` and `firewall-cmd --reload` open the firewall, and after a restart `curl -I http://rocky1:8081` returns `200 OK`.

## Try it

1. On an Ubuntu server with nginx, run `systemctl cat nginx` and find `ExecStartPre=`.
2. Find the worker user with `grep ^user /etc/nginx/nginx.conf`.
3. Run `sudo ss -tulpn | grep nginx` and note the ports.
4. Run `namei -l /var/www/html` and read each line.
5. Compare `systemctl show -p LimitNOFILE nginx` with `ulimit -n` in your shell.
6. Run `sudo aa-status` and see whether nginx has a profile.

Nothing to clean up: every step only reads.

## Exam tips

- When a task changes a port, change the config, the firewall and SELinux together, then test with a real request. (EC)
- Put service limits in a drop-in; `limits.conf` does not apply to services. (EC)
- `namei -l` and `sudo -u USER` find permission problems faster than guessing. (EC)
- Finish every task with the checklist: status, journal, a request, `is-enabled`. (EC)

## Key terms

- **Service contract**: what a service needs to run: its program, user, files, port, limits and policy.
- **Drop-in**: a file in `/etc/systemd/system/<unit>.d/` that adds to or overrides a unit.
- **namei**: a tool that shows the permissions of every directory on a path.
- **SELinux port type**: the label, such as `http_port_t`, that decides which services may bind a port.
- **AppArmor profile**: the rules that confine one program on Ubuntu.
