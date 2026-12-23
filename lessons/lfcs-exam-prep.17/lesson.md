# SELinux troubleshooting: the audit log, sealert and restorecon

A service worked yesterday. Today, after someone moved a few files, it fails with "permission denied", and the permissions look fine. Turning SELinux off would make the error go away, but it would also remove a layer of protection and, in an exam, probably cost you the task. The better habit is to find the exact denial, read it, and apply the fix it points to.

## Where denials go

When SELinux blocks something, it writes an **AVC** (access vector cache) message.

- With the audit daemon running (the default on RHEL-family systems), AVC messages go to `/var/log/audit/audit.log`.
- `ausearch` searches that log for you. It needs root.
- If the `setroubleshoot-server` package is installed, a short plain-English summary also goes to the journal.

```bash
sudo ausearch -m AVC -ts recent          # AVC messages from the last 10 minutes
sudo ausearch -m AVC -ts today -c httpd  # today's denials for the httpd command
sudo journalctl -t setroubleshoot --since "1 hour ago"
```

`-m AVC` picks the message type, `-ts` sets the start time (`recent`, `today`, `boot` or a date and time), and `-c` filters by command name. Add `-i` to turn numeric fields such as times into readable text.

## Reading an AVC line

```text
type=AVC msg=audit(1766400000.123:812): avc:  denied  { read } for  pid=2140 comm="httpd"
  name="index.html" dev="dm-0" ino=33711 scontext=system_u:system_r:httpd_t:s0
  tcontext=unconfined_u:object_r:user_home_t:s0 tclass=file permissive=0
```

| Field | Meaning here |
|---|---|
| `denied { read }` | the permission that was refused |
| `comm="httpd"` | the command that tried |
| `name="index.html"` | the file, directory or socket it touched |
| `scontext=...httpd_t...` | the source: the process's context |
| `tcontext=...user_home_t...` | the target: the object's context |
| `tclass=file` | the kind of object (file, dir, tcp_socket and so on) |
| `permissive=0` | it was really blocked (`1` means only logged) |

The question to ask is: should a process of this source type touch an object of this target type? A web server reading a file labelled `user_home_t` means the file has the wrong label, not that the policy is wrong.

## sealert: advice in plain English

The `setroubleshoot-server` package adds `sealert`, which analyses denials and suggests fixes:

```bash
sudo dnf install -y setroubleshoot-server
sudo sealert -a /var/log/audit/audit.log
```

Each alert starts with a sentence like "SELinux is preventing /usr/sbin/httpd from read access on the file index.html" and lists likely fixes, most likely first, often with the exact `restorecon`, `setsebool` or `semanage` command. Read the suggestions critically: the last one is often "generate a local policy module", which is rarely the right answer. The journal entries include a `sealert -l ID` command that shows one alert in full.

## The three usual causes

1. **A wrong file context after `mv`.** `mv` keeps a file's label, so a page created in a home folder and moved to `/var/www/html` stays `user_home_t`. (`cp` creates a new file, which gets the label of its new folder.) Fix: `sudo restorecon -Rv /var/www/html`. For a custom folder, add a rule with `semanage fcontext` first.
2. **A non-standard port.** The denial is `{ name_bind }` with `tclass=tcp_socket`, and the service fails to start. Fix: `semanage port -a` (or `-m` if the port already has a type).
3. **A boolean that is off.** For example, Apache acting as a reverse proxy gets `{ name_connect }` when it connects to a back end. Fix: `sudo setsebool -P httpd_can_network_connect on`.

## audit2why and audit2allow

`audit2why` (from `policycoreutils-python-utils`) explains why each denial happened:

```bash
sudo ausearch -m AVC -ts recent | audit2why
```

It says whether a boolean would allow the access (and names it), or whether no rule allows it, which often means a wrong label.

`audit2allow` turns denials into a custom policy module (`audit2allow -a -M mymodule`, then `semodule -i mymodule.pp`). Treat this as a **last resort**. It allows exactly what was denied, including access that was denied for a good reason, and it hides the real problem, such as a file with the wrong label. Use it only when no label, boolean or port fixes the problem.

## Permissive for one domain

To see every denial a service would hit, without turning SELinux off for the whole system, make just that domain permissive:

```bash
sudo semanage permissive -a httpd_t   # httpd_t is logged but not blocked
sudo semanage permissive -l           # list permissive domains
sudo semanage permissive -d httpd_t   # back to enforcing for httpd_t
```

This is for diagnosis only. Remove it as soon as you have the fix.

## Relabelling a whole filesystem

If many files have wrong labels (for example after restoring from a backup that did not keep them, or after SELinux was disabled for a while), relabel everything at the next boot:

```bash
sudo touch /.autorelabel
sudo reboot
```

The relabel can take a while on a large disk, and the system reboots once more by itself when it finishes.

## Worked example

A colleague created `index.html` in their home folder and moved it into `/var/www/html`. The page now gets 403.

```bash
sudo ausearch -m AVC -ts recent -c httpd   # denied { read } ... tcontext=...user_home_t...
ls -Z /var/www/html/index.html             # ...user_home_t...
sudo restorecon -v /var/www/html/index.html
curl -s http://localhost/ | head -n 3      # the page is back
```

## Try it

On a RHEL-family VM with Apache installed and SELinux enforcing:

1. Run `echo test > ~/page.html` and `sudo mv ~/page.html /var/www/html/`.
2. Run `curl -I http://localhost/page.html`: expect `403 Forbidden`.
3. Find the denial with `sudo ausearch -m AVC -ts recent` and read `tcontext`.
4. Run `sudo ausearch -m AVC -ts recent | audit2why`.
5. Fix it with `sudo restorecon -v /var/www/html/page.html` and run `curl` again: expect `200 OK`.
6. Clean up: `sudo rm /var/www/html/page.html`.

## Exam tips

- Start every "service won't work" task on a RHEL-family host with `getenforce` and `ausearch -m AVC -ts recent`.
- Fix the cause (label, port or boolean), and leave SELinux enforcing.
- After `mv` into a web or service folder, run `restorecon -Rv` on that folder.
- `semanage permissive -a` is for diagnosis: remove it with `-d` before you finish the task.

## Key terms

- **AVC message**: the log record SELinux writes for a denial.
- **scontext / tcontext**: the contexts of the process and of the object it touched.
- **sealert**: a tool that explains denials and suggests fixes.
- **audit2why**: explains why a denial happened.
- **Autorelabel**: relabelling every file at the next boot.
