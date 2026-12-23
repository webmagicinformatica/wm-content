# SELinux: modes, contexts and booleans

You move a website to a new folder, fix the owner and the permissions, and the server still answers **403 Forbidden**. Even `root` can read the files. On a RHEL-family system the reason is usually **SELinux**, a second layer of access control that checks every access against a policy, after the normal permissions have said yes.

Think of file permissions as the lock on each door. SELinux is the security guard who checks your badge, even if you have the key.

## DAC and MAC

- **DAC (discretionary access control)** is the classic owner, group and mode model. The owner of a file decides who may use it, and `root` bypasses it.
- **MAC (mandatory access control)** is a policy loaded into the kernel. Owners cannot change it, and a confined service is limited by it even when it runs as `root`.

RHEL, Rocky Linux, AlmaLinux and Fedora use **SELinux** with the *targeted* policy: system services such as `httpd`, `sshd` and `named` are confined, and ordinary logged-in users mostly run unconfined. Ubuntu uses **AppArmor** instead, which confines programs with path-based profiles (`sudo aa-status` lists them). The LFCS objective names SELinux, so practise on a RHEL-family machine.

## Modes

| Mode | What happens |
|---|---|
| Enforcing | The policy is applied: denials are blocked and logged |
| Permissive | Nothing is blocked, but would-be denials are logged |
| Disabled | SELinux is off: no checks and no labels kept up to date |

```bash
getenforce                 # Enforcing, Permissive or Disabled
sestatus                   # more detail, including the mode in the config file
sudo setenforce 0          # permissive until the next boot
sudo setenforce 1          # enforcing again
```

`setenforce` only switches between enforcing and permissive, and only until the next boot. The boot-time mode is the `SELINUX=` line in `/etc/selinux/config` (`enforcing`, `permissive` or `disabled`). On RHEL 9 and later, fully disabling SELinux is done with the `selinux=0` kernel parameter rather than the config file. Leave it enforcing: going from disabled back to enforcing needs a full relabel of every file.

## Contexts

Every process and every file has a **security context** with four fields: `user:role:type:level`.

```bash
ls -Z /var/www/html/index.html
# system_u:object_r:httpd_sys_content_t:s0 /var/www/html/index.html
ps -eZ | grep httpd
# system_u:system_r:httpd_t:s0   1234 ?  00:00:00 httpd
id -Z
# unconfined_u:unconfined_r:unconfined_t:s0-s0:c0.c1023
```

In the targeted policy the field that matters is the **type** (the part ending in `_t`). This is **type enforcement**: the policy says which process types may do what to which object types. A process of type `httpd_t` may read files of type `httpd_sys_content_t`. It may not read a file labelled `var_t` or `user_home_t`, whatever the permissions say.

## File contexts: temporary or persistent

There are two ways to change a file's type, and only one survives.

- `chcon -t httpd_sys_content_t FILE` changes the label now. A later `restorecon` or a full relabel puts the old label back, so treat it as a quick test.
- `semanage fcontext` adds a rule to the policy's file-context database. `restorecon` then applies the rules to the files on disk. This is the persistent way.

```bash
sudo semanage fcontext -a -t httpd_sys_content_t '/srv/web(/.*)?'
sudo restorecon -Rv /srv/web
sudo semanage fcontext -l | grep /srv/web
```

The quoted pattern is a regular expression: `/srv/web(/.*)?` means the folder itself and everything inside it. `restorecon -Rv` works recursively and prints each file it relabels. `semanage` comes from the `policycoreutils-python-utils` package.

## Booleans

Booleans are on/off switches built into the policy for common needs, such as letting the web server make network connections (`httpd_can_network_connect`) or serve users' home folders (`httpd_enable_homedirs`).

```bash
getsebool -a | grep httpd                  # current values
sudo semanage boolean -l | grep httpd      # values plus a description
sudo setsebool -P httpd_can_network_connect on
```

Without `-P`, `setsebool` changes the value only until the next boot. With `-P`, the change is written to the policy and survives a reboot.

## Ports

The policy also labels network ports. `httpd_t` may listen only on ports of type `http_port_t`.

```bash
sudo semanage port -l | grep -w http_port_t
sudo semanage port -a -t http_port_t -p tcp 8088
```

`-a` adds a label to a port that has none. If the port already has a type, `semanage` reports that it is already defined, and you change it with `-m` instead. Port 8081, for example, already has a type in the RHEL-family policy, so it needs `sudo semanage port -m -t http_port_t -p tcp 8081`. Always check first with `semanage port -l | grep -w PORT`.

## Worked example

Apache on a Rocky Linux server serves files from `/srv/web`, and every request gets 403.

```bash
getenforce                      # Enforcing
ls -Zd /srv/web                 # ...:var_t:s0  /srv/web
sudo semanage fcontext -a -t httpd_sys_content_t '/srv/web(/.*)?'
sudo restorecon -Rv /srv/web    # Relabeled /srv/web from ...var_t... to ...httpd_sys_content_t...
curl http://localhost/          # the page loads
```

The files were labelled `var_t`, the generic type for `/srv`. After the rule and the relabel they are `httpd_sys_content_t`, and SELinux stayed enforcing the whole time.

## Try it

On a RHEL-family VM with SELinux enforcing:

1. Run `getenforce` and `sestatus`, and read the `SELINUX=` line in `/etc/selinux/config`.
2. Run `sudo mkdir -p /srv/test` and `ls -Zd /srv/test`. Note the type.
3. Run `sudo chcon -t httpd_sys_content_t /srv/test`, then `sudo restorecon -v /srv/test`. The label goes back.
4. Add the rule with `sudo semanage fcontext -a -t httpd_sys_content_t '/srv/test(/.*)?'` and run `sudo restorecon -Rv /srv/test`. Run `restorecon` again: it changes nothing now.
5. Run `getsebool httpd_enable_homedirs`.
6. Clean up: `sudo semanage fcontext -d '/srv/test(/.*)?'` and `sudo rm -r /srv/test`.

## Exam tips

- Never "fix" a task by setting SELinux to permissive or disabled. Tasks are checked on the final state, and an exam host may be expected to stay enforcing.
- Use `semanage fcontext` plus `restorecon` for file labels, not `chcon`: a relabel undoes `chcon`.
- Use `setsebool -P`. Without `-P` the boolean is gone after a reboot.
- For a service on a non-standard port, check `semanage port -l` first and use `-a` or `-m` as needed.
- The man pages `semanage-fcontext`, `semanage-port` and `semanage-boolean` are installed with the tools and are allowed in the exam.

## Key terms

- **MAC**: access control set by a system-wide policy, which owners cannot override.
- **Security context**: the `user:role:type:level` label on every process and file.
- **Type enforcement**: rules that say which process types may access which object types.
- **Boolean**: an on/off switch for part of the policy.
- **restorecon**: resets file labels to what the file-context rules say.
